# Finanz-Tracking – Verlauf
Neuestes oben.

## Nachtrag 27.12.2026 14:51 – Erster Optik-Lauf
- 378 Bildschirme (27 Ansichten, 7 Grössen, hell und dunkel) und 122 Klicks geprüft, mit H2 statt PostgreSQL und nur in Chrome.
- 10 Fehler repariert: Seiten breiter als das Handy, Beträge mitten in der Zahl umgebrochen, abgeschnittene Namen, schwaches Rot, kleine Trefferflächen (d034792).
- Neues Werkzeug `tools/optik-pruefer.py`, Anleitung in `docs/optik-pruefer.md`.
- Build und 9 Tests grün.

## Nachtrag 27.12.2026 14:34 – Projekt geordnet
- Ziel: Jede neue Sitzung weiss sofort, wo das Projekt steht.
- Neu: STAND.md, ENTSCHEIDE.md, verlauf.md, AGENTS.md, archiv/, docs/projekt-konzept.md, fünf Agenten in .claude/agents/.
- CLAUDE.md gekürzt; Ordner und Konventionen stehen jetzt in docs/architektur.md.
- Die Fortschritt-Listen aus README.md und CLAUDE.md sind hierher (Erledigtes) und nach STAND.md (Offenes) gezogen.
- Build und 9 Tests grün.

## Rückblick (aus Git und den alten Fortschritt-Listen)
- 05.11.2026: Navigation aufgeräumt: Login/Registrieren nur noch ein Link „🏠 Zur Startseite“, Startseite bietet Angemeldeten „🚪 Abmelden“ (PR #13). DevDocs.md ignoriert (PR #12).
- 04./05.11.2026: Symbole in der Navigation (PR #11). Logo führt zur Startseite, Startseite zeigt angemeldet „Zum Dashboard“, Login/Registrieren leiten Angemeldete weiter. Lokaler Start mit Docker Desktop + WSL2 (PR #9, #10).
- 31.10.2026: Umstellung auf Java: Spring-Boot-Backend mit REST-API, eigener Login, Flyway-Schema; Frontend in HTML/CSS/JS nachgebaut; Tests mit JUnit und MockMvc, mit PostgreSQL 16 durchgeklickt (PR #8, gemergt 04.11.).
- 29.10.2026: Projekt angelegt, Plan, MVP in Next.js + Supabase (Login, Kategorien, Transaktionen, Budgets, Dashboard, Startseite; bis PR #7).
