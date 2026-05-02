# NEXT-SESSION — ws-bridge

> Stand: **2026-05-02** — Pivot auf Template-First-Workflow nach Webstudio-Recherche.
> Bridge V1-Code + synthetisches Fixture stehen, 34/34 Tests gruen.
> **Achtung:** Format-Annahmen ueber den Webstudio-ssg-Output sind nicht real
> verifiziert — siehe **`docs/UNVERIFIED-ASSUMPTIONS.md`** vor Code-Aenderungen.
> Naechste Session faengt im Webstudio-GUI an: `irtours-master-template` aufbauen.

---

## Was steht

✅ **Skelett komplett + verifiziert** unter `/mnt/projects/ws-bridge/`:
- pyproject.toml (Python 3.12, FastAPI + BS4 + tinycss2 + Jinja2 + pytest + syrupy)
- `src/ws_bridge/` mit Stubs + Health-Endpoint
- `configs/{_example.yaml, irtours.yaml}`
- `infrastructure/{Dockerfile, docker-compose.yml}` (proxy-network)
- `docs/spec.md`, `README.md`, `CLAUDE.md`, `START-PROMPT.md`
- pyenv 2.6.28, Python 3.12.7 in `.venv`, Deps installiert

✅ **Bridge-Parser V1 implementiert (2026-05-02):**
- `core/parser.py` — `parse_html`, `extract_stylesheet_links`
- `core/css_parser.py` — `parse_css`, `group_by_media`, `serialize_rule`
- `core/sections.py` — Heuristik-Klassifikation (`data-ws-section` → Klassen-Match → semantic-Tag-Fallback)
- `core/astro_emitter.py` — Inline-Jinja-Template mit `<style is:global>`-Block (Base-Rules + Media-Bloecke)
- `tests/fixtures/synthetic-stub/` — Hero+Content+Footer mit `@media (min-width: 768px)` 1→2 Spalten
- `tests/core/test_{parser,css_parser,sections,astro_emitter}.py` — 20/20 gruen, inkl. End-to-End-Pipeline

✅ **HTML-Quelle vom Hetzner gezogen** (`/mnt/projects/dokumentenaustausch/ws-bridge-import-quellen/2026-05-02-irtours/`):
- `index.html` (130 KB, Tailwind-Klassen `hidden lg:block`, `flex items-center gap-4` etc.) von `https://preview.ir-tours.de/`
- `_astro/{afrika-reisen.B5qCTbai,afrika-reisen.nqGTHE2q,index.DjeDEe7e}.css` (76 KB)
- `index-contao-live-vergleich.html` (179 KB, alte Contao-Live-Variante)
- `README.md` mit empirischem Klaerungs-Feld

