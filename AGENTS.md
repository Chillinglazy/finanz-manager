<!-- Kopie von CLAUDE.md für andere KI-Werkzeuge. Quelle ist CLAUDE.md. -->
# Finanz-Tracking – Projektregeln
Web-App für persönliche Finanzen (Kategorien, Transaktionen, Monatsbudgets, Dashboard). Mehrere Nutzer, jeder nur mit eigenen Daten.
Technik: Java 21 + Spring Boot 4, PostgreSQL + Flyway, Frontend in reinem HTML/CSS/JS ohne Build-Schritt.

> **Neue Sitzung: zuerst `STAND.md` lesen**, vor Änderungen `ENTSCHEIDE.md`. Grosse Dateien nur ausschnittweise.
> Jeden Wunsch / Fehler / Entscheid **sofort** in `STAND.md`; Erledigtes dort rausnehmen → `verlauf.md`.

## Aufbau
- `STAND.md` = Stand + **einzige** Offen-Liste · `ENTSCHEIDE.md` = meine Entscheide (Datum · Entscheid · Grund)
- `verlauf.md` = was wann gemacht wurde · `archiv/` = Sicherungen + Altes · `docs/` = Technik, Plan, Konzept
- **`docs/architektur.md` = Ordner und Konventionen im Detail: vor Code-Änderungen lesen**
- `src/main/java/de/finanzmanager/` = Backend, ein Paket pro Bereich · `src/main/resources/static/` = Frontend
- `src/main/resources/db/migration/` = Datenbankschema (Flyway) · `src/test/` = Tests

## Befehle
- `docker compose up -d` – PostgreSQL starten (Docker Desktop muss laufen)
- `./mvnw spring-boot:run` – App auf http://localhost:8080 (Windows: `.\mvnw.cmd`)
- `./mvnw test` – Tests (ohne Docker, mit H2) · `./mvnw package` – Tests + JAR in `target/`
- Schema ändern: neue Datei `src/main/resources/db/migration/V<n>__<name>.sql`, läuft beim Start automatisch
- Grosse Prüfung: `/alles-pruefen` (alle Agenten gleichzeitig, reparieren, zusammenführen, testen). Mit Schwerpunkt z. B. `/alles-pruefen tempo`.
- Agent `optik-pruefer` – bei sichtbaren Änderungen: klickt alles an, findet und repariert optische Fehler (Befehle: `docs/optik-pruefer.md`)
- Agent `funktions-pruefer` – bei neuen Abläufen: spielt wie ein Mensch mit Fehlern, findet Sackgassen
- Agent `tempo-pruefer` – bei „langsam“ und vor Veröffentlichungen: misst vorher/nachher
- Agent `sicherheits-pruefer` – vor Veröffentlichungen: greift nur lokal an und sichert Lücken ab
- Agent `clean-code` – nach grösseren Funktionen und vor Veröffentlichungen

## Arbeitsweise (immer)
1. Vor jeder Änderung sichern: eigener Branch, kleine, thematisch abgegrenzte Commits.
2. Selbst testen (`./mvnw test`, `./mvnw package`, echter Lauf), bevor „fertig“ gemeldet wird.
3. Danach STAND.md und verlauf.md nachführen, CLAUDE.md und README.md, wenn sich dort etwas ändert.
4. Ohne Nachfrage pushen und Pull Request öffnen, sobald Tests und Build grün sind – **nie direkt auf `main`**. Nach dem Merge lokal `git pull`.
5. Jede neue Funktion / jeder neue Knopf bekommt eine Schritt-für-Schritt-Erklärung für den Nutzer.
6. Bei jedem Feature fragen: „Was passiert, wenn genau dieses Teil ausfällt?“
7. Umlaute und Zeilenenden erhalten (unter Windows nicht mit PowerShell Get-/Set-Content).
8. Jede Änderung an CLAUDE.md sofort auch in AGENTS.md (Kopie, gleicher Inhalt).
9. **Clean Code:** kein Spaghetti-Code; Controller → Service → Repository getrennt; kleine Funktionen mit einer Aufgabe und sprechenden Namen; nichts doppelt (`common/`, `js/common.js` nutzen); keine festen Zahlen ohne Konstante + Kommentar; toter Code nach `archiv/`; keine neuen Compiler-Warnungen.
10. **Tempo:** in der Datenbank summieren und filtern, keine Abfragen in Schleifen; passende Datenstrukturen (Set/Map); lange Listen in Teilen laden; Assets klein; Ladezeit prüfen.
11. **Sicherheit:** jede Abfrage filtert auf den angemeldeten Nutzer (`findByIdAndUserId`), fremde IDs ergeben 404; Eingaben im Backend prüfen und begrenzen; DOM nur über `h(...)`, API nur über `api(...)`; nur bekannte, aktuelle Pakete; nur nötige Daten, mit Einwilligung.
12. Geld immer als Ganzzahl in Cent (`Money.parseEuroToCents`, `formatCents`). UI-Texte Deutsch, Code Englisch.

## Tabu
- Geheimnisse (Passwörter, Tokens, Keys, `.env`) nie in Doku, Chat oder git. Konten/Logins mache ich selbst.
- Nichts löschen, ohne zu fragen – lieber nach `archiv/`.
- Bestehende Flyway-Migrationen nie ändern. Geld nie als `double`. Nie Daten ohne `userId` laden. Kein `innerHTML` mit Nutzerdaten.
