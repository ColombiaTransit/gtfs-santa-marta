#!/usr/bin/env python3
"""
Download the route list of the SETP Santa Marta from
https://setpsantamarta.gov.co/infraestructura-y-operaciones/operaciones/
into raw/web/:

- operaciones.html      the page itself (so the parser can be fixed offline)
- Ruta-1xx*.jpg         one route map image per route
- itinerarios.json      per route code (SM101 ...): name, itinerary text, image file
- index.json            all downloaded files

The page has, per route, a heading with the code (SM101), a heading with the
name and paragraphs with the itinerary, street by street. The parser walks the
page in document order and does not depend on exact tags or classes.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin

import requests
from bs4 import BeautifulSoup

PAGE = "https://setpsantamarta.gov.co/infraestructura-y-operaciones/operaciones/"
OUT = Path(__file__).resolve().parent.parent / "raw" / "web"

SESSION = requests.Session()
SESSION.headers["User-Agent"] = "ColombiaTransit-gtfs-santa-marta/1.0 (+https://github.com/ColombiaTransit/gtfs-santa-marta)"

CODE = re.compile(r"\bSM\s*-?\s*(1\d\d)\b", re.I)
IMG = re.compile(r"(?:https?:)?//[^\s\"',)]+?/wp-content/uploads/[^\s\"',)]+?\.(?:jpe?g|png|webp)", re.I)
ROUTE_IMG = re.compile(r"Ruta[-_ ]?(1\d\d)", re.I)
SIZE = re.compile(r"-\d+x\d+(?=\.\w+$)")              # WordPress thumbnails: -300x200.jpg
BLOCKS = ("h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "td", "div")


def download(url: str) -> str:
    name = unquote(url.rsplit("/", 1)[-1])
    r = SESSION.get(url, timeout=120)
    r.raise_for_status()
    (OUT / name).write_bytes(r.content)
    print(f"{len(r.content):>9} {name}")
    return name


def clean(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def parse(html: str) -> dict[str, dict]:
    soup = BeautifulSoup(html, "html.parser")
    for tag in soup(["script", "style", "noscript", "header", "footer", "nav"]):
        tag.decompose()
    routes: dict[str, dict] = {}
    current = None
    seen = set()
    for el in soup.find_all(BLOCKS):
        # only leaf-ish blocks: skip a div that contains other blocks
        if el.name == "div" and el.find(BLOCKS):
            continue
        if id(el) in seen:
            continue
        seen.add(id(el))
        text = clean(el.get_text(" "))
        if not text:
            continue
        m = CODE.fullmatch(text) or (CODE.match(text) if len(text) < 80 else None)
        if m:
            code = f"SM{m.group(1)}"
            current = routes.setdefault(code, {"name": "", "itinerary": [], "heading_tag": el.name})
            rest = clean(CODE.sub("", text, count=1)).strip(" -–:")
            if rest:
                current["name"] = rest
            continue
        if current is None:
            continue
        if el.name.startswith("h") and not current["name"]:
            current["name"] = text.rstrip(":")
        elif el.name.startswith("h") and current["itinerary"]:
            current = None                          # next section of the page
        else:
            current["itinerary"].append(text)
    for code, r in routes.items():
        r["itinerary"] = " ".join(r["itinerary"])
        # "RUTA SM106 – RUTA DEL FERROCARRIL (...)" -> "RUTA DEL FERROCARRIL (...)"
        r["name"] = re.sub(rf"^(RUTA\s+)?{code}\s*[-–:]\s*", "", r["name"], flags=re.I)
    return routes


def reparse() -> int:
    """--offline: parse raw/web/operaciones.html again, keep the image list."""
    routes = parse((OUT / "operaciones.html").read_text(encoding="utf-8"))
    files = json.loads((OUT / "index.json").read_text(encoding="utf-8"))
    for code, r in routes.items():
        r["image"] = (files.get(code) or [None])[0]
    (OUT / "itinerarios.json").write_text(
        json.dumps(dict(sorted(routes.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(routes)} routes parsed")
    return 0


def main() -> int:
    if "--offline" in sys.argv:
        return reparse()
    OUT.mkdir(parents=True, exist_ok=True)
    r = SESSION.get(PAGE, timeout=60)
    r.raise_for_status()
    html = r.text
    (OUT / "operaciones.html").write_text(html, encoding="utf-8")

    routes = parse(html)

    urls = {}
    for u in IMG.findall(html):
        u = urljoin(PAGE, u)
        m = ROUTE_IMG.search(u.rsplit("/", 1)[-1])
        if m:
            full = SIZE.sub("", u)
            urls.setdefault(m.group(1), set()).add(full)
    files: dict[str, list[str]] = {}
    for num, us in sorted(urls.items()):
        # prefer the -scaled version (largest WordPress keeps), else any
        best = sorted(us, key=lambda x: ("-scaled" not in x, len(x)))[0]
        try:
            files[f"SM{num}"] = [download(best)]
        except requests.HTTPError as e:
            print(f"SM{num}: {e}", file=sys.stderr)

    for code, r in routes.items():
        r["image"] = (files.get(code) or [None])[0]
    (OUT / "itinerarios.json").write_text(
        json.dumps(dict(sorted(routes.items())), indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (OUT / "index.json").write_text(json.dumps(files, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")

    print(f"{len(routes)} routes parsed, {sum(1 for r in routes.values() if r['itinerary'])} with itinerary, "
          f"{len(files)} images")
    for code, r in sorted(routes.items()):
        print(f"  {code} {r['name'][:50]!r} {len(r['itinerary'])} chars, image={r['image']}")
    # the HTML is always kept; fail only if nothing at all was found
    return 0 if routes or files else 1


if __name__ == "__main__":
    sys.exit(main())
