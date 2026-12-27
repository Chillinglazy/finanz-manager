# Projekt-Konzept: So arbeiten wir hier

## Steuer-Dateien
| Datei | Zweck |
|---|---|
| `CLAUDE.md` | Kurze Regeln, wird jede Sitzung geladen |
| `AGENTS.md` | Genaue Kopie für andere KI-Werkzeuge |
| `STAND.md` | Stand und einzige Offen-Liste |
| `ENTSCHEIDE.md` | Entscheide mit Datum und Grund |
| `verlauf.md` | Was wann gemacht wurde |
| `README.md` | Einstieg: starten, Befehle, REST-API |
| `docs/architektur.md` | Ordner und Konventionen im Detail |
| `docs/plan.md` | Stack und MVP-Plan |

## Ordner
- `src/main/java/de/finanzmanager/` Backend · `src/main/resources/static/` Frontend · `src/main/resources/db/migration/` Datenbankschema · `src/test/` Tests
- `docs/` Doku · `archiv/` Altes · `.claude/agents/` Prüf-Agenten · `target/` Build-Ergebnis (nicht im Git)

## Ablauf jeder Änderung
1. `STAND.md` und `ENTSCHEIDE.md` lesen, Wunsch sofort in `STAND.md` eintragen.
2. `git switch main`, `git pull`, dann `git switch -c <art>/<thema>` (z. B. `feature/transaktion-bearbeiten`).
3. Umsetzen in kleinen Commits, neue Logik mit Test in `src/test/`.
4. Testen: `./mvnw package` (enthält alle Tests). Sichtbares zusätzlich echt ansehen: `docker compose up -d`, `./mvnw spring-boot:run`, http://localhost:8080.
5. Passenden Agenten laufen lassen (siehe `CLAUDE.md`, „Befehle“).
6. Doku: Punkt in `STAND.md` abhaken, `verlauf.md` ergänzen; `CLAUDE.md` und `AGENTS.md` immer zusammen ändern.
7. Branch pushen, Pull Request öffnen. Nach dem Merge: `git switch main`, `git pull`.

## Tabus
- Keine Geheimnisse in Git, Doku oder Chat; `.env` bleibt lokal, Vorlage ist `.env.example`.
- Bestehende Flyway-Migrationen nie ändern, sonst startet die App mit vorhandener Datenbank nicht mehr.
- Nichts löschen ohne Rückfrage, nie direkt auf `main` pushen.
