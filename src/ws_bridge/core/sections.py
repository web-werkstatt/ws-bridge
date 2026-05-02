"""Section-Heuristiken: HTML-Tree -> benannte Sections (Hero, CTA, Footer, ...).

V1: Markup-Heuristiken (data-ws-section-Attribut, semantic tags, Klassen-Namen).
V2: ML-Klassifikation falls noetig.

Markup-Konvention fuer Designer:
- `<section data-ws-section="hero">` als expliziter Hint (hoechste Prioritaet)
- Sonst: <header>, <footer>, <main>, Klassen mit `hero`/`cta` etc.
"""

from bs4 import BeautifulSoup, Tag

# heuristic-name -> PascalCase component name
_NAMING: dict[str, str] = {
    "hero": "Hero",
    "cta": "CtaSection",
    "footer": "Footer",
    "header": "Header",
    "navigation": "Navigation",
    "gallery": "Gallery",
    "testimonials": "Testimonials",
    "content": "Content",
}

# semantic-tag -> heuristic-name fallback
_TAG_FALLBACK: dict[str, str] = {
    "header": "header",
    "footer": "footer",
    "nav": "navigation",
}


def _classify_by_classname(classes: list[str], heuristics: list[str]) -> str | None:
    """Sucht in den class-Namen nach einer Heuristik (Substring-Match)."""
    joined = " ".join(c.lower() for c in classes)
    for h in heuristics:
        if h in joined:
            return h
    return None


def detect_sections(soup: BeautifulSoup, heuristics: list[str]) -> list[dict]:
    """Findet Sections im body, klassifiziert sie und liefert IR-Liste.

    Return-Schema:
        [
            {
                "type": "hero",                    # heuristic key
                "name": "Hero",                    # PascalCase component name
                "tag": "section",                  # original tag
                "classes": ["hero"],               # original class list
                "html": "<section ...>...</section>", # serialized outer HTML
                "inner_html": "...",               # innen-HTML ohne Outer-Tag
            },
            ...
        ]

    Reihenfolge entspricht Dokumentenreihenfolge.
    """
    body = soup.body
    if body is None:
        return []

    sections: list[dict] = []
    for child in body.find_all(recursive=False):
        if not isinstance(child, Tag):
            continue
        section_type = _classify_element(child, heuristics)
        if section_type is None:
            continue
        sections.append(
            {
                "type": section_type,
                "name": _NAMING.get(section_type, section_type.capitalize()),
                "tag": child.name,
                "classes": child.get("class", []) or [],
                "html": str(child),
                "inner_html": child.decode_contents(),
            }
        )
    return sections


def _classify_element(el: Tag, heuristics: list[str]) -> str | None:
    """Bestimmt Section-Typ nach Prioritaet:
    1. data-ws-section Attribut (expliziter Hint)
    2. Klassen-Substring-Match
    3. Semantic-Tag-Fallback (header/footer/nav)
    """
    explicit = el.get("data-ws-section")
    if isinstance(explicit, str) and explicit.lower() in heuristics:
        return explicit.lower()

    classes = el.get("class", []) or []
    by_class = _classify_by_classname(list(classes), heuristics)
    if by_class is not None:
        return by_class

    tag_fallback = _TAG_FALLBACK.get(el.name)
    if tag_fallback is not None and tag_fallback in heuristics:
        return tag_fallback

    return None