✅ **Webstudio-Recherche abgeschlossen:**
- Webstudio kann **keine** komplette HTML-Site importieren (kein „Import HTML"-Button, kein URL-Import, kein ZIP-Upload).
- Was es kann: Command `pasteTailwind` (Label „Paste HTML with Tailwind classes") in der Command-Palette (Cmd+K). Liest Clipboard-HTML, konvertiert Tailwind-Utility-Klassen ueber UnoCSS-Wind4-Preset zu CSS-Properties. Custom-Klassen ohne mitkopiertes CSS landen ohne Styles. Quelle: `apps/builder/app/builder/shared/commands.ts:471-489`.
- Webstudio hat eine **Marketplace-Funktion**: in Project Settings → Marketplace kann ein Projekt als Template markiert werden. Pro Page Toggle „Include in Marketplace" + Category + Preview. Auf Self-Hosted-Instance ist die Marketplace lokal in der eigenen Postgres-DB → automatisch private Templates.

---

## Pivot — neuer Workflow Template-First

Statt direkt aus rohem ir-tours-HTML ein einmaliges Sample zu produzieren, bauen wir **einmal** ein Master-Template, von dem alle Sub-Projekte abstammen. Wirkt fuer Multi-Kunden-Pattern (Kampagnen, Landingpages, weitere Kunden):

```
   irtours-master-template (Webstudio Marketplace-Item)
              │
              ├─→ irtours-test1            (Bridge-Stresstest)
              ├─→ irtours-kampagne-fruehling
              ├─→ irtours-landingpage-bali
              └─→ ...
```

Bridge-Vorteil: Master-Template wird einmal sauber durch ws-bridge konvertiert, alle Folge-Exports sind Diff-Updates.

---

## Pflicht-Block fuer naechste Session

### Phase 1 — Master-Template bauen (User-Action, Webstudio-GUI)

1. https://webstudio.webideas24.com einloggen (basic_auth + DEV_LOGIN aus `IR-TOURS-ZUGANGSDATEN.md` Z. 215-216)
2. **„Create a blank project"**, Name `irtours-master-template`
3. Branding etablieren: Farbpalette, Typografie, Spacing-Scale (passend zu `preview.ir-tours.de`)
4. Standard-Sections von Hand bauen (oder als Inspiration aus `dokumentenaustausch/.../index.html` per `pasteTailwind` sektion-weise reinkippen):
   - Header / Navigation
   - Hero
   - Reise-Karten-Grid (Layout-Drift-Pflicht: Mobile 1-spaltig, Desktop ≥ 768px Mehr-Spaltig)
   - CTA-Block
   - Footer
5. Sections mit klarer Struktur — wenn moeglich `data-ws-section`-Attribute setzen oder semantische Tags verwenden (`<header>`, `<footer>`, `<nav>`)
6. Aufraeumen — eigene Custom-Klassen reduzieren, Tailwind-Utilities bevorzugen
7. **Project Settings → Marketplace** → Projekt als Template-Item markieren
8. Pro Page „Include in Marketplace" toggeln, Kategorie „IR-Tours", Preview-Image hochladen

### Phase 2 — Erstes echtes Sample (User-Action, Webstudio-GUI)

9. Neues Projekt `irtours-test1`, Variante **„Start from a template"** → `irtours-master-template` waehlen
10. Eine kleine Aenderung machen (Headline-Text, Farb-Akzent), damit der Roundtrip nicht trivial ist
11. ssg-Export ziehen — Webstudio CLI `pnpm cli build`, oder im UI suchen (Publish/Export-Bereich)
12. ZIP ablegen unter `/mnt/projects/ws-bridge/samples/2026-05-02-irtours-test1/`

### Phase 3 — Bridge-Konversion + Snapshot-Tests

13. Erst pruefen: ist die ssg-Struktur wie in `docs/spec.md` Z. 11-19 angenommen (`index.html`, `pages/<slug>/index.html`, `assets/`, `styles/index.css`)? Falls nein → **erst spec.md Z. 21 updaten**, **dann** Code anpassen.
14. Snapshot-Test `tests/core/test_irtours_sample_real.py` anlegen (syrupy gegen samples/2026-05-02-irtours-test1/)
15. Pipeline laufen lassen, Output reviewen
16. Falls Heuristiken am echten Sample nicht greifen: Spec erweitern, Code anpassen, Tests aktualisieren

### Phase 4 — Container-Deploy + Caddy-Block

17. SSH `docker-vm`, `/data/ws-bridge/` anlegen, rsync vom Repo, `docker compose up -d --build`
18. Caddy-Block `bridge.webideas24.com` analog zu webstudio.webideas24.com
19. End-to-End: ZIP via `curl -F` an `bridge.webideas24.com/convert?project=irtours` → konvertiertes ZIP zurueck → entpacken in `proj_irtours/.../astro-frontend/src/components/generated/` → `pnpm build` muss durchlaufen

### Phase 5 — Doku

20. `STATUS.md` analog zu `webstudio/STATUS.md`
21. `IR-TOURS-ZUGANGSDATEN.md` Block „ws-bridge" ergaenzen
22. CLAUDE.md / NEXT-SESSION.md slim halten

---

## Parallel-Arbeit (nicht blockiert von User-GUI)

Waehrend Phase 1+2 laufen, kann Bridge-seitig weiterentwickelt werden, **ohne** auf das echte Sample zu warten:

- `api/convert.py` — ZIP-Extract → core-Pipeline → ZIP-Pack als HTTP-Endpoint
  - ZIP-Validation (Path-Traversal-Schutz, Size-Limit `WS_BRIDGE_MAX_UPLOAD_MB`)
  - Project-Slug-Validierung (`^[a-z][a-z0-9-]{1,30}$`)
  - Output strikt pro Projekt getrennt
- HTTP-Tests fuer `/convert` mit dem Minimal-Fixture als ZIP-Eingabe
- Optional: Drag-Drop-Web-UI (HTMX/Alpine, klein) fuer einfacheres Upload statt nur curl

---

## Caveats / Offene Annahmen

**Vollstaendiges Annahme-Inventar + Validations-Checkliste: `docs/UNVERIFIED-ASSUMPTIONS.md`**

Kurz die wichtigsten Punkte:

- **ssg-Output-Format nicht verifiziert** — Pipeline-Code (`core/pipeline.py`) basiert auf Annahmen aus `docs/spec.md` Z. 11-19, die selbst Vermutung sind. Erst echtes Sample (Phase 2) zeigt Realitaet. Tests sind gruen, aber gegen synthetisches Fixture (`tests/fixtures/synthetic-stub/`).
- **Section-Heuristiken auf `data-ws-section` ausgelegt** — Webstudio markiert intern eher `data-ws-id`. Im Master-Template darauf achten, dass Top-Level-Sections semantisch klar sind, ggf. `data-ws-section` haendisch setzen.
- **pasteTailwind konvertiert UnoCSS-Wind4** — Tailwind-Utility-Klassen werden beim Paste zu CSS-Properties **konvertiert**. Heisst: im finalen ssg-Output stehen wahrscheinlich keine `flex md:gap-4`-Utilities mehr, sondern Custom-Klassen + entsprechende CSS-Rules. Bridge muss damit klarkommen.
- **Custom-Klassen verlieren Styles beim pasteTailwind** — `_astro/*.css` aus dem ir-tours-Bundle wird nicht mit-importiert. Im Master-Template entweder Tailwind-Utilities ueberall, oder das relevante CSS manuell in den Style-Editor einfuegen.

Vor Code-Anpassungen: erst `docs/UNVERIFIED-ASSUMPTIONS.md` Validations-Checkliste durchgehen, dann spec.md updaten, dann Code, dann Tests.

---

## NICHT in dieser Session

- V2 Webhook-Trigger
- V2 Auto-Git-Push
- V3 Multi-Tenant-Auth
- Webstudio Wildcard-Cert (separater Folge falls Canvas-Iframe-Issue)

---

## Sicherheitsstufe

Stufe 3 fuer Container-Deploy + Caddy-Block (Phase 4). Stufe 2 fuer Bridge-Code/Tests/Doku.

- Manuelle Freigabe pro Compose/Caddy-Edit
- Beweisblock am Ende jedes Schritts
- Bei Hindernis stoppen, fragen, NICHT durchrennen

---

## Skill-Pointer

| Skill | Wann |
|---|---|
| `/session-start` | Session-Beginn |
| `/fastapi` | bei `api/convert.py` |
| `/caddy` | bei Caddy-Block |
| `/server-admin` | bei Container-Deploy |
| `/dokumentenaustausch` | Zugangsdaten / Quellen-Bundle |
| `/coderabbit:review` | vor Commit |
| `/session-end` | Session-Ende |

---

## Querverweise

- `/mnt/projects/dokumentenaustausch/ws-bridge-import-quellen/2026-05-02-irtours/` — HTML+CSS-Quelle + GUI-Anleitung
- `/mnt/projects/dokumentenaustausch/IR-TOURS-ZUGANGSDATEN.md` — Logins
- `/mnt/projects/webstudio/STATUS.md` — Webstudio V1 (Quelle der ssg-Exports)
- `/mnt/projects/webstudio/TECH-STACK.md` — Bridge-Tech-Entscheidungen
- `/mnt/projects/proj_irtours/sessions/sprints/SPRINT_BY_WEBSTUDIO_BRIDGE_INTEGRATION.md` — Astro-Empfaenger-Seite
- `/mnt/projects/proj_seo_2026/infrastructure/Caddyfile.production` — Caddy-Konfig zentral
