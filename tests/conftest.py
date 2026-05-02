"""Pytest-Fixtures fuer ws-bridge."""

from pathlib import Path

import pytest


@pytest.fixture
def project_root() -> Path:
    return Path(__file__).resolve().parent.parent


@pytest.fixture
def samples_dir(project_root: Path) -> Path:
    return project_root / "samples"


@pytest.fixture
def configs_dir(project_root: Path) -> Path:
    return project_root / "configs"
