# Architektur und Konventionen

Technik im Detail (bis 27.12.2026 Teil von `CLAUDE.md`). Kurzregeln: [CLAUDE.md](../CLAUDE.md).

## Projekt
Finanz-Tracking-Web-App: Web-App zur Verwaltung persönlicher Finanzen. Mehrere Nutzer, jeder mit eigenem Account und eigenen Daten.
Kernfunktionen: Kategorien, Transaktionen (Einnahmen/Ausgaben), monatliche Budgets pro Kategorie, Dashboard.
Details zum MVP: [docs/plan.md](plan.md).

## Stack
- Backend: Java 21, Spring Boot 4 (Web MVC, Security, Data JPA, Flyway), Maven (`./mvnw`)
- Datenbank: PostgreSQL (lokal per `docker compose`), Tests mit H2 im PostgreSQL-Modus
- Frontend: reines HTML, CSS und JavaScript ohne Framework und ohne Build-Schritt
- Hosting: offen (Java-fähig, z. B. Render oder Railway)

## Ordnerstruktur
- `src/main/java/de/finanzmanager/` – Backend, ein Paket pro Bereich:
  - `user/` – `AppUser`, Login/Registrierung (`AuthController`), `AppUserPrincipal` (per `@AuthenticationPrincipal` in Controllern)
  - `category/`, `transaction/`, `budget/` – jeweils Entity, Repository, Service, Controller
  - `budget/BudgetService.overview` – Budgets und Ausgaben pro Kategorie für einen Monat (auch fürs Dashboard)
  - `dashboard/` – Monatsübersicht
  - `config/SecurityConfig.java` – Session-Login, CSRF per Cookie `XSRF-TOKEN`, `/api/**` braucht Anmeldung, 401 statt Redirect
  - `config/WebConfig.java` – schöne URLs (`/dashboard` → `dashboard.html`); neue Seiten dort eintragen
  - `common/` – `ApiException` (Fehler mit deutscher Meldung → JSON `{"error": ...}`), `Money` (Euro-Text → Cent), `Months` (`YYYY-MM`)
- `src/main/resources/static/` – Frontend: eine HTML-Datei pro Seite, `js/common.js` (API-Aufrufe, `currentUser`, `icon`, `logoutButton`, `formatCents`, Monate, Kopfzeile, `budgetBar`), ein Skript pro Seite, `css/style.css`
- `src/main/resources/db/migration/` – Flyway-Migrationen (`V2__beschreibung.sql` usw.), nie bestehende Dateien ändern
- `src/main/resources/application.properties` – Konfiguration, DB über `DB_URL`, `DB_USER`, `DB_PASSWORD`
- `src/test/` – JUnit-Tests (`ApiIntegrationTest` mit MockMvc)
- `docs/` – Planung und Dokumentation

## Konventionen
- Sicherheit: Jede Tabelle mit Nutzerdaten hat eine `user_id`. Jede Abfrage im Service filtert auf den angemeldeten Nutzer (`findByIdAndUserId` usw.); fremde IDs ergeben 404. Nie Daten ohne `userId` laden.
- Geldbeträge als Ganzzahl in Cent (`long` / `bigint`), nie als `double`. Eingaben als Text („12,50“) an die API, Umrechnung mit `Money.parseEuroToCents`. Anzeige im Frontend mit `formatCents` (`Intl.NumberFormat('de-DE', { style: 'currency', currency: 'EUR' })`).
- Datum als `LocalDate` / `date`; Budgets beziehen sich auf einen Monat (erster Tag des Monats). Monate in der API als `?month=YYYY-MM`, in Seiten-URLs als `?monat=YYYY-MM`.
- Frontend: DOM nur über `h(...)` aus `common.js` bauen (kein `innerHTML` mit Nutzerdaten), API nur über `api(...)` (setzt CSRF-Header, leitet bei 401 zum Login).
- Klassen in PascalCase, ein Paket pro Fachbereich, Konstruktor-Injection.
- UI-Texte und Fehlermeldungen auf Deutsch, Code und Bezeichner auf Englisch.
- Secrets nur als Umgebungsvariablen (nicht committen); Vorlage in `.env.example` pflegen.

