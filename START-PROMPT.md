# Anfangsprompt — neue Session in `/mnt/projects/ws-bridge/`

> Diesen Block in den neuen Chat kopieren. Nicht editieren — er fuehrt durch
> alle Pflicht-Lesungen + V1-Konversions-Logik + Bridge-Deployment.

---

```
Wir bauen heute die ws-bridge V1 — FastAPI-Multi-Projekt-Konverter
Webstudio-ssg → Astro-Komponenten, deployed unter bridge.webideas24.com
auf der SaaS docker-vm. Working-Directory ist /mnt/projects/ws-bridge/.

Lies zur Orientierung in DIESER Reihenfolge:

1. /mnt/projects/ws-bridge/CLAUDE.md
   (Mission, Library-First-Architektur, Stufe-3-Sicherheit, Best Practices,
    Skill-Verweise — diese Datei ist verbindlich)

2. /mnt/projects/ws-bridge/docs/spec.md
   (Input/Output-Schema, Section-Heuristiken, Responsive-V1-Prinzip,
    Was die Bridge NICHT versucht)

3. /mnt/projects/ws-bridge/NEXT-SESSION.md
   (operativer Plan: PFLICHT- und OPTIONAL-Block, exakte Schritte)

4. /mnt/projects/webstudio/CLAUDE.md
   (Pattern-Vorbild fuer SaaS-VM-Deploy + Caddy-Block + basic_auth)

5. /mnt/projects/webstudio/TECH-STACK.md
   (Bridge-Tech-Entscheidungen: FastAPI, BS4, tinycss2, Jinja2)

Stand 2026-05-01 (Skelett verifiziert):
- Webstudio Builder LIVE unter https://webstudio.webideas24.com
  (V1 fertig, Self-Host-Image gepinnt, 7 Container, 147 Migrations applied)
- ws-bridge-Skelett unter /mnt/projects/ws-bridge/ angelegt + verifiziert:
  * pyenv 2.6.28 in ~/.pyenv (bashrc-aktiviert)
  * Python 3.12.7 projekt-lokal (.python-version)
  * .venv mit allen Deps installiert
  * pytest 2/2 gruen, uvicorn live getestet
    (/health, /projects, /projects/irtours, /docs alle 200)
- Konversions-Logik in core/ ist STUB — wird in dieser Session implementiert
- Erstes Webstudio-Sample wird in dieser Session erstellt + verarbeitet
- Subdomain bridge.webideas24.com (basic_auth: joshko, separates PW oder gleiches)

Arbeitsmodus heute (Stufe 3 verbindlich):
- MANUELLE FREIGABE pro Schritt — kein Auto-Run, kein Durchrennen
- Vor jedem Compose-Edit / Caddyfile-Edit / docker compose up /
  caddy-deploy.sh deploy: kurz erklaeren WAS + WARUM, dann Go abwarten
- Beweisblock am Ende jedes Schritts (Tests, curl, docker ps,
  TLS-Cert) — "fertig"/"safe" erst nach gruenem Verify
- Bei Hindernis: stoppen, fragen, NICHT durchziehen

PFLICHT-Block heute (Session-Erfolg = das hier ist gruen):

1) Dev-Env reaktivieren (Smoke-Check)
   - cd /mnt/projects/ws-bridge && source .venv/bin/activate
   - python --version  (erwartet: 3.12.7)
   - pytest            (erwartet: 2/2 passed)

2) Erstes Webstudio-Sample
   - Im laufenden Webstudio Test-Projekt anlegen (Hero + Content + Footer,
     RESPONSIVE-PFLICHT: anders Mobile vs. Desktop)
   - SSG-Export downloaden, ablegen in samples/<datum>-irtours-test1/

3) Konversions-Logik V1 implementieren
   - core/parser.py — HTML-Section-Erkennung
   - core/css_parser.py — CSS + Media-Queries
   - core/sections.py — IR-Aufbau pro Section
   - core/astro_emitter.py — Jinja2-Templates fuer .astro-Output
   - api/convert.py — ZIP rein → Pipeline → ZIP raus
   - Snapshot-Tests via syrupy gegen das Sample

4) Container auf VM deployen
   - rsync nach docker-vm:/data/ws-bridge/
   - docker compose up -d --build
   - docker logs (uvicorn Listening)

5) Caddy-Block bridge.webideas24.com
   - bcrypt-Hash via httpd:alpine
   - Block in proj_seo_2026/Caddyfile.production
   - validate + User-Go + deploy

6) End-to-End-Test
   - curl -F file=@sample.zip bridge.webideas24.com/convert?project=irtours
   - Output-ZIP entpacken in proj_irtours/.../astro-frontend/src/components/generated/
   - pnpm build muss durchlaufen

7) Doku
   - STATUS.md (analog webstudio/STATUS.md)
   - IR-TOURS-ZUGANGSDATEN.md Block "ws-bridge"

OPTIONAL-Block (nur wenn Pflicht sauber durch + Zeit/Energie da):

8) Web-UI fuer Drag-Drop-Upload (HTMX/Alpine, kein React)
9) History-Endpoint /history?project=<slug>
10) Sprint BY in proj_irtours aktivieren — generated/-Ordner committen

NICHT heute:
- V2 Webhook-Trigger / Auto-Git-Push
- V3 Multi-Tenant-Auth
- BX2-Aufraeumen Lovable-Ordner
- Webstudio Wildcard-Cert

Falls Pflicht-Block laenger dauert als ~3 h: Optional-Block streichen,
NICHT durchziehen. Pflicht-Block gruen = Session-Erfolg.

Bestaetige bevor du startest:
- [ ] CLAUDE.md gelesen
- [ ] docs/spec.md gelesen (insbesondere Responsive-V1-Prinzip)
- [ ] NEXT-SESSION.md gelesen
- [ ] Stufe-3-Vorgehen verstanden
- [ ] aktueller Plan-Block: PFLICHT-Block Punkt 1 (Dev-Env Smoke-Check)
```

---

## Hinweise zur Verwendung

- Block kopieren + in neuen Chat einfuegen — Claude liest die Files und stellt sich auf Stufe-3 ein
- Working-Directory-Wechsel passiert automatisch durch Lesen der CLAUDE.md
- Pflicht-Block ist exakt 7 Schritte; Optional-Block 3 Schritte
- Schritt 1 ist nur noch Smoke-Check (Dev-Env ist eingerichtet) — falls .venv weg: `python -m venv .venv && pip install -e ".[dev]"` (pyenv liefert 3.12.7 automatisch via .python-version)
- Falls die Bridge **vor** dem ersten Webstudio-Sample deployed werden soll: Schritt 2 ueberspringen, Schritt 6 spaeter holen

## Verweise

- [`CLAUDE.md`](CLAUDE.md) — Lese-Reihenfolge + Best Practices
- [`docs/spec.md`](docs/spec.md) — Input/Output-Schema
- [`NEXT-SESSION.md`](NEXT-SESSION.md) — operativer Plan
- [`README.md`](README.md) — Public-Facing-Erklaerung
