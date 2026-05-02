"""Tests fuer core.pipeline (ZIP -> Konversion -> ZIP)."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pytest

from ws_bridge.config import load_project_config
from ws_bridge.core.pipeline import (
    ConversionError,
    ZipValidationError,
    convert_zip,
)


def _build_zip(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path, data in files.items():
            zf.writestr(path, data)
    return buffer.getvalue()


def _read_zip(zip_bytes: bytes) -> dict[str, bytes]:
    out: dict[str, bytes] = {}
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            out[info.filename] = zf.read(info)
    return out


@pytest.fixture
def irtours_config(monkeypatch: pytest.MonkeyPatch, project_root: Path):
    monkeypatch.chdir(project_root)
    return load_project_config("irtours")


@pytest.fixture
def fixture_zip(project_root: Path) -> bytes:
    fixture_dir = project_root / "tests/fixtures/synthetic-stub"
    files = {
        "index.html": (fixture_dir / "index.html").read_bytes(),
        "styles/index.css": (fixture_dir / "styles/index.css").read_bytes(),
    }
    return _build_zip(files)


def test_convert_zip_produces_astro_files(irtours_config, fixture_zip: bytes) -> None:
    out_zip = convert_zip(fixture_zip, irtours_config)
    out = _read_zip(out_zip)

    expected_dir = irtours_config.output.components_dir.strip("/")
    expected_files = {
        f"{expected_dir}/Navigation.astro",
        f"{expected_dir}/Hero.astro",
        f"{expected_dir}/Content.astro",
        f"{expected_dir}/Footer.astro",
    }
    assert set(out) == expected_files


def test_convert_zip_preserves_layout_drift(irtours_config, fixture_zip: bytes) -> None:
    out_zip = convert_zip(fixture_zip, irtours_config)
    out = _read_zip(out_zip)
    expected_dir = irtours_config.output.components_dir.strip("/")
    hero_astro = out[f"{expected_dir}/Hero.astro"].decode()
    assert "@media (min-width: 768px)" in hero_astro
    content_astro = out[f"{expected_dir}/Content.astro"].decode()
    assert "grid-template-columns" in content_astro


def test_convert_zip_rejects_invalid_zip(irtours_config) -> None:
    with pytest.raises(ZipValidationError):
        convert_zip(b"not a zip at all", irtours_config)


def test_convert_zip_rejects_path_traversal(irtours_config) -> None:
    bad_zip = _build_zip(
        {
            "../etc/passwd": b"root:x:0:0",
            "index.html": b"<html><body></body></html>",
        }
    )
    with pytest.raises(ZipValidationError, match="Unsicher"):
        convert_zip(bad_zip, irtours_config)


def test_convert_zip_rejects_absolute_path(irtours_config) -> None:
    bad_zip = _build_zip({"/etc/shadow": b"x", "index.html": b"<html><body></body></html>"})
    with pytest.raises(ZipValidationError, match="Unsicher"):
        convert_zip(bad_zip, irtours_config)


def test_convert_zip_raises_when_no_index_html(irtours_config) -> None:
    bad_zip = _build_zip({"styles/index.css": b"body { color: red; }"})
    with pytest.raises(ConversionError, match="index.html"):
        convert_zip(bad_zip, irtours_config)


def test_convert_zip_works_without_css(irtours_config) -> None:
    """ssg-Bundles ohne styles/-Ordner sollen nicht crashen, nur leere CSS-Bloecke liefern."""
    minimal = _build_zip(
        {
            "index.html": (
                b"<html><body>"
                b'<section data-ws-section="hero"><h1>Hi</h1></section>'
                b"</body></html>"
            ),
        }
    )
    out_zip = convert_zip(minimal, irtours_config)
    out = _read_zip(out_zip)
    expected_dir = irtours_config.output.components_dir.strip("/")
    assert f"{expected_dir}/Hero.astro" in out
    hero = out[f"{expected_dir}/Hero.astro"].decode()
    # Kein CSS -> kein <style>-Block
    assert "<style" not in hero


def test_convert_zip_empty_when_no_recognized_sections(irtours_config) -> None:
    """Wenn keine Heuristik greift, kommt ein leeres ZIP raus (keine Sections, kein Crash)."""
    no_sections = _build_zip(
        {
            "index.html": b"<html><body><div>random content</div></body></html>",
        }
    )
    out_zip = convert_zip(no_sections, irtours_config)
    assert _read_zip(out_zip) == {}
