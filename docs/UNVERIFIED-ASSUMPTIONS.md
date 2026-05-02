# Unverifizierte Annahmen — Bridge V1

> **Stand: 2026-05-02**
> **Status: Code laeuft, aber Webstudio-Output-Format wurde noch nicht real geprueft.**

## Achtung — Lesen bevor du den Bridge-Code anfasst

Die V1-Konversion wurde gegen ein **selbst-konstruiertes** Fixture entwickelt
(`tests/fixtures/synthetic-stub/`), nicht gegen einen echten
Webstudio-`ssg`-Export. Es gibt zum Stand dieser Datei **keinen** echten
Sample im Repo. Naechster Schritt: User exportiert Sample aus
`irtours-master-template` ueber das Webstudio-GUI, dann werden Annahmen
gegen den echten Output validiert (siehe Validations-Checkliste unten).

Das heisst:
- Tests sind **gruen** — aber gruen gegen synthetisches Material.
- HTTP-Endpoint, ZIP-Validation, Tool-Stack-Aufrufe sind **verifiziert**.
- ssg-Output-Format-Annahmen sind **nicht verifiziert** — koennen alle stimmen,
  alle falsch sein, oder irgendwas dazwischen.

---

## Annahmen (NICHT verifiziert) — was kann brechen sobald echtes Sample reinkommt

| Annahme | Im Code | Quelle der Annahme | Risiko |
|---|---|---|---|
| ssg-Output legt `index.html` am Top-Level ab | `core/pipeline._find_index_html` | `docs/spec.md` Z. 11-19 (existierte vor diesem Code, nicht selbst verifiziert) | Pfad kann tiefer sein, mehrseitige Exports anders organisiert |
| CSS liegt unter `styles/*.css` als externes File | `core/pipeline._read_main_css` | gleiche Quelle | CSS koennte inline im HTML stehen, oder unter anderem Pfad, oder atomic-Bundle mit Hash-Suffix |
| Sections sind durch `data-ws-section`-Attribute markiert | `core/sections._classify_element` | `docs/spec.md` Z. 26-37 (Heuristik-Tabelle) | Webstudio markiert intern eher mit `data-ws-id` o. ae. — Designer muesste `data-ws-section` manuell setzen, das ist im Master-Template-Workflow zu pruefen |
| Tailwind-Klassen ueberleben den Export als Klassen-Attribute | `core/sections` Klassennamen-Heuristik | Annahme aus `TECH-STACK.md` Z. 172 „Tailwind-HTML-Import" | **Wahrscheinlich falsch** — Webstudio's `pasteTailwind` konvertiert Tailwind-Utilities zu CSS-Properties beim Paste. Das finale ssg-Output hat dann vermutlich Custom-Klassen + entsprechende CSS-Rules, **keine** Utility-Klassen mehr. |
| ssg-Output-Templates liegen unter `webstudio-builder/packages/cli/templates/ssg/` | `docs/spec.md` Z. 11 | nicht gepruefte Annahme aus alter Quelle | **Falsch** — Pfad existiert nicht im aktuellen webstudio-builder-Klon. CLI-Template-Pfad muss neu lokalisiert werden. |

---

## Was VERIFIZIERT ist (auch nach Sample-Reality-Check valide)

| Bestand | Begruendung |
|---|---|
| ZIP-Path-Traversal-Schutz (`..`, absolute Pfade, Windows-Drives, Symlinks via `external_attr`) in `core/pipeline._extract_safe` + `_is_unsafe_path` + `_is_symlink` | Generische ZIP-Sicherheit, nicht Webstudio-spezifisch |
| Tool-Stack-Aufrufe: `BeautifulSoup(html, "lxml")`, `tinycss2.parse_stylesheet`, `Jinja2.Environment` | Standard-Bibliotheks-API, dokumentiert |
| HTTP-Endpoint-Vertrag: `POST /convert?project=<slug>`, `multipart/form-data`, `StreamingResponse(media_type="application/zip")`, Content-Disposition-Header | FastAPI-Standard, Spec-konform mit `docs/spec.md` Z. 99-113 |
| Pydantic-Slug-Validierung `^[a-z][a-z0-9-]{1,30}$` | Vorgegeben in `config.ProjectConfig`, generisch |
| Size-Limit-Pflicht via Settings (`WS_BRIDGE_MAX_UPLOAD_MB`) | Standard-DoS-Schutz |
| Pipeline-Library-First-Trennung (core ohne FastAPI-Imports) | Architektur-Vorgabe `CLAUDE.md` |

