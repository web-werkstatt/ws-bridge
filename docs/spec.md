# ws-bridge — Spec

> **Stand 2026-05-02:** V1-Code ist drin (Pipeline + HTTP-Endpoint), Tests gruen,
> ABER Format-Annahmen unten sind nicht an einem echten Webstudio-ssg-Export
> verifiziert. Vor Korrektur/Erweiterung: **`docs/UNVERIFIED-ASSUMPTIONS.md`**
> lesen. Diese Datei ist **lebendes Dokument** — Felder werden mit
> Sample-Befunden konkretisiert.

---

## Input — Webstudio-ssg-Export

Webstudio's `ssg`-Template (siehe `packages/cli/templates/ssg/`) produziert:

```
<project-export>/
├── index.html
├── pages/<slug>/index.html         # weitere Seiten
├── assets/                         # Bilder, Fonts, sonstiges
└── styles/index.css                # Atomic-CSS oder lesbar (je nach Setting)
```

**TODO mit erstem Sample:** Exakte Struktur dokumentieren (Klassen-Konvention,
ob Atomic-CSS oder readable, Image-Format-Konvention).

---

## Section-Heuristiken

| Section-Typ | Hinweise im HTML |
|---|---|
| `hero` | `<section data-ws-section="hero">`, oder `<header>` mit hero-Klasse, oder erste Section mit Headline + CTA |
| `cta` | Klassen `cta`, `call-to-action`, oder Section mit Button-Cluster |
| `footer` | `<footer>` |
| `header` / `navigation` | `<header>` oder `<nav>` |
| `gallery` | Klassen `gallery`, oder Image-Grid mit ≥ 4 Bildern |
| `testimonials` | Klassen `testimonials`, oder Quote-Pattern |

**TODO:** Heuristiken am ersten Sample validieren + ggf. erweitern.

---

## Output — Astro-Komponenten

Per Project-Config konfigurierbar (siehe `configs/<slug>.yaml` → `output:`).

### Default-Struktur

```
<astro-frontend>/
├── src/components/generated/
│   ├── Hero.astro
│   ├── CtaSection.astro
│   ├── Footer.astro
│   └── ...
├── src/styles/generated/
│   ├── hero.css
│   ├── cta.css
│   └── ...
└── public/generated/
    ├── images/
    └── fonts/
```

**Naming:** PascalCase fuer Komponenten (Hero, CtaSection, Footer), kebab-case fuer CSS.

---

## Responsive-Verhalten (Pflicht-Abschnitt — Bridge-V1-Prinzip)

### Erkennung

- Media Queries aus dem Webstudio-CSS-Output werden via tinycss2 als `@media`-Bloecke erkannt
- Tailwind-Responsive-Klassen (`md:`, `lg:`, etc.) bleiben in den HTML-Klassen-Attributen unangetastet

### V1-Strategie: 1:1-Passthrough

**Bridge-V1 fuehrt KEINE intelligente Konvertierung** durch:
- Media Queries werden so durchgereicht wie sie sind (Original-Breakpoint-Werte erhalten)
- CSS-Klassen werden nicht umbenannt
- Tailwind-Praefixe werden nicht durch Astro-spezifische Mechanismen ersetzt

### Was die Bridge **nicht** transformiert (wichtig!)

- Custom CSS-Property-Werte (var(--xxx))
- `clamp()`, `min()`, `max()` Funktionen
- Aspect-Ratio-Hacks
- Container-Queries (sind eh nicht Media-Query-basiert)

### Layout-Drift-Schutz

**Sample-Erstpflicht:** das erste Webstudio-Testprojekt muss enthalten:
- 1 Section mit sichtbar anderem Desktop- vs. Mobile-Layout
- 1 CTA/Content-Block mit umsortierten/gestapelten Elementen auf Mobile
- 1 nachpruefbare Breakpoint-Regel (z. B. 2-spaltig Desktop, 1-spaltig Mobile)

Diff-Screenshots Webstudio-Canvas vs. Astro-Output vor V1-Release.

---

## API-Vertrag (V1)

### `POST /convert?project=<slug>`

| | |
|---|---|
| Method | POST |
| Body | `multipart/form-data`, Feld `file` = Webstudio-ssg-ZIP |
| Query | `project` = Slug aus configs/, validiert gegen `^[a-z][a-z0-9-]{1,30}$` |
| Limit | `WS_BRIDGE_MAX_UPLOAD_MB` (default 50) |
| Response 200 | `application/zip` mit `<output-bundle>.zip` |
| Response 400 | Falscher Mime-Type, ZIP nicht parsebar, Project-Config-Validierung-Fehler |
| Response 404 | `project` ist kein bekannter Slug |
| Response 413 | Upload zu gross |
| Response 500 | Konvertierungs-Fehler (Logs pruefen) |

### `GET /projects`

Liste konfigurierter Projekte aus `configs/*.yaml`:

```json
[
  {"slug": "irtours", "display_name": "IR-Tours"},
  {"slug": "kunde2", "display_name": "Kunde 2"}
]
```

### `GET /health`

Liveness-Probe — `{"status": "ok"}` wenn der Service hoch ist.

---

## Was die Bridge **nicht** versucht

- **Komplexe Interaktionen** — JavaScript-getriebene UI bleibt manuell (Astro-Islands)
- **CMS-Anbindung** — Bridge ist statischer Komponenten-Generator, kein Content-Pipeline
- **Backend-Calls** — Webstudio-Forms etc. werden als reine HTML-Stubs uebernommen
- **Custom Fonts via Google Fonts API** — werden als Asset-References belassen, manuell einbinden
- **A/B-Tests, Analytics-Snippets** — werden ignoriert oder als TODO markiert

---

## V2 (geplant, nicht V1)

- Auto-Webhook-Trigger nach Webstudio-Publish
- Git-Push direkt in Kunden-Repo via SSH-Deploy-Key
- PR-Erstellung via `gh pr create`
- History-Endpoint `/history?project=<slug>`
- Build-Cache: gleiche Section schon konvertiert → reuse
