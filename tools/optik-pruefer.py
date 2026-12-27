"""Optik-Prüfer: öffnet jede Seite in vielen Fenstergrössen (hell und dunkel), misst optische Fehler und macht Fotos.

Aufruf und Vorbereitung: docs/optik-pruefer.md. Legt nur Wegwerf-Konten an, deshalb nie gegen echte Daten laufen lassen.
"""
import argparse
import asyncio
import collections
import datetime
import json
import pathlib
import re
import sys
import time

from PIL import Image, ImageDraw
from playwright.async_api import async_playwright

SIZES = [(320, 568), (390, 844), (430, 932), (820, 1180), (844, 340), (960, 540), (1366, 768)]
QUICK_SIZES = [(320, 568), (844, 340), (1366, 768)]
CRAWL_SIZES = [(390, 844), (1366, 768)]
SCHEMES = ["light", "dark"]
PARALLEL_PAGES = 6
SETTLE_MS = 60
SHEET_COLUMNS = 7
SHEET_CELL = (300, 640)
PASSWORD = "Wegwerf-Test-1"
APP_PAGES = ["dashboard", "transaktionen", "budgets", "kategorien"]
LONG_NAME = "Versicherungen, Altersvorsorge und Haushaltsgeräte"
LONG_WORD = "Donaudampfschifffahrtsgesellschaftskapitänsbeitrag"
LONG_NOTE = ("Jahresabrechnung für Strom, Wasser und Heizung inklusive Nachzahlung und Rücklage für die Reparatur "
             "im Treppenhaus, https://example.org/rechnungen/2026/12/sehr-lange-adresse-ohne-leerzeichen")

# Angesehen und so gewollt: (Ansicht, Art, Element). Zählt nicht als Fehler.
KNOWN = [
    # Beträge um eine Billion Euro (grösste erlaubte Eingabe) brechen in den vier Kacheln um, bleiben aber lesbar.
    ("dashboard-extrem", "Wort getrennt", "dd"),
]

