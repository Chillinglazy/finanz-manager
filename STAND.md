# Finanz-Tracking – Stand
Stand: 27.12.2026 14:51

## Jetzt
- Version 0.1.0: MVP fertig (Login, Kategorien, Transaktionen, Budgets, Dashboard, Startseite), läuft lokal auf http://localhost:8080.
- Build und alle 9 Tests grün (27.12.2026). Noch nicht im Internet veröffentlicht.
- Zuletzt: Projekt-Ordnung angelegt, erster Optik-Lauf mit 10 reparierten Fehlern. Branch `chore/projekt-ordnung`, Pull Request noch zu öffnen.

## Offene Fragen an mich
- [ ] Hosting: Render, Railway oder etwas anderes? Datenbank vom selben Anbieter oder Supabase-Postgres?
- [ ] Nur für mich oder auch für fremde Nutzer? (Bei Fremden braucht es Datenschutzerklärung, Konto löschen und Passwort vergessen.)
- [ ] Markengrün: Weisse Schrift auf grünen Knöpfen ist etwas schwach (Kontrast 3,77, empfohlen 4,5). Dunkleres Grün `#047857` nehmen?
- [ ] Höchstbetrag senken? Beträge um eine Billion Euro brechen in den Dashboard-Kacheln um.

## Offen
### Als Nächstes
- [ ] `/alles-pruefen` laufen lassen, vor der Veröffentlichung
- [ ] Vor der Veröffentlichung absichern: Bremse gegen Passwort-Raten beim Login (fehlt), Session-Cookie auf `secure` für HTTPS (nicht gesetzt)
- [ ] Deployment (wartet auf die Hosting-Frage oben)
### Später / Ideen
- [ ] Auf echtem iPhone prüfen, ob Safari beim Antippen der Eingabefelder hineinzoomt (Schrift 14 px)
- [ ] Transaktionen bearbeiten (heute nur anlegen und löschen)
- [ ] Rückfrage vor dem Löschen einer Transaktion (bei Kategorien gibt es sie schon)
- [ ] Passwort vergessen/ändern und Konto löschen (gibt es noch nicht)

## Erledigt zuletzt (max. 10, älteres → verlauf.md)
- ✅ 27.12. Optik: 10 Fehler repariert, vor allem auf dem Handy (d034792)
- ✅ 27.12. Projekt-Ordnung angelegt
- ✅ 05.11. Navigation aufgeräumt, Abmelden auf der Startseite (PR #13)
- ✅ 05.11. Symbole in der Navigation (PR #11)
- ✅ 05.11. Lokaler Start mit Docker unter Windows (PR #9, #10)
- ✅ 04.11. Umstellung auf Java/Spring Boot gemergt (PR #8)
