#!/usr/bin/env python3
"""
Build one line per route and direction from the via files (scripts/nets.py):
ordered points taken from published street lists, routed on the OSM road
network (raw/osm/roads.geojson.gz, ODbL) with oneway streets respected.

Via file syntax, one point per line (# starts a comment):

    lm <key>                       landmark from sources/ (snapped to its
                                   street; street "@roundabout" = on the roundabout)
    x <street A> | <street B> @<z>  intersection; @<z> = zone or landmark near which
                                    to look (needed: Rodadero/Gaira repeat the numbering)
    on <street> @<z>               point on a street nearest to zone/landmark z
    pt <lat>,<lon>                 fixed coordinate
    ptd <lat>,<lon>,<bearing>      fixed coordinate, snapped to a road that may be driven
                                   in that compass direction (map-matching a traced line)
    node <lat>,<lon>               corner of the road network, used as it is (a line matched beforehand)
    >>> <text>                     start of the return direction: the route gets two
                                   shapes, <route>_0 (ida) and <route>_1 (regreso)
    todo <text>                    not resolved yet (e.g. internal loop in a barrio
                                   with no point in OSM): reported, not routed

Writes <out>/shapes.geojson (one LineString per route or direction),
<out>/shape_nodes.json (the OSM node ids along each shape) and
<out>/shapes_report.csv (length, points, todo's, unresolved points);
<out> is set in scripts/nets.py.

Usage: python scripts/build_shapes.py [--net sm] [ROUTE ...]
"""

from __future__ import annotations

import csv
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nets import parse_args  # noqa: E402
from roadnet import RoadNet, haversine  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NET, CFG, ARGS = parse_args(sys.argv[1:])
VIAS = CFG["vias"]


def load_points() -> dict[str, dict]:
    pts = {}
    for f in CFG["landmarks"]:
        if not f.exists():
            continue
        for row in csv.DictReader(open(f, encoding="utf-8")):
            pts[row["key"]] = {"lonlat": (float(row["lon"]), float(row["lat"])), "street": row["street"] or None}
    for row in csv.DictReader(open(ROOT / "sources" / "zones.csv", encoding="utf-8")):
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
    if kind == "node":
        lat, lon = (float(v) for v in rest.split(","))
        return R.nearest((lon, lat)), rest, None
    if kind == "ptd":
        lat, lon, brg = (float(v) for v in rest.split(","))
        n = R.nearest_directed((lon, lat), brg)
        return (n, rest, None) if n is not None else (None, line, "no road in that direction")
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


def parts(route: str) -> list[tuple[str, list[str]]]:
    """Via file -> [(shape key, lines)]: one part, or ida/regreso split at '>>>'."""
    lines = [l.split("#", 1)[0].strip() for l in (VIAS / f"{route}.txt").read_text(encoding="utf-8").splitlines()]
    lines = [l for l in lines if l]
    cut = [i for i, l in enumerate(lines) if l.startswith(">>>")]
    if not cut:
        return [(route, lines)]
    i = cut[0]
    # the return starts where the outward direction ends
    last = next(l for l in reversed(lines[:i]) if not l.startswith("todo"))
    return [(f"{route}_0", lines[:i]), (f"{route}_1", [last] + lines[i + 1:])]


def best_side(R: RoadNet, nodes, kinds, radius: float = 150.0, maxcand: int = 8):
    """A landmark next to a divided road (the Troncal) snaps to one carriageway,
    which may be the wrong one for the bus's direction: try the routable nodes
    within radius and keep the one with the shortest route prev -> node -> next.
    Only for 'lm' and 'pt' points (streets and traced points stay as they are)."""
    def dist(a, b):
        try:
            return R.route(a, b)[1]
        except ValueError:
            return float("inf")
    out = list(nodes)
    for i in range(len(out)):
        if kinds[i] not in ("lm", "pt") or len(out) < 2:
            continue
        c0 = R.coord[out[i]]
        # stay on the street the point was snapped to (e.g. the Troncal)
        names0 = {R.ways[w].get("name") for w in R.node_ways[out[i]]
                  if R.ways[w].get("highway", "").replace("_link", "") in ("trunk", "primary")} - {None}
        near = sorted((haversine(R.coord[n], c0), n) for n in R.adj
                      if abs(R.coord[n][0] - c0[0]) < 0.001 and abs(R.coord[n][1] - c0[1]) < 0.001)
        cands, seen_ways = [], set()
        for d, n in near:
            if d > radius:
                break
            ways = frozenset(R.node_ways[n])
            if names0 and not names0 & {R.ways[w].get("name") for w in ways}:
                continue
            if ways in seen_ways:
                continue
            seen_ways.add(ways)
            cands.append(n)
            if len(cands) >= maxcand:
                break
        def cost(n):
            return (dist(out[i - 1], n) if i > 0 else 0) + (dist(n, out[i + 1]) if i < len(out) - 1 else 0)
        best = min(cands or [out[i]], key=cost)
        out[i] = best
    return out


