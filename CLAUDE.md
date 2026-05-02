# CLAUDE.md — ws-bridge

> Wird beim Wechsel in `/mnt/projects/ws-bridge/` automatisch gelesen.
> Stand: **Skelett angelegt 2026-05-01, V1-Implementation in Folge-Sprint.**

## Mission

**FastAPI-Multi-Projekt-Service** der Webstudio-`ssg`-Exports in Astro-Komponenten konvertiert.
- **Input:** ZIP von Webstudio-CLI (HTML+CSS+JS+Assets)
- **Output:** ZIP mit `.astro` + `.css` + `assets/` pro Section
- **Multi-Projekt:** Pro Kunde eine YAML-Config unter `configs/<slug>.yaml`

Detail in [`docs/spec.md`](docs/spec.md).

## Architektur (Library-First)

```
src/ws_bridge/
├── core/            # PURE LOGIK (testbar ohne HTTP)
│   ├── parser.py
│   ├── css_parser.py
│   ├── sections.py
│   └── astro_emitter.py
├── api/             # FastAPI-Schale (V1)
│   ├── health.py
│   ├── projects.py
│   └── convert.py
├── config.py        # Pydantic ProjectConfig + Service-Settings
└── main.py          # FastAPI-App + uvicorn-Entry
```

**Folgen:**
- V1 = HTTP-Endpoints + Web-UI
- V2 = Webhook-Handler + Git-Push (im selben Service, kein Refactor `core/`)
- V3 = Multi-Tenant + Auth (kein Refactor `core/`)
- Notfall-CLI moeglich — direkter Aufruf von `core/`-Funktionen

## Pflicht-Lese-Reihenfolge fuer neue Sessions

1. **Diese `CLAUDE.md`** (Mission, Pattern, Sicherheits-Stufe)
2. **[`docs/spec.md`](docs/spec.md)** — Input/Output-Schema, Section-Heuristiken, Responsive-V1-Prinzip
3. **[`NEXT-SESSION.md`](NEXT-SESSION.md)** — operativer Plan + offene TODOs
4. **[`START-PROMPT.md`](START-PROMPT.md)** — falls neue Session: dort die Schritte, kopieren in den Chat
5. Bei Bezug zu Webstudio: `/mnt/projects/webstudio/CLAUDE.md` + `/mnt/projects/webstudio/TECH-STACK.md`
6. Bei Bezug zu IR-Tours-Astro: `/mnt/projects/proj_irtours/sessions/sprints/SPRINT_BY_WEBSTUDIO_BRIDGE_INTEGRATION.md`

## Sicherheits-Stufe (Stufe 3, gilt durchweg)

Bridge-Setup beruehrt:
- Auth-Layer (Caddy basic_auth, eventuell Webhook-Tokens spaeter)
- Caddy-Subdomain mit TLS-Cert
- Container im `proxy-network`
- File-Upload-Endpoint (DoS-Schutz, Path-Traversal-Schutz)

Daraus folgt **Stufe 3** verbindlich:
1. **Manuelle Freigabe pro Schritt** — vor jedem Compose-/Caddy-Edit + jedem Deploy
2. **Beweisblock am Ende** — `curl`/`docker ps`/Logs, nicht „funktioniert"
3. **„safe" / „fertig" erst nach gruenem Verify**
4. Bei Hindernis: stoppen, fragen, klaeren — nicht durchrennen

## Best Practices (verbindlich)

### Library-First
- **`core/` ohne FastAPI-Imports.** Pure-Funktionen, testbar mit pytest. Wenn ein
  Test Bridge-HTTP startet → Indikator dass Logik in `api/` rutscht statt in `core/`.
- **`api/` duenn halten.** Routes nehmen Input, validieren via Pydantic, rufen
  `core/`-Funktion, packen Result in Response.

### Multi-Projekt-Hygiene
- **Slug-Validierung Pflicht** — `^[a-z][a-z0-9-]{1,30}$`. Kein Path-Traversal moeglich.
- **Configs read-only mounten** im Container — Bridge liest, schreibt nie zurueck
- **Output strikt getrennt pro Projekt** — kein Cross-Tenant-Data-Leak