# Misst die offene Seite. Ergebnis: Liste [Stufe, Art, Element, Detail]; Stufe "FEHLER" oder "hinweis".
MEASURE_JS = r"""
() => {
  const out = [];
  const add = (level, kind, el, detail) => {
    const name = el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + [...el.classList].map((c) => '.' + c).join('');
    out.push([level, kind, name, detail]);
  };
  const shown = (el) => el.checkVisibility({ checkOpacity: true, checkVisibilityCSS: true }) && el.getClientRects().length > 0;
  const cut = (s) => s.trim().replace(/\s+/g, ' ').slice(0, 45);
  const W = document.documentElement.clientWidth;
  if (document.documentElement.scrollWidth > W + 1) {
    add('FEHLER', 'Seite breiter als Fenster', document.body, `${document.documentElement.scrollWidth} > ${W}`);
  }

  const parse = (c) => { const m = c.match(/[\d.]+/g).map(Number); return m.length < 4 ? [...m, 1] : m; };
  const blend = (top, base) => [0, 1, 2].map((i) => top[i] * top[3] + base[i] * (1 - top[3]));
  const lum = (c) => { const [r, g, b] = c.map((v) => { v /= 255; return v <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * r + 0.7152 * g + 0.0722 * b; };
  const colors = (el) => {
    const chain = [];
    for (let e = el; e; e = e.parentElement) chain.unshift(e);
    let bg = [255, 255, 255], opacity = 1;
    for (const e of chain) { const s = getComputedStyle(e); bg = blend(parse(s.backgroundColor), bg); opacity *= Number(s.opacity); }
    const fg = parse(getComputedStyle(el).color);
    return [blend([fg[0], fg[1], fg[2], fg[3] * opacity], bg), bg];
  };

  const texts = [];
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  while (walker.nextNode()) {
    const node = walker.currentNode, el = node.parentElement;
    if (!node.data.trim() || !shown(el) || ['SCRIPT', 'OPTION'].includes(el.tagName)) continue;
    const range = document.createRange();
    range.selectNodeContents(node);
    const rects = [...range.getClientRects()].filter((r) => r.width > 1);
    texts.push({ node, el, rects });
    if (rects.some((r) => r.right > W + 1 || r.left < -1)) add('FEHLER', 'Text ausserhalb', el, cut(node.data));
    // Wörter und Adressen über 30 Zeichen passen nirgends in eine Zeile: Umbruch ist dort gewollt, nur Hinweis.
    const longest = Math.max(...node.data.split(/\s+/).map((w) => w.length));
    for (const m of node.data.matchAll(/[^\s\-–\/]+/g)) {
      range.setStart(node, m.index); range.setEnd(node, m.index + m[0].length);
      const lines = new Set([...range.getClientRects()].filter((r) => r.width > 1).map((r) => Math.round(r.top)));
      if (lines.size > 1) add(longest > 30 ? 'hinweis' : 'FEHLER', 'Wort getrennt', el, m[0]);
    }
    const size = parseFloat(getComputedStyle(el).fontSize);
    if (size < 9) add(el.closest('button, a') ? 'FEHLER' : 'hinweis', 'Schrift zu klein', el, `${size}px`);
    if (!el.closest(':disabled') && !/^\p{Extended_Pictographic}/u.test(node.data.trim())) {
      const [a, b] = colors(el).map(lum), ratio = (Math.max(a, b) + 0.05) / (Math.min(a, b) + 0.05);
      const large = size >= 24 || (size >= 18.6 && Number(getComputedStyle(el).fontWeight) >= 700);
      if (ratio < (large ? 3 : 4.5)) add('hinweis', 'Kontrast schwach', el, `${ratio.toFixed(2)} "${cut(node.data)}"`);
    }
  }
  for (let i = 0; i < texts.length; i++) for (let j = i + 1; j < texts.length; j++) {
    if (texts[i].el === texts[j].el) continue;
    const hit = texts[i].rects.some((a) => texts[j].rects.some((b) => {
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left), hgt = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      return w > 0 && hgt > 0 && w * hgt > 0.25 * Math.min(a.width * a.height, b.width * b.height);
    }));
    if (hit) add('FEHLER', 'Texte überlappen', texts[i].el, `${cut(texts[i].node.data)} / ${cut(texts[j].node.data)}`);
  }

  const canvas = document.createElement('canvas').getContext('2d');
  for (const el of document.querySelectorAll('body *')) {
    if (!shown(el)) continue;
    const s = getComputedStyle(el);
    if (el.clientWidth && s.display !== 'inline' && !el.matches('input, select') && el.scrollWidth > el.clientWidth + 1) {
      add('FEHLER', s.textOverflow === 'ellipsis' ? 'Text abgeschnitten (…)' : 'Überlauf', el, `${el.scrollWidth} > ${el.clientWidth} "${cut(el.textContent)}"`);
    }
    if (el.matches('input:not([type=radio], [type=date])')) {
      canvas.font = s.font;
      const room = parseFloat(s.width) - parseFloat(s.borderLeftWidth) - parseFloat(s.borderRightWidth) - parseFloat(s.paddingLeft) - parseFloat(s.paddingRight);
      if (!el.value && canvas.measureText(el.placeholder).width > room + 1) add('FEHLER', 'Platzhalter abgeschnitten', el, `${el.placeholder} (${Math.round(room)}px)`);
      if (room < 90) add('FEHLER', 'Eingabefeld zu schmal', el, `${Math.round(room)}px`);
    }
    if (!el.matches('a, button, input:not([type=radio]), select')) continue;
    el.scrollIntoView({ block: 'center', behavior: 'instant' });
    const r = el.getBoundingClientRect();
    if (r.right > W + 1 || r.left < -1) add('FEHLER', 'Knopf ausserhalb', el, cut(el.textContent));
    if (r.height < 24 && !el.closest('p')) add('hinweis', 'Knopf niedriger als 24px', el, `${Math.round(r.height)}px "${cut(el.textContent)}"`);
    let covered = 0;
    for (let x = 1; x <= 5; x++) for (let y = 1; y <= 5; y++) {
      const top = document.elementFromPoint(r.left + (r.width * x) / 6, r.top + (r.height * y) / 6);
      if (top && !el.contains(top) && !top.contains(el)) covered++;
    }
    if (covered >= 3) add('FEHLER', 'Knopf verdeckt', el, `${covered}/25 "${cut(el.textContent)}"`);
  }
  scrollTo(0, 0);
  return out;
}
"""


# ---------- Testdaten ----------

async def api(context, base, method, path, body=None):
    cookies = {c["name"]: c["value"] for c in await context.cookies(base)}
    response = await context.request.fetch(
        base + path, method=method, data=body, headers={"X-XSRF-TOKEN": cookies.get("XSRF-TOKEN", "")})
    if response.status >= 400 and path != "/api/auth/me":
        raise RuntimeError(f"{method} {path}: {response.status} {await response.text()}")
    text = await response.text()
    return json.loads(text) if text else None


