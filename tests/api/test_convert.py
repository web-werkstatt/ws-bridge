"""HTTP-Tests fuer POST /convert."""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from ws_bridge.main import app


def _build_zip(files: dict[str, bytes]) -> bytes:
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, mode="w", compression=zipfile.ZIP_DEFLATED) as zf:
        for path, data in files.items():
            zf.writestr(path, data)
    return buffer.getvalue()


@pytest.fixture
def client(monkeypatch: pytest.MonkeyPatch, project_root: Path) -> TestClient:
    """TestClient mit Working-Directory am Repo-Root, damit configs/ gefunden wird."""
    monkeypatch.chdir(project_root)
    # cache fuer load_settings() leeren — Settings sind Singleton via lru_cache
    from ws_bridge.config import load_settings

    load_settings.cache_clear()
    return TestClient(app)


@pytest.fixture
def fixture_zip(project_root: Path) -> bytes:
    fixture_dir = project_root / "tests/fixtures/synthetic-stub"
    return _build_zip(
        {
            "index.html": (fixture_dir / "index.html").read_bytes(),
            "styles/index.css": (fixture_dir / "styles/index.css").read_bytes(),
        }
    )


def test_convert_returns_zip_for_valid_request(client: TestClient, fixture_zip: bytes) -> None:
    response = client.post(
        "/convert?project=irtours",
        files={"file": ("sample.zip", fixture_zip, "application/zip")},
    )
    assert response.status_code == 200
    assert response.headers["content-type"] == "application/zip"
    assert "irtours-astro.zip" in response.headers.get("content-disposition", "")

    # Output-ZIP entpacken + pruefen
    with zipfile.ZipFile(io.BytesIO(response.content)) as zf:
        names = set(zf.namelist())
    assert any(n.endswith("Hero.astro") for n in names)
    assert any(n.endswith("Footer.astro") for n in names)


def test_convert_rejects_unknown_project(client: TestClient, fixture_zip: bytes) -> None:
    response = client.post(
        "/convert?project=does-not-exist",
        files={"file": ("sample.zip", fixture_zip, "application/zip")},
    )
    assert response.status_code == 404


def test_convert_rejects_non_zip_filename(client: TestClient) -> None:
    response = client.post(
        "/convert?project=irtours",
        files={"file": ("malicious.exe", b"not a zip", "application/octet-stream")},
    )
    assert response.status_code == 400
    assert ".zip" in response.json()["detail"].lower()


def test_convert_rejects_invalid_zip_payload(client: TestClient) -> None:
    response = client.post(
        "/convert?project=irtours",
        files={"file": ("evil.zip", b"PK\x03\x04 garbage", "application/zip")},
    )
    assert response.status_code == 400
    assert "zip" in response.json()["detail"].lower()


def test_convert_rejects_path_traversal_zip(client: TestClient) -> None:
    bad = _build_zip(
        {
            "../etc/passwd": b"root:x:0:0",
            "index.html": b"<html><body></body></html>",
        }
    )
    response = client.post(
        "/convert?project=irtours",
        files={"file": ("evil.zip", bad, "application/zip")},
    )
    assert response.status_code == 400


def test_convert_rejects_too_large_upload(
    client: TestClient,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """Wenn Upload > max_upload_mb, kommt 413."""
    from ws_bridge.config import load_settings

    load_settings.cache_clear()
    monkeypatch.setenv("WS_BRIDGE_MAX_UPLOAD_MB", "1")  # 1 MB Limit
    # ueber 1 MB nur ZIP-Bytes — wir nehmen ein einfaches 1.5 MB Padding-Blob
    big_payload = b"PK\x03\x04" + b"\x00" * (1_500_000)
    response = client.post(
        "/convert?project=irtours",
        files={"file": ("big.zip", big_payload, "application/zip")},
    )
    assert response.status_code == 413
    load_settings.cache_clear()
