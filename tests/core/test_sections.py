"""Tests fuer core.sections."""

from pathlib import Path

from ws_bridge.core.parser import parse_html
from ws_bridge.core.sections import detect_sections

DEFAULT_HEURISTICS = ["hero", "cta", "footer", "header", "navigation", "content"]


def test_detect_sections_via_data_ws_section_attr(project_root: Path) -> None:
    html = (project_root / "tests/fixtures/synthetic-stub/index.html").read_text()
    soup = parse_html(html)
    sections = detect_sections(soup, DEFAULT_HEURISTICS)

    types = [s["type"] for s in sections]
    assert types == ["navigation", "hero", "content", "footer"]

    names = [s["name"] for s in sections]
    assert names == ["Navigation", "Hero", "Content", "Footer"]


def test_detect_sections_classifies_via_class_when_no_attr() -> None:
    html = """
    <html><body>
      <section class="hero-banner big">...</section>
      <div class="cta-block">...</div>
    </body></html>
    """
    soup = parse_html(html)
    sections = detect_sections(soup, DEFAULT_HEURISTICS)
    types = [s["type"] for s in sections]
    assert "hero" in types
    assert "cta" in types


def test_detect_sections_falls_back_to_semantic_tag() -> None:
    html = """
    <html><body>
      <header>Top</header>
      <main>Body</main>
      <footer>Bottom</footer>
    </body></html>
    """
    soup = parse_html(html)
    sections = detect_sections(soup, DEFAULT_HEURISTICS)
    types = [s["type"] for s in sections]
    # main hat keine Heuristik-Zuordnung in V1, wird verworfen
    assert types == ["header", "footer"]


def test_detect_sections_skips_unknown() -> None:
    html = """
    <html><body>
      <div class="random-block">irrelevant</div>
      <section data-ws-section="hero">a</section>
    </body></html>
    """
    soup = parse_html(html)
    sections = detect_sections(soup, DEFAULT_HEURISTICS)
    assert len(sections) == 1
    assert sections[0]["type"] == "hero"


def test_detect_sections_empty_when_no_body() -> None:
    soup = parse_html("<html></html>")
    assert detect_sections(soup, DEFAULT_HEURISTICS) == []


def test_detect_sections_preserves_inner_html(project_root: Path) -> None:
    html = (project_root / "tests/fixtures/synthetic-stub/index.html").read_text()
    soup = parse_html(html)
    sections = detect_sections(soup, DEFAULT_HEURISTICS)
    hero = next(s for s in sections if s["type"] == "hero")
    assert "Willkommen" in hero["inner_html"]
    assert "btn-cta" in hero["inner_html"]
    assert "Reisen entdecken" in hero["inner_html"]
