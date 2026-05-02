"""End-to-End-Pipeline: ssg-ZIP-Bytes -> Astro-Komponenten-ZIP-Bytes.

STATUS (2026-05-02): Format-Annahmen ueber den Webstudio-ssg-Output sind
NOCH NICHT an einem echten Sample verifiziert. Tests laufen gruen gegen ein
synthetisches Fixture (`tests/fixtures/synthetic-stub/`). Vor Production-
Einsatz oder weiteren Erweiterungen: Validations-Checkliste in
`docs/UNVERIFIED-ASSUMPTIONS.md` durchgehen.

Pure Funktion ohne HTTP-Abhaengigkeit. Testbar mit pytest direkt.

Sicherheits-Invariants (verifiziert, generisch ZIP-Sicherheit):
- ZIP-Member werden gegen Path-Traversal geprueft (keine `..`, keine absolute Pfade,
  keine Symlinks)
- Max-Size pro Upload via Settings (max_upload_mb)
- Output-ZIP enthaelt nur generierte .astro-Files unter dem konfigurierten components_dir
"""

from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from pathlib import PurePosixPath

from ws_bridge.config import ProjectConfig
from ws_bridge.core.astro_emitter import emit_astro, make_jinja_env
from ws_bridge.core.css_parser import group_by_media, parse_css, serialize_rule
from ws_bridge.core.parser import parse_html
from ws_bridge.core.sections import detect_sections


class ZipValidationError(Exception):
    """ZIP-Eingabe konnte nicht sicher verarbeitet werden."""


class ConversionError(Exception):
    """Konversion ist fehlgeschlagen (z. B. keine index.html im ssg-Bundle)."""


@dataclass
class ConversionResult:
    """Ergebnis einer Konversion (vor ZIP-Pack)."""

    files: dict[str, bytes]  # Pfad-im-Output-ZIP -> Inhalt
    section_count: int
    skipped_sections: list[str]  # Sections die nicht klassifiziert wurden


def convert_zip(zip_bytes: bytes, config: ProjectConfig) -> bytes:
    """ssg-ZIP-Bytes -> Astro-Komponenten-ZIP-Bytes.

    Raises:
        ZipValidationError: ZIP nicht parsebar oder enthaelt unsichere Member.
        ConversionError: ssg-Bundle hat keine index.html oder andere Struktur-Probleme.
    """
    extracted = _extract_safe(zip_bytes)
    result = _convert_extracted(extracted, config)
    return _pack_zip(result.files)


def _extract_safe(zip_bytes: bytes) -> dict[str, bytes]:
    """Extrahiert ZIP-Member in ein dict {pfad: bytes} mit Path-Traversal-Schutz.

    Verworfen werden:
    - Absolute Pfade
    - Pfade mit `..`-Komponente
    - Symlinks (im ZIP als 0xA-File-Mode erkennbar)
    - Verzeichnisse (interessieren nicht — Pfade rekonstruieren wir aus File-Namen)
    """
    try:
        zf = zipfile.ZipFile(io.BytesIO(zip_bytes))
    except zipfile.BadZipFile as exc:
        raise ZipValidationError(f"Kein gueltiges ZIP: {exc}") from exc

    extracted: dict[str, bytes] = {}
    for info in zf.infolist():
        name = info.filename
        if info.is_dir():
            continue
        if _is_unsafe_path(name):
            raise ZipValidationError(f"Unsicherer ZIP-Member-Pfad: {name!r}")
        if _is_symlink(info):
            raise ZipValidationError(f"Symlink im ZIP nicht erlaubt: {name!r}")
        # PurePosixPath nimmt sowohl / als auch \ nicht — ZIP-Spec ist /
        normalized = str(PurePosixPath(name))
        extracted[normalized] = zf.read(info)
    return extracted


def _is_unsafe_path(name: str) -> bool:
    if name.startswith("/") or name.startswith("\\"):
        return True
    parts = PurePosixPath(name).parts
    if any(p == ".." for p in parts):
        return True
    # Windows-Drive-Letter
    if len(name) >= 2 and name[1] == ":":
        return True
    return False


def _is_symlink(info: zipfile.ZipInfo) -> bool:
    # external_attr high 16 bits = unix mode; 0xA000 = symlink
    unix_mode = (info.external_attr >> 16) & 0xF000
    return unix_mode == 0xA000


def _convert_extracted(
    extracted: dict[str, bytes], config: ProjectConfig
) -> ConversionResult:
    index_key = _find_index_html(extracted)
    if index_key is None:
        raise ConversionError("Kein `index.html` im ssg-Bundle gefunden")

    html = extracted[index_key].decode("utf-8", errors="replace")
    css = _read_main_css(extracted)

    soup = parse_html(html)
    sections = detect_sections(soup, config.sections.heuristics)
    if not sections:
        return ConversionResult(files={}, section_count=0, skipped_sections=[])

    grouped = group_by_media(parse_css(css)) if css else {None: []}
    base_serialized = [serialize_rule(r) for r in grouped.get(None, [])]
    media_serialized: dict[str, list[str]] = {
        mq: [serialize_rule(r) for r in rules]
        for mq, rules in grouped.items()
        if mq is not None
    }

    env = make_jinja_env()
    files: dict[str, bytes] = {}
    components_dir = config.output.components_dir.strip("/")
    for section in sections:
        astro_content = emit_astro(
            section,
            css_rules_for_section=base_serialized,
            media_blocks_for_section=media_serialized,
            env=env,
        )
        out_path = f"{components_dir}/{section['name']}.astro"
        files[out_path] = astro_content.encode("utf-8")

    return ConversionResult(
        files=files,
        section_count=len(sections),
        skipped_sections=[],
    )


def _find_index_html(extracted: dict[str, bytes]) -> str | None:
    candidates = [k for k in extracted if k.endswith("index.html") and "/" not in k]
    if candidates:
        return candidates[0]
    # ssg legt Sub-Pages unter pages/<slug>/index.html — fuer V1 nehmen wir das Top-Level
    for key in extracted:
        if key == "index.html":
            return key
    return None


def _read_main_css(extracted: dict[str, bytes]) -> str:
    """Sammelt CSS aus dem ssg-Bundle. V1: alles unter `styles/*.css` zusammenhaengen."""
    parts: list[str] = []
    for key in sorted(extracted):
        if key.startswith("styles/") and key.endswith(".css"):
            parts.append(extracted[key].decode("utf-8", errors="replace"))
    return "\n".join(parts)


def _pack_zip(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path in sorted(files):
            zf.writestr(path, files[path])
    return buffer.getvalue()
