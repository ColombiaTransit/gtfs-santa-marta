#!/usr/bin/env python3
"""
Build one shape per SETP route from data/vias/<route>.txt: an ordered list of
via points taken from the official itinerary text (raw/web/itinerarios.json),
routed on the OSM road network (raw/osm/roads.geojson.gz, ODbL) with oneway
streets respected. No external router needed.

Via file syntax, one point per line (# starts a comment):

    lm <key>                       landmark from data/landmarks.csv (snapped to its
                                   street; street "@roundabout" = on the roundabout)
    x <street A> | <street B> @<z>  intersection; @<z> = zone or landmark near which
                                    to look (needed: Rodadero/Gaira repeat the numbering)
    on <street> @<z>               point on a street nearest to zone/landmark z
    pt <lat>,<lon>                 fixed coordinate
    todo <text>                    not resolved yet (e.g. internal loop in a barrio
                                   with no point in OSM): reported, not routed

Writes data/shapes.geojson (one closed LineString per route),
data/shape_nodes.json (the OSM node ids along each shape) and
data/shapes_report.csv (length, points, todo's, unresolved points).

Usage: python scripts/build_shapes.py [SM101 ...]
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roadnet import RoadNet, haversine  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
VIAS = ROOT / "data" / "vias"


def load_points() -> dict[str, dict]:
    pts = {}
    for row in csv.DictReader(open(ROOT / "data" / "landmarks.csv", encoding="utf-8")):
        pts[row["key"]] = {"lonlat": (float(row["lon"]), float(row["lat"])), "street": row["street"] or None}
    for row in csv.DictReader(open(ROOT / "data" / "zones.csv", encoding="utf-8")):
        pts.setdefault(row["zone"], {"lonlat": (float(row["lon"]), float(row["lat"])), "street": None})
    return pts


def resolve(R: RoadNet, pts: dict, line: str):
    """-> (node or None, label, problem or None)"""
    kind, _, rest = line.partition(" ")
    rest = rest.strip()
    near = None
    m = re.search(r"@(\S+)\s*$", rest)
    if m:
        key = m.group(1)
        if key not in pts:
            return None, line, f"unknown zone/landmark {key}"
        near = pts[key]["lonlat"]
        rest = rest[:m.start()].strip()
    if kind == "lm":
        if rest not in pts:
            return None, line, f"unknown landmark {rest}"
        p = pts[rest]
        n = R.nearest(p["lonlat"], name=p["street"]) if p["street"] else R.nearest(p["lonlat"])
        return n, rest, None
    if kind == "x":
        a, b = (s.strip() for s in rest.split("|"))
        n = R.intersection(a, b, near)
        if n is None:
            n = near_crossing(R, a, b, near)
        if n is None:
            return None, line, "no intersection"
        if near and haversine(R.coord[n], near) > 2500:
            return None, line, f"intersection {int(haversine(R.coord[n], near))} m from @zone"
        return n, f"{a} x {b}", None
    if kind == "on":
        if not R.street_nodes(rest):
            return None, line, f"unknown street {rest}"
        return R.nearest(near or (-74.2, 11.23), name=rest), rest, None
    if kind == "pt":
        lat, lon = (float(v) for v in rest.split(","))
        return R.nearest((lon, lat)), rest, None
    return None, line, f"unknown kind {kind}"


def near_crossing(R: RoadNet, a: str, b: str, near, maxd: float = 80.0):
    """Streets that meet at a roundabout share no node: closest pair within maxd metres."""
    na = [n for n in R.street_nodes(a) if n in R.adj]
    nb = [n for n in R.street_nodes(b) if n in R.adj]
    if near:
        na = [n for n in na if haversine(R.coord[n], near) < 3000]
        nb = [n for n in nb if haversine(R.coord[n], near) < 3000]
    best, bd = None, maxd
    for x in na:
        cx = R.coord[x]
        for y in nb:
            cy = R.coord[y]
            if abs(cx[0] - cy[0]) > 0.001 or abs(cx[1] - cy[1]) > 0.001:
                continue
            d = haversine(cx, cy)
            if d < bd:
                best, bd = x, d
    return best


def build(R: RoadNet, pts: dict, route: str):
    lines = [l.split("#", 1)[0].strip() for l in (VIAS / f"{route}.txt").read_text(encoding="utf-8").splitlines()]
    lines = [l for l in lines if l]
    nodes, labels, todos, problems = [], [], [], []
    for l in lines:
        if l.startswith("todo"):
            todos.append(l[4:].strip())
            continue
        n, label, prob = resolve(R, pts, l)
        if prob:
            problems.append(f"{label}: {prob}")
            continue
        if nodes and nodes[-1] == n:
            continue
        nodes.append(n)
        labels.append(label)
    path, legs = [], []
    for i, (a, b) in enumerate(zip(nodes, nodes[1:])):
        try:
            seg, length = R.route(a, b)
        except ValueError:
            problems.append(f"no route {labels[i]} -> {labels[i + 1]}")
            continue
        straight = haversine(R.coord[a], R.coord[b])
        legs.append((labels[i], labels[i + 1], length, straight))
        path.extend(seg if not path else seg[1:])
    return path, legs, todos, problems


def main() -> int:
    R = RoadNet()
    pts = load_points()
    names = json.load(open(ROOT / "raw" / "web" / "itinerarios.json", encoding="utf-8"))
    routes = sys.argv[1:] or sorted(p.stem for p in VIAS.glob("SM*.txt"))
    feats, report, node_paths = [], [], {}
    for r in routes:
        path, legs, todos, problems = build(R, pts, r)
        length = sum(l[2] for l in legs)
        node_paths[r] = path
        # a leg much longer than the straight line usually means a wrong via point
        detours = [f"{a} -> {b}: {l / 1000:.1f} km for {s / 1000:.1f} km"
                   for a, b, l, s in legs if s > 300 and l > 2.5 * s]
        feats.append({"type": "Feature",
                      "properties": {"route": r, "name": names.get(r, {}).get("name", ""),
                                     "length_km": round(length / 1000, 2), "todo": len(todos)},
                      "geometry": {"type": "LineString",
                                   "coordinates": [[round(c, 6) for c in R.coord[n]] for n in path]}})
        report.append({"route": r, "length_km": round(length / 1000, 2), "vias": len(legs) + 1,
                       "todo": "; ".join(todos), "problems": "; ".join(problems), "detours": "; ".join(detours)})
        flag = "" if not problems else f"  PROBLEMS: {'; '.join(problems)}"
        print(f"{r} {length / 1000:6.1f} km  {len(legs) + 1:2} vias  {len(todos)} todo{flag}")
        for d in detours:
            print(f"      detour {d}")
    out = ROOT / "data"
    if len(sys.argv) == 1:
        (out / "shapes.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats},
                                                       ensure_ascii=False) + "\n", encoding="utf-8")
        # OSM node ids along each shape, for scripts/build_stops.py
        (out / "shape_nodes.json").write_text(json.dumps(node_paths) + "\n", encoding="utf-8")
        with open(out / "shapes_report.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=list(report[0]))
            w.writeheader()
            w.writerows(report)
    return 0


if __name__ == "__main__":
    sys.exit(main())
