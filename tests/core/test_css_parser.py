"""Tests fuer core.css_parser."""

from pathlib import Path

from ws_bridge.core.css_parser import group_by_media, parse_css, serialize_rule


def test_parse_css_returns_rules() -> None:
    rules = parse_css(".a { color: red; } .b { color: blue; }")
    qualified = [r for r in rules if r.type == "qualified-rule"]
    assert len(qualified) == 2


def test_group_by_media_separates_base_and_media() -> None:
    css = """
    .hero { padding: 4rem 2rem; }
    .footer { padding: 2rem; }
    @media (min-width: 768px) {
      .hero { padding: 6rem 4rem; }
      .grid { grid-template-columns: 1fr 1fr; }
    }
    """
    rules = parse_css(css)
    grouped = group_by_media(rules)

    assert len(grouped[None]) == 2
    assert "(min-width: 768px)" in grouped
    assert len(grouped["(min-width: 768px)"]) == 2


def test_group_by_media_handles_no_media() -> None:
    rules = parse_css(".a { color: red; }")
    grouped = group_by_media(rules)
    assert len(grouped[None]) == 1
    assert list(grouped.keys()) == [None]


def test_serialize_rule_roundtrip() -> None:
    rules = parse_css(".hero { padding: 4rem; color: red; }")
    qualified = [r for r in rules if r.type == "qualified-rule"]
    serialized = serialize_rule(qualified[0])
    # Reihenfolge der Properties erhalten, Selektor erhalten
    assert ".hero" in serialized
    assert "padding" in serialized
    assert "4rem" in serialized
    assert "color" in serialized


def test_group_by_media_against_fixture(project_root: Path) -> None:
    css = (project_root / "tests/fixtures/synthetic-stub/styles/index.css").read_text()
    grouped = group_by_media(parse_css(css))
    # Base-Rules: .site-nav, .site-nav a, .hero, .hero h1, .hero p, .btn-cta,
    #            .content-grid, .content-grid article, .site-footer
    assert len(grouped[None]) >= 8
    # Eine Media-Query mit mind. 2 Rules (.hero h1, .content-grid)
    media_queries = [k for k in grouped if k is not None]
    assert len(media_queries) == 1
    assert "min-width" in media_queries[0]
    assert "768px" in media_queries[0]
    assert len(grouped[media_queries[0]]) >= 2
