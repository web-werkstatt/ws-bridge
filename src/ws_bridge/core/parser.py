"""HTML-Parser: Webstudio-ssg-Output (BeautifulSoup4) -> strukturiertes IR.

V1: BS4-Wrapper + Stylesheet-Link-Extraktion.
"""

from bs4 import BeautifulSoup


def parse_html(html: str) -> BeautifulSoup:
    """HTML-String -> BS4-Tree (lxml-Backend wenn verfuegbar, sonst html.parser)."""
    try:
        return BeautifulSoup(html, "lxml")
    except Exception:
        return BeautifulSoup(html, "html.parser")


def extract_stylesheet_links(soup: BeautifulSoup) -> list[str]:
    """Findet alle <link rel="stylesheet" href="..."> und gibt die hrefs zurueck.

    Reihenfolge entspricht Dokumentenreihenfolge (wichtig fuer Cascade).
    """
    links: list[str] = []
    for link in soup.find_all("link", rel=True, href=True):
        rel = link.get("rel")
        if isinstance(rel, list):
            rel_values = [str(r).lower() for r in rel]
        else:
            rel_values = [str(rel).lower()]
        if "stylesheet" in rel_values:
            links.append(str(link["href"]))
    return links
