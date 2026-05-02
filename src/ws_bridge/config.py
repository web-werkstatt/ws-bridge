"""Konfiguration: Pydantic-validierte Settings + Per-Projekt-YAML-Configs.

Settings stammen aus ENV-Variablen (PREFIX `WS_BRIDGE_`).
Project-Configs liegen unter `configs/<slug>.yaml` und werden bei jedem
Konversions-Request frisch eingelesen (kein Restart noetig).
"""

from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Globale Service-Settings (aus ENV mit Prefix `WS_BRIDGE_`)."""

    model_config = SettingsConfigDict(env_prefix="WS_BRIDGE_", env_file=".env", extra="ignore")

    configs_dir: Path = Path("configs")
    samples_dir: Path = Path("samples")
    output_tmp_dir: Path = Path("/tmp/ws-bridge")
    max_upload_mb: int = 50


class OutputPaths(BaseModel):
    components_dir: str
    styles_dir: str
    assets_dir: str


class TailwindOptions(BaseModel):
    version: int = 3
    preserve_responsive: bool = True


class SectionsOptions(BaseModel):
    heuristics: list[str] = Field(default_factory=lambda: ["hero", "cta", "footer", "header"])
    naming: str = "PascalCase"


class PostProcessOptions(BaseModel):
    prettier: bool = True
    astro_check: bool = False


class ProjectConfig(BaseModel):
    """Konfiguration pro Kunden-Projekt — eingelesen aus configs/<slug>.yaml."""

    slug: str = Field(..., pattern=r"^[a-z][a-z0-9-]{1,30}$")
    display_name: str
    output: OutputPaths
    tailwind: TailwindOptions = Field(default_factory=TailwindOptions)
    sections: SectionsOptions = Field(default_factory=SectionsOptions)
    post_process: PostProcessOptions = Field(default_factory=PostProcessOptions)


@lru_cache(maxsize=1)
def load_settings() -> Settings:
    return Settings()


def load_project_config(slug: str) -> ProjectConfig:
    """YAML-Config fuer einen Projekt-Slug einlesen + Pydantic-validieren."""
    settings = load_settings()
    path = settings.configs_dir / f"{slug}.yaml"
    if not path.exists():
        raise FileNotFoundError(f"Project config not found: {path}")
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return ProjectConfig(**data)


def list_project_slugs() -> list[str]:
    """Alle .yaml-Files in configs/ (ohne `_example`) als Slugs."""
    settings = load_settings()
    return sorted(
        p.stem for p in settings.configs_dir.glob("*.yaml") if not p.stem.startswith("_")
    )