### Upload-Security
- **ZIP-Groesse limitieren** (`WS_BRIDGE_MAX_UPLOAD_MB`, default 50) — DoS-Schutz
- **ZIP-Inhalt validieren** vor Extraction — keine `..`-Pfade, keine Symlinks
- **Output-tmp aufraeumen** nach Antwort

### File-Limits (global)
| Datei | Max | bei Ueberschreitung |
|---|---|---|
| Python (.py) | 500 | in Module aufteilen, NICHT durchziehen |
| YAML | — | thematisch trennen wenn unuebersichtlich |
| Markdown | — | „aktuelle Wahrheit oben, Iterationen unten"-Struktur |

## Skills die hier helfen

| Skill | Wofuer |
|---|---|
| `/setup-claude-env` | Erst-Einrichtung Claude-Code-Umgebung fuer dieses Projekt |
| `/fastapi` | Best-Practices fuer FastAPI-Routes, Pydantic, Async |
| `/caddy` | Reverse-Proxy-Konfig + Subdomain einrichten (`bridge.webideas24.com`) |
| `/server-admin` | VM-Operations (rsync, docker compose up, Logs) |
| `/dokumentenaustausch` | Geheimnisse + Zugangsdaten zentral ablegen |
| `/session-start` / `/session-end` | Session-Hygiene + next-session.md aktuell halten |
| `/find-skills` | wenn unklar ob es einen Skill fuer einen Use-Case gibt |
| `/module-smoke-test` | Vor + nach Refactor visuelle/funktionale Smoke-Tests |
| `/coderabbit:review` | Code-Review per AI vor Commit |

## Operative Befehle

### Lokal entwickeln (Quick-Start)

```bash
cd /mnt/projects/ws-bridge
python3 -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
pytest                                   # Tests laufen
uvicorn ws_bridge.main:app --reload --port 8000
# → http://localhost:8000/health
```

### Container-Build + Run lokal

```bash
docker build -t ws-bridge:dev -f infrastructure/Dockerfile .
docker run --rm -p 8000:8000 -v "$(pwd)/configs:/app/configs:ro" ws-bridge:dev
curl http://localhost:8000/health
```

### Auf SaaS-VM deployen (V1)

```bash
ssh docker-vm 'sudo mkdir -p /data/ws-bridge && sudo chown joshko:joshko /data/ws-bridge'
rsync -av /mnt/projects/ws-bridge/ docker-vm:/data/ws-bridge/ --exclude=.venv --exclude=samples/
ssh docker-vm 'cd /data/ws-bridge/infrastructure && docker compose up -d --build'
```

### Caddy-Block (separat, nach Compose-up)

In `/mnt/projects/proj_seo_2026/infrastructure/Caddyfile.production`:
```caddyfile
bridge.webideas24.com {
    encode gzip zstd
    basic_auth { joshko $2y$14$... }
    header { /* gleiche Header wie pdf/webstudio */ }
    reverse_proxy ws-bridge:8000
}
```

## Geschuetzte Pfade

| Pfad | Grund |
|---|---|
| `configs/<kunde>.yaml` | Kundenkonfig — Edits = Stufe 3 |
| `samples/` (gitignored) | Echte Webstudio-Exports, oft mit eigentlich-mal-gemeinten Inhalten |
| `infrastructure/docker-compose.yml` + `Dockerfile` | Live-Konfig — Edits = Stufe 3 |

## Sprache

Deutsch antworten, korrekte Umlaute (ä, ö, ü, ß — keine ae/oe/ue/ss in UI-Texten).
Code-Identifiers + technische Begriffe bleiben Englisch.

## Pflicht bei jeder neuen Session

1. Bestaetige dass diese `CLAUDE.md` gelesen wurde
2. Nenne den aktuellen Plan-Block aus `NEXT-SESSION.md`
3. Stufe-3-Vorgehen quittieren (manuelle Freigabe + Beweisblock)
4. Falls Compose-/Caddy-Edit kommt: erst zeigen, User-Go einholen, dann ausfuehren
