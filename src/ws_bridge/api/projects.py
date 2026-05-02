"""GET /projects — Liste konfigurierter Kunden-Projekte aus configs/."""

from fastapi import APIRouter, HTTPException

from ws_bridge.config import list_project_slugs, load_project_config

router = APIRouter(tags=["projects"])


@router.get("/projects")
def list_projects() -> list[dict[str, str]]:
    out = []
    for slug in list_project_slugs():
        try:
            cfg = load_project_config(slug)
            out.append({"slug": cfg.slug, "display_name": cfg.display_name})
        except Exception as exc:
            out.append({"slug": slug, "display_name": f"<invalid: {exc}>"})
    return out


@router.get("/projects/{slug}")
def get_project(slug: str) -> dict:
    try:
        cfg = load_project_config(slug)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    return cfg.model_dump()