---

## Validations-Checkliste fuer ersten echten ssg-Sample

Sobald `samples/2026-05-02-irtours-test1/` existiert (oder anderes echtes Sample):

### Schritt 1 — Datei-Inventar

```bash
unzip -l samples/<date>-<slug>/<export>.zip | head -50
```

- [ ] Welche Dateien sind drin? (Liste hier eintragen)
- [ ] Liegt `index.html` am Top-Level? Oder tiefer?
- [ ] Wie viele Seiten? (Multi-Page = `pages/<slug>/index.html`?)
- [ ] Wo liegen Assets? (Bilder, Fonts, Icons)
- [ ] Wie viele CSS-Files? Mit welchen Namen (Hash? `index.css`? Atomic-Bundle?)

### Schritt 2 — HTML-Markup pruefen

```bash
unzip -p samples/<date>-<slug>/<export>.zip index.html | head -80
```

- [ ] `<head>` Inhalt: welche `<link rel="stylesheet">` referenzen? Absolute oder relative URLs?
- [ ] `<body>`-Top-Level-Struktur: gibt es `<section>`, `<header>`, `<footer>`, `<main>`?
- [ ] Welche Attribute haben Top-Level-Elemente? `data-ws-id`? `data-ws-section`? `data-component-id`? Etwas anderes?
- [ ] Klassen-Form: Tailwind-Utility-Klassen (`flex`, `gap-4`, `lg:block`) ODER eigene Klassen (`hero-banner`, `cta-block`)?
- [ ] Sind Bilder-`<img>`-`src`-Attribute relativ oder absolut?

### Schritt 3 — CSS-Output-Form

```bash
unzip -p samples/<date>-<slug>/<export>.zip styles/<file>.css | head -80
```

- [ ] Wie sehen Selektoren aus: Klassen-Namen, IDs, Attribut-Selektoren?
- [ ] Wie viele Rules pro File? Atomic-Bundle (eine Property pro Klasse) oder readable (zusammengesetzte Klassen)?
- [ ] Media-Queries: welche Breakpoints? Mobile-first (`min-width`) oder Desktop-first (`max-width`)?
- [ ] Custom-Properties (`var(--xxx)`)? Tailwind-CSS-Variablen?

### Schritt 4 — PRO Diff-Punkt

Fuer jeden Befund, der von der Annahme abweicht:

1. `docs/spec.md` aktualisieren (echte Pfade, echtes Markup-Pattern)
2. Code anpassen (mit Test gegen das echte Sample-Fixture)
3. Diese Datei aktualisieren — Annahme-Eintrag in „Nicht verifiziert" verschieben in „Verifiziert" oder „Korrigiert/Entfernt"

---

## Glossar

- **synthetic-stub** (Fixture in `tests/fixtures/synthetic-stub/`) — Hand-konstruiertes HTML+CSS-Paar, das den **vermuteten** Webstudio-Output simuliert. Per Definition Annahme-konform, deshalb der Name umbenannt von „minimal-ssg" um Verwechslung mit echtem Sample zu vermeiden.
- **echtes Sample** (in `samples/<datum>-<slug>/`) — gitignored, kommt aus echtem Webstudio-CLI-Export. Existiert beim Stand dieser Datei nicht.
- **pasteTailwind** — Webstudio-Builder-Command (`apps/builder/app/builder/shared/commands.ts:471-489`), der HTML aus Clipboard parst, Tailwind-Utility-Klassen ueber UnoCSS-Wind4 zu CSS-Properties konvertiert, als Fragment einfuegt. Das ist **Builder-Side**, nicht **ssg-Output-Side** — die Frage was ssg dann am Ende rauswirft, ist davon getrennt.
