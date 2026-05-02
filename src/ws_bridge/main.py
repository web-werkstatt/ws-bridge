"""ws-bridge — FastAPI-Multi-Projekt-Konverter Webstudio-ssg → Astro-Komponenten.

Library-First-Trennung:
- core/   = pure Konversions-Logik (testbar ohne HTTP)
- api/    = FastAPI-Schale obendrauf
- main.py = uvicorn-Entry + App-Komposition
"""

from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from ws_bridge.api import convert, health, projects
from ws_bridge.config import load_settings


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = load_settings()
    app.state.settings = settings
    yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="ws-bridge",
        version="0.1.0",
        description="Webstudio-ssg → Astro-Komponenten (Multi-Projekt)",
        lifespan=lifespan,
    )
    app.include_router(health.router)
    app.include_router(projects.router)
    app.include_router(convert.router)
    return app


app = create_app()


def run() -> None:
    """uvicorn-Entry — wird von `ws-bridge` Console-Script aufgerufen."""
    import uvicorn

    uvicorn.run(
        "ws_bridge.main:app",
        host="0.0.0.0",
        port=8000,
        reload=False,
    )


if __name__ == "__main__":
    run()
