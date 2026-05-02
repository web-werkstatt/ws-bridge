"""POST /convert?project=<slug> — ZIP rein, ZIP raus mit .astro-Komponenten.

Library-First: alle Konversions-Logik in `core/pipeline.py`. Diese Route ist
duenn — Validierung, Pipeline-Aufruf, Response-Pack.

Security:
- Slug-Validierung via Pydantic-Pattern in load_project_config
- ZIP-Size-Limit aus Settings (max_upload_mb, default 50)
- ZIP-Member-Validierung (Path-Traversal, Symlinks) in core/pipeline._extract_safe
"""

from __future__ import annotations

import io

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import StreamingResponse

from ws_bridge.config import load_project_config, load_settings
from ws_bridge.core.pipeline import (
    ConversionError,
    ZipValidationError,
    convert_zip,
)

router = APIRouter(tags=["convert"])


@router.post("/convert")
async def convert(project: str, file: UploadFile = File(...)) -> StreamingResponse:
    """Webstudio-ssg-ZIP -> Astro-Komponenten-ZIP."""
    settings = load_settings()

    try:
        cfg = load_project_config(project)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    if file.filename is None or not file.filename.lower().endswith(".zip"):
        raise HTTPException(status_code=400, detail="Erwarteter Upload: .zip")

    max_bytes = settings.max_upload_mb * 1024 * 1024
    payload = await file.read()
    if len(payload) > max_bytes:
        raise HTTPException(
            status_code=413,
            detail=f"ZIP zu gross (>{settings.max_upload_mb} MB)",
        )

    try:
        out_zip = convert_zip(payload, cfg)
    except ZipValidationError as exc:
        raise HTTPException(status_code=400, detail=f"ZIP-Validierung: {exc}") from exc
    except ConversionError as exc:
        raise HTTPException(status_code=400, detail=f"Konvertierung: {exc}") from exc

    return StreamingResponse(
        io.BytesIO(out_zip),
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="{cfg.slug}-astro.zip"',
        },
    )
