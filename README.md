# ws-bridge

> **Webstudio-ssg → Astro-Komponenten Konverter (Multi-Projekt-FastAPI-Service)**

Halbautomatischer Importer fuer das 3-Stufen-Modell:

```
Webstudio (visuelle Authoring-Werkstatt)
        ↓ ssg-Export (HTML+CSS+Assets)
ws-bridge (DIESER SERVICE)
        ↓ POST /convert?project=<slug>
Astro-Frontend (src/components/generated/*.astro)
        ↓ git diff → Review → Commit
Production-Build
```

Bewusste Limits — Bridge ist **kein perfekter Compiler**, sondern ein Normalizer
+ Scaffolder mit anschliessendem Human-Pass (~70-80 % automatisiert, 20-30 %
kuratiert).

## Schnell-Start (lokal)

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn ws_bridge.main:app --reload --port 8000
# → http://localhost:8000/health
# → http://localhost:8000/docs (FastAPI-Swagger-UI)
```

## Architektur

| Schicht | Inhalt |
|---|---|
| `src/ws_bridge/core/` | Pure Konversions-Logik (BeautifulSoup4, tinycss2, Jinja2) ohne HTTP-Abhaengigkeit |
| `src/ws_bridge/api/` | FastAPI-Routen — duenne Schale auf `core/` |
| `src/ws_bridge/config.py` | Pydantic-Settings + ProjectConfig-Loader |
| `src/ws_bridge/main.py` | App-Komposition + uvicorn-Entry |
| `configs/<slug>.yaml` | Pro-Kunde-Konfig (Output-Pfade, Tailwind-Version, Section-Heuristiken) |
| `infrastructure/` | Dockerfile + docker-compose.yml (proxy-network, kein Host-Port) |
| `docs/spec.md` | Input/Output-Schema, Section-Heuristiken, Responsive-V1-Prinzip |

## Multi-Projekt

Jeder Kunde bekommt eine YAML-Config unter `configs/<slug>.yaml` (siehe
`configs/_example.yaml`). Der `slug` validiert gegen `^[a-z][a-z0-9-]{1,30}$`
(kein Path-Traversal moeglich).

```yaml
slug: kunde
display_name: "Kunde GmbH"
output:
  components_dir: src/components/generated/
  styles_dir:     src/styles/generated/
  assets_dir:     public/generated/
sections:
  heuristics: [hero, cta, footer, header, navigation]
  naming: PascalCase
```

## API (V1)

| Method | Pfad | Zweck |
|---|---|---|
| `POST` | `/convert?project=<slug>` | ZIP rein, ZIP raus mit `.astro` + `.css` + `assets/` |
| `GET` | `/projects` | Liste konfigurierter Projekte |
| `GET` | `/projects/{slug}` | Detail-Config eines Projekts |
| `GET` | `/health` | Liveness-Probe |

## Tests

```bash
pytest                          # alle Tests
pytest tests/core               # nur Konversions-Logik (schnell)
pytest tests/api                # FastAPI-Smoke-Tests
```

Snapshot-Tests via `syrupy` fuer Konversions-Output (mit erstem echten Sample).

## Deployment

Pattern-konsistent mit anderen Werkstatt-Services (postiz, pdf, webstudio):
- `proxy-network` extern, kein Host-Port-Binding
- Caddy basic_auth davor auf eigener Subdomain (`bridge.webideas24.com`)
- Bind-Mount fuer `configs/` (live editierbar ohne Container-Restart)

Detail siehe [`CLAUDE.md`](CLAUDE.md) Abschnitt „Operative Befehle".

## Status

🟡 **V1-Code drin (Stand 2026-05-02)** — Pipeline (`core/pipeline.py`) +
HTTP-Endpoint (`api/convert.py`) + 34 Tests gruen.

ABER: Format-Annahmen ueber den Webstudio-ssg-Output sind **nicht** gegen
einen echten Export verifiziert. Tests laufen gegen ein synthetisches Fixture
(`tests/fixtures/synthetic-stub/`), das per Definition den Annahmen
entspricht — Zirkelschluss. Inventar + Validations-Checkliste in
[`docs/UNVERIFIED-ASSUMPTIONS.md`](docs/UNVERIFIED-ASSUMPTIONS.md).

Naechster Schritt: User baut `irtours-master-template` im Webstudio-GUI,
exportiert Sample, dann werden die Annahmen am echten Output validiert.

Detail in [`NEXT-SESSION.md`](NEXT-SESSION.md).

## Verwandte Repos

- [`webstudio-is/webstudio`](https://github.com/webstudio-is/webstudio) — Webstudio-Source (AGPL)
- [`web-werkstatt/webstudio-self-host-werkstatt`](https://github.com/web-werkstatt/webstudio-self-host-werkstatt) — Self-Host-Setup-Template fuer Webstudio Builder
- IR-Tours-Astro-Frontend — Empfaenger der konvertierten Komponenten

## Lizenz

MIT.