async def register(browser, base, name):
    """Neues Wegwerf-Konto; der Kontext bleibt angemeldet."""
    context = await browser.new_context()
    await api(context, base, "GET", "/api/auth/me")
    await api(context, base, "POST", "/api/auth/register",
              {"email": f"{name}-{time.time_ns()}@example.org", "password": PASSWORD})
    await api(context, base, "GET", "/api/categories")
    return context


async def fill(context, base, big_amount):
    """Lange Namen und Notizen, grosse Beträge, Budgets unter, nahe und über der Grenze."""
    today = datetime.date.today()
    for kind, name in [("EXPENSE", LONG_NAME), ("EXPENSE", LONG_WORD), ("INCOME", LONG_NAME)]:
        await api(context, base, "POST", "/api/categories", {"kind": kind, "name": name})
    categories = await api(context, base, "GET", "/api/categories")
    expense = [c for c in categories if c["kind"] == "EXPENSE"]
    income = [c for c in categories if c["kind"] == "INCOME"]
    amounts = ["12,50", "85,00", "130,00", "1.250,00", "7,99"]
    entries = [("EXPENSE", c, big_amount if c["name"] == LONG_NAME else amounts[i % len(amounts)],
                LONG_NOTE if c["name"] in (LONG_NAME, LONG_WORD) else "Einkauf") for i, c in enumerate(expense)]
    entries += [("INCOME", income[0], "2.850,00", "Gehalt"), ("EXPENSE", None, "3,20", "")]
    for kind, category, amount, note in entries:
        await api(context, base, "POST", "/api/transactions", {
            "kind": kind, "amount": amount, "occurredOn": today.isoformat(),
            "categoryId": category and category["id"], "note": note})
    for category in expense[:-1]:
        await api(context, base, "PUT", "/api/budgets", {
            "categoryId": category["id"], "month": today.strftime("%Y-%m"), "amount": "100,00"})


async def accounts(browser, base):
    async def empty():
        return await register(browser, base, "leer")

    async def bare():
        context = await register(browser, base, "nackt")
        for category in await api(context, base, "GET", "/api/categories"):
            await api(context, base, "DELETE", f"/api/categories/{category['id']}")
        return context

    async def full(name, amount):
        context = await register(browser, base, name)
        await fill(context, base, amount)
        return context

    contexts = await asyncio.gather(empty(), bare(), full("voll", "1.234.567,89"), full("extrem", "999999999999,99"))
    states = [await c.storage_state() for c in contexts]
    for context in contexts:
        await context.close()
    return dict(zip(["leer", "nackt", "voll", "extrem"], states))


# ---------- Ansichten: (Name, Konto oder None, Pfad, Handlung vor dem Foto) ----------

async def submit(page):
    await page.locator("button[type=submit]").first.click()
    await page.locator(".error:not(.hidden)").first.wait_for()


async def login_wrong(page):
    await page.fill("[name=email]", "niemand@example.org")
    await page.fill("[name=password]", "falsches-passwort")
    await submit(page)


async def register_short(page):
    await page.fill("[name=email]", "neu@example.org")
    await page.fill("[name=password]", "kurz")
    await submit(page)


async def choose_income(page):
    await page.get_by_text("Einnahme", exact=True).click()


async def budget_error(page):
    await page.locator(".budget-input").first.fill("abc")
    await submit(page)


async def rename(page):
    row = page.locator("li", has_text=LONG_NAME).first
    await row.get_by_role("button", name="Umbenennen").click()


async def rename_error(page):
    await rename(page)
    await page.locator("li form input").fill(LONG_WORD)
    await page.locator("li form button[type=submit]").click()
    await page.locator("li .error:not(.hidden)").wait_for()


async def category_error(page):
    form = page.locator("section[data-kind=EXPENSE] .category-list > form")
    await form.locator("input").fill(LONG_NAME)
    await form.locator("button").click()
    await form.locator(".error:not(.hidden)").wait_for()


async def copy_nothing(page):
    await page.get_by_role("button", name="Budgets aus dem Vormonat").click()
    await page.locator("#load-error:not(.hidden)").wait_for()


async def server_down(page):
    await page.route("**/api/**", lambda r: r.continue_() if "auth" in r.request.url else r.abort())
    await page.reload()
    await page.locator("#load-error:not(.hidden)").wait_for()


