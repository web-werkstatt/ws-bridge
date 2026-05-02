"""Tests fuer core.parser."""

from pathlib import Path

from ws_bridge.core.parser import extract_stylesheet_links, parse_html


def test_parse_minimal_html() -> None:
    soup = parse_html("<html><body><h1>Hello</h1></body></html>")
    assert soup.find("h1") is not None
    assert soup.find("h1").get_text() == "Hello"


def test_parse_fixture_index_html(project_root: Path) -> None:
    html = (project_root / "tests/fixtures/synthetic-stub/index.html").read_text()
    soup = parse_html(html)
    assert soup.title is not None
    assert "minimal fixture" in soup.title.get_text()
    assert soup.body is not None
    # 4 erwartete Sections im body (header, hero, content, footer)
    children = [c for c in soup.body.find_all(recursive=False)]
    assert len(children) == 4


def test_extract_stylesheet_links_finds_local_and_skips_others() -> None:
    html = """
    <html><head>
      <link rel="stylesheet" href="styles/index.css">
      <link rel="icon" href="/favicon.ico">
      <link rel="stylesheet" href="https://cdn.example.com/lib.css">
      <link rel="preload" as="style" href="/_astro/page.css">
    </head><body></body></html>
    """
    soup = parse_html(html)
    links = extract_stylesheet_links(soup)
    assert links == ["styles/index.css", "https://cdn.example.com/lib.css"]


def test_extract_stylesheet_links_empty_when_no_stylesheets() -> None:
    soup = parse_html("<html><head></head><body></body></html>")
    assert extract_stylesheet_links(soup) == []
