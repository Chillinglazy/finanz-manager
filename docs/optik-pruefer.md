# Optik-Prüfer

`tools/optik-pruefer.py` öffnet alle Seiten in einem echten Browser, misst optische Fehler, macht Fotos und drückt jeden Knopf einmal.
Nur gegen die Wegwerf-Datenbank laufen lassen: Das Skript legt Testkonten an und löscht darin Daten.

## Voraussetzungen
- Python mit `playwright` und `pillow` (auf Quangs PC: `C:\Users\qhuyn\anaconda3\python.exe`), dazu installiertes Chrome oder Edge. Das sind Werkzeuge auf dem PC, keine Abhängigkeiten der App.
- Kein Docker: Die App läuft dafür mit H2 im Speicher (Einstellungen aus `src/test/resources/application.properties`).

## Befehle (Git Bash, im Projektordner)
App auf Port 18080 starten. `PORT=…` wirkt hier nicht, weil die Test-Einstellungen die normalen überdecken. HTML, CSS und JS kommen direkt aus `src/`, Änderungen gelten also ohne Neustart:

```bash
./mvnw spring-boot:test-run "-Dspring-boot.run.arguments=--server.port=18080 --spring.web.resources.static-locations=file:src/main/resources/static/"
```

Prüfen (Fotos immer ausserhalb des Projekts ablegen):

```bash
python tools/optik-pruefer.py --fotos "$TEMP/optik"                    # voller Lauf, gut 1 Minute
python tools/optik-pruefer.py --fotos "$TEMP/optik" --kurz             # 3 Grössen, nur hell, ohne Klicks
python tools/optik-pruefer.py --fotos "$TEMP/optik" --nur "budgets"    # nur passende Ansichten
```

Meldet das Skript einen Zeichenfehler bei Umlauten oder Symbolen, `PYTHONUTF8=1` davorsetzen. Ende mit Code 1, sobald es Fehler gibt.

## Was geprüft wird
- **Grössen:** 320×568, 390×844, 430×932, 820×1180, 844×340 (Handy quer), 960×540, 1366×768, je hell und dunkel.
- **Ansichten:** Startseite ab- und angemeldet, Login, Registrieren, Dashboard, Transaktionen, Budgets, Kategorien; dazu Fehlermeldungen, Umbenennen und Ladefehler.
- **Konten:** `leer` (neu), `nackt` (ohne Kategorien), `voll` (lange Namen und Notizen, Millionenbetrag, überschrittene Budgets), `extrem` (grösster erlaubter Betrag).
- **FEHLER:** Seite breiter als Fenster, Überlauf, abgeschnittener Text, getrennte Wörter und Zahlen, Text oder Knopf ausserhalb, überlappende Texte, verdeckte Knöpfe, zu kleine Schrift auf Knöpfen, Skript- und Ladefehler.
- **hinweis:** schwacher Kontrast, sehr niedrige Knöpfe, umgebrochene Wörter über 30 Zeichen. Selbst entscheiden.
- **Klick-Rundgang:** jeder Link und Knopf jeder angemeldeten Seite bei 390×844 und 1366×768.

Danach die Übersichtsblätter `blatt_<Ansicht>_<light|dark>.png` selbst ansehen. Gewollte Ausnahmen stehen mit Grund in `KNOWN` im Skript.
Neue Seite oder neuer Zustand: eine Zeile in `scenes()` ergänzen.