def scenes():
    result = [
        ("start-abgemeldet", None, "/", None),
        ("start-angemeldet", "leer", "/", None),
        ("login", None, "/login", None),
        ("login-fehler", None, "/login", login_wrong),
        ("registrieren", None, "/registrieren", None),
        ("registrieren-fehler", None, "/registrieren", register_short),
        ("transaktionen-fehler", "voll", "/transaktionen", submit),
        ("transaktionen-einnahme", "voll", "/transaktionen", choose_income),
        ("budgets-fehler", "voll", "/budgets", budget_error),
        ("budgets-vormonat-leer", "leer", "/budgets", copy_nothing),
        ("budgets-ohne-kategorien", "nackt", "/budgets", None),
        ("kategorien-ohne", "nackt", "/kategorien", None),
        ("kategorien-umbenennen", "voll", "/kategorien", rename),
        ("kategorien-umbenennen-fehler", "voll", "/kategorien", rename_error),
        ("kategorien-doppelt", "voll", "/kategorien", category_error),
        ("dashboard-ladefehler", "voll", "/dashboard", server_down),
    ]
    for page in APP_PAGES:
        result += [(f"{page}-{account}", account, f"/{page}", None) for account in ("leer", "voll")]
    result += [(f"{page}-extrem", "extrem", f"/{page}", None) for page in APP_PAGES[:3]]
    return result


# ---------- Durchlauf ----------

def watch(page, problems):
    """Sammelt Skript- und Ladefehler. Gewollt sind nur 4xx-Antworten der API und die in server_down gekappten Aufrufe."""
    page.on("pageerror", lambda e: problems.append(["FEHLER", "Skriptfehler", "", str(e)]))
    page.on("response", lambda r: problems.append(["FEHLER", "Antwort", "", f"{r.status} {r.url}"])
            if r.status >= 500 or (r.status >= 400 and "/api/" not in r.url) else None)


# Zählt laufende API-Aufrufe mit; so ist sofort klar, wann die Seite fertig ist (statt pauschal zu warten).
COUNT_FETCHES_JS = """
window.openFetches = 0;
const realFetch = window.fetch;
window.fetch = (...args) => { window.openFetches++; return realFetch(...args).finally(() => setTimeout(() => window.openFetches--, 20)); };
"""


async def settle(page):
    await page.wait_for_load_state("load")
    await page.wait_for_function("window.openFetches === 0")
    await page.wait_for_timeout(SETTLE_MS)


async def open_page(page, base, path):
    await page.goto(base + path)
    await settle(page)


async def check_scene(browser, base, states, scene, sizes, scheme, out):
    """Lädt die Ansicht einmal und stellt dann nur das Fenster um (das Layout ist reines CSS)."""
    name, account, path, action = scene
    context = await browser.new_context(
        viewport={"width": sizes[0][0], "height": sizes[0][1]}, color_scheme=scheme, locale="de-DE",
        storage_state=states[account] if account else None)
    await context.add_init_script(COUNT_FETCHES_JS)
    page, problems, findings = await context.new_page(), [], []
    page.set_default_timeout(15000)
    watch(page, problems)
    try:
        await open_page(page, base, path)
        if action:
            await action(page)
        for width, height in sizes:
            key = f"{name}_{width}x{height}_{scheme}"
            await page.set_viewport_size({"width": width, "height": height})
            await page.wait_for_timeout(SETTLE_MS)
            await page.screenshot(path=out / f"{key}.png", full_page=True)
            findings += [(key, *p) for p in await page.evaluate(MEASURE_JS)]
    except Exception as error:  # eine kaputte Ansicht darf den Rundgang nicht beenden, zählt aber als Fehler
        problems.append(["FEHLER", "Ansicht nicht erreicht", "", str(error).splitlines()[0]])
    await context.close()
    return findings + [(f"{name}_{scheme}", *p) for p in problems]