def drop_detours(R: RoadNet, nodes, labels, kinds, problems, factor=2.0, extra=400):
    """Traced points ('ptd') can sit where OSM has no matching turn: if going from
    the previous to the next point directly is much shorter than via this one,
    leave the point out (reported in problems)."""
    def dist(a, b):
        try:
            return R.route(a, b)[1]
        except ValueError:
            return float("inf")
    i = 1
    while i < len(nodes) - 1:
        if kinds[i] == "ptd":
            via = dist(nodes[i - 1], nodes[i]) + dist(nodes[i], nodes[i + 1])
            direct = dist(nodes[i - 1], nodes[i + 1])
            if via > factor * direct and via - direct > extra:
                problems.append(f"skipped {labels[i]} ({via / 1000:.1f} km via, {direct / 1000:.1f} km without)")
                del nodes[i], labels[i], kinds[i]
                continue
        i += 1
    # last traced point: if it only adds a loop at the end, drop it too
    while len(nodes) > 2 and kinds[-1] == "ptd":
        last = dist(nodes[-2], nodes[-1])
        if last > factor * haversine(R.coord[nodes[-2]], R.coord[nodes[-1]]) and last > extra:
            problems.append(f"skipped end point {labels[-1]} ({last / 1000:.1f} km)")
            del nodes[-1], labels[-1], kinds[-1]
        else:
            break
    return nodes, labels


def build(R: RoadNet, pts: dict, lines: list[str]):
    nodes, labels, todos, problems, kinds = [], [], [], [], []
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
        kinds.append(l.split(" ", 1)[0])
    if NET == "tpc":
        nodes = best_side(R, nodes, kinds)
    nodes, labels = drop_detours(R, nodes, labels, kinds, problems)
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
    if NET == "sm":
        names = {k: v["name"] for k, v in
                 json.load(open(ROOT / "planned" / "itineraries.json", encoding="utf-8")).items()}
    else:
        names = {r["route_id"]: r["name"] for r in
                 csv.DictReader(open(ROOT / "data" / "routes.csv", encoding="utf-8"))}
    routes = ARGS or sorted(p.stem for p in VIAS.glob("*.txt"))
    feats, report, node_paths = [], [], {}
    for route in routes:
      for r, lines in parts(route):
        path, legs, todos, problems = build(R, pts, lines)
        length = sum(l[2] for l in legs)
        node_paths[r] = path
        # a leg much longer than the straight line usually means a wrong via point
        detours = [f"{a} -> {b}: {l / 1000:.1f} km for {s / 1000:.1f} km"
                   for a, b, l, s in legs if s > 300 and l > 2.5 * s]
        feats.append({"type": "Feature",
                      "properties": {"route": r, "name": names.get(route, ""),
                                     "length_km": round(length / 1000, 2), "todo": len(todos)},
                      "geometry": {"type": "LineString",
                                   "coordinates": [[round(c, 6) for c in R.coord[n]] for n in path]}})
        report.append({"route": r, "length_km": round(length / 1000, 2), "vias": len(legs) + 1,
                       "todo": "; ".join(todos), "problems": "; ".join(problems), "detours": "; ".join(detours)})
        flag = "" if not problems else f"  PROBLEMS: {'; '.join(problems)}"
        print(f"{r} {length / 1000:6.1f} km  {len(legs) + 1:2} vias  {len(todos)} todo{flag}")
        for d in detours:
            print(f"      detour {d}")
    out = CFG["out"]
    out.mkdir(parents=True, exist_ok=True)
    if not ARGS:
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
