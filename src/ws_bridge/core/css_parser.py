"""CSS-Parser: Webstudio-CSS-Output (tinycss2) -> Rules + Media-Query-Gruppen.

Bridge-V1-Prinzip: Responsive-CSS und Media Queries werden 1:1 durchgereicht.
Keine intelligente Breakpoint-Konvertierung in V1 (siehe docs/spec.md).
"""

import tinycss2


def parse_css(css: str) -> list:
    """CSS-String -> Liste von tinycss2-Rules (inkl. @media-Bloecken)."""
    rules = tinycss2.parse_stylesheet(css, skip_comments=True, skip_whitespace=True)
    return list(rules)


def group_by_media(rules: list) -> dict[str | None, list]:
    """Gruppiert Rules in Base (None-Key) und @media-Bloecke (Media-Query-String-Key).

    Beispiel-Return:
        {
            None: [<QualifiedRule .hero>, <QualifiedRule .footer>, ...],
            "(min-width: 768px)": [<QualifiedRule .hero h1>, ...],
        }

    @import, @charset etc. werden ignoriert (V1-Scope).
    """
    grouped: dict[str | None, list] = {None: []}
    for rule in rules:
        if rule.type == "qualified-rule":
            grouped[None].append(rule)
        elif rule.type == "at-rule" and rule.lower_at_keyword == "media":
            media_query = tinycss2.serialize(rule.prelude).strip()
            inner = tinycss2.parse_blocks_contents(
                rule.content, skip_comments=True, skip_whitespace=True
            )
            inner_rules = [r for r in inner if r.type == "qualified-rule"]
            grouped.setdefault(media_query, []).extend(inner_rules)
    return grouped


def serialize_rule(rule) -> str:
    """tinycss2-QualifiedRule -> CSS-String (selektor { properties })."""
    selector = tinycss2.serialize(rule.prelude).strip()
    body = tinycss2.serialize(rule.content).strip()
    return f"{selector} {{ {body} }}"