async def crawl(browser, base, size):
    """Drückt in einem Wegwerf-Konto jeden Knopf und Link jeder Seite einmal und misst danach."""
    context = await register(browser, base, "klick")
    await fill(context, base, "1.234,56")
    await context.add_init_script(COUNT_FETCHES_JS)
    page, problems, clicks = await context.new_page(), [], 0
    await page.set_viewport_size({"width": size[0], "height": size[1]})
    page.set_default_timeout(8000)
    page.on("dialog", lambda d: asyncio.ensure_future(d.accept()))
    watch(page, problems)
    for path in ["/", *[f"/{p}" for p in APP_PAGES]]:
        await open_page(page, base, path)
        targets = page.locator("a:visible, button:visible, .toggle label:visible")
        index = 0
        while index < await targets.count():
            target = targets.nth(index)
            index += 1
            label = (await target.inner_text()).strip()
            if "Abmelden" in label:
                continue
            try:
                await target.click()
                await settle(page)
                problems += await page.evaluate(MEASURE_JS)
                clicks += 1
            except Exception as error:
                problems.append(["FEHLER", "Klick", label, f"{path}: {str(error).splitlines()[0]}"])
            await open_page(page, base, path)
    await page.get_by_role("button", name="Abmelden").click()
    await page.wait_for_url("**/login")
    await context.close()
    return clicks + 1, [(f"klick_{size[0]}x{size[1]}", *p) for p in problems]


def contact_sheets(out):
    """Je Ansicht und Farbschema ein Übersichtsblatt mit allen Grössen."""
    groups = collections.defaultdict(list)
    for file in out.glob("*_*x*_*.png"):
        if file.stem.startswith("blatt_"):  # Übersichtsblätter eines früheren Laufs
            continue
        name, size, scheme = file.stem.rsplit("_", 2)
        groups[(name, scheme)].append((tuple(map(int, size.split("x"))), file))
    for (name, scheme), files in groups.items():
        sheet = Image.new("RGB", (SHEET_CELL[0] * SHEET_COLUMNS, SHEET_CELL[1]), "#8899aa")
        for i, (size, file) in enumerate(sorted(files)):
            photo = Image.open(file).convert("RGB")
            photo.thumbnail((SHEET_CELL[0] - 10, SHEET_CELL[1] - 24))
            sheet.paste(photo, (i * SHEET_CELL[0] + 5, 20))
            ImageDraw.Draw(sheet).text((i * SHEET_CELL[0] + 5, 4), f"{name} {scheme} {size[0]}x{size[1]}", fill="black")
        sheet.save(out / f"blatt_{name}_{scheme}.png")


def report(findings):
    grouped = collections.defaultdict(set)
    for key, level, kind, element, detail in findings:
        grouped[(level, kind, element, re.sub(r"\d+ > \d+", "breiter", detail))].add(key)
    for (level, kind, element, detail), keys in sorted(grouped.items()):
        print(f"{level} | {kind} | {element} | {detail} | {len(keys)}x, z. B. {', '.join(sorted(keys)[:2])}")
    return sum(1 for f in findings if f[1] == "FEHLER")


async def run(args):
    out = pathlib.Path(args.fotos)
    out.mkdir(parents=True, exist_ok=True)
    sizes, schemes = (QUICK_SIZES, SCHEMES[:1]) if args.kurz else (SIZES, SCHEMES)
    chosen = [s for s in scenes() if re.search(args.nur, s[0])]
    gate = asyncio.Semaphore(PARALLEL_PAGES)

    async with async_playwright() as playwright:
        browser = await playwright.chromium.launch(channel=args.browser)
        states = await accounts(browser, args.url)

        async def limited(job):
            async with gate:
                return await job

        views = [limited(check_scene(browser, args.url, states, scene, sizes, scheme, out))
                 for scene in chosen for scheme in schemes]
        crawls = [] if args.kurz or args.nur else [limited(crawl(browser, args.url, size)) for size in CRAWL_SIZES]
        results = await asyncio.gather(*views, *crawls)
        await browser.close()

    findings = [f for r in results[:len(views)] for f in r] + [f for _, r in results[len(views):] for f in r]
    findings = [f for f in findings if (f[0].split("_")[0], f[2], f[3]) not in KNOWN]
    contact_sheets(out)
    errors = report(findings)
    print(f"{len(views) * len(sizes)} Ansichten, {sum(r[0] for r in results[len(views):])} Klicks, {errors} Fehler. Fotos: {out}")
    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://localhost:18080")
    parser.add_argument("--fotos", required=True, help="Ordner für Fotos (ausserhalb des Projekts)")
    parser.add_argument("--nur", default="", help="nur Ansichten, deren Name auf diesen Regex passt")
    parser.add_argument("--kurz", action="store_true", help="3 Grössen, nur hell, ohne Klick-Rundgang")
    parser.add_argument("--browser", default="chrome", help="chrome oder msedge (installierter Browser)")
    sys.exit(1 if asyncio.run(run(parser.parse_args())) else 0)


if __name__ == "__main__":
    main()
