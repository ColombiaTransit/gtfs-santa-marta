#!/usr/bin/env python3
"""
Stops for every route, along the lines from scripts/build_shapes.py.

No list of stops is published. Busetas stop on demand, with a few marked
paraderos. The feed therefore gets:

1. terminals     start/end of each route (Gaira, Mamatoco, La Lucha) from
                 sources/landmarks.csv;
2. osm           OSM bus stops (raw/osm/overpass_stops.json) within MAX_OSM m
                 of the shape; intercity company stations are left out;
3. estimated     wherever the gap since the previous stop exceeds GAP m: a
                 stop on a shape node, preferably a node another route already
                 uses (shared stops), else a crossing of two named streets,
                 named "Calle X con Carrera Y".

Every stop sits on an OSM node of the road network, so its id is stable
(SM-n<node>) and routes on the same street share stops. Side of the street is
not known: a stop serves both directions.

Writes stops.csv and route_stops.csv (route, seq, stop_id, dist_m) to the
folder set in scripts/nets.py.
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from nets import parse_args  # noqa: E402
from roadnet import RoadNet, haversine, norm  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
NET, CFG, ARGS = parse_args(sys.argv[1:])
MAX_OSM = 30          # m: OSM stop counts for a route when this close to its shape
GAP = 400             # m: aim for a stop every ~GAP m
WINDOW = (300, 550)   # m after the previous stop where an estimated stop may go
MIN_SEP = 150         # m: two stops of one route are at least this far apart
TERMINALS = {"term_gaira": "Terminal de Transferencia de Gaira",
             "term_mamatoco": "Terminal de Transferencia Mamatoco",
             "term_lucha": "Terminal de Transferencia La Lucha"}
# intercity companies and shuttles, not SETP stops
SKIP_NAMES = ("berlinas", "berlinastur", "marsol", "brasilia", "tayrona", "palomino", "minca",
              "terminal de transportes", "terminal de santa marta", "sana marta", "santa marta")


def osm_stops() -> list[dict]:
    data = json.load(open(ROOT / "raw" / "osm" / "overpass_stops.json", encoding="utf-8"))
    out = []
    for e in data["elements"]:
        t = e.get("tags", {})
        if e["type"] == "relation":
            continue
        is_stop = t.get("highway") == "bus_stop" or t.get("public_transport") == "platform"
        if not is_stop:
            continue
        name = t.get("name", "")
        if any(k in name.lower() for k in SKIP_NAMES):
            continue
        if re.search(r"estasion|^to |^bus |parada", name, re.I) or (name.isupper() and len(name) > 4):
            name = ""                    # descriptions, not stop names: name it like the others
        lat = e.get("lat", (e.get("center") or {}).get("lat"))
        lon = e.get("lon", (e.get("center") or {}).get("lon"))
        out.append({"osm_id": f"{e['type'][0]}{e['id']}", "name": name, "lonlat": (lon, lat)})
    return out


def street_label(name: str) -> str:
    return name.replace("Avenida Calle", "Calle").replace("Avenida Carrera", "Carrera")


def node_name(R: RoadNet, n: int, pois: list[tuple], context: list[int] = ()) -> str:
    names = []
    for w in R.node_ways[n]:
        nm = R.ways[w].get("name")
        if nm and not nm.lower().startswith(("salida", "entrada", "acceso")):
            lab = street_label(nm)
            if norm(lab) not in {norm(x) for x in names}:
                names.append(lab)
    # calles before carreras, then the rest
    names.sort(key=lambda s: (0 if s.startswith("Calle") else 1 if s.startswith("Carrera") else 2, s))
    if len(names) >= 2:
        return f"{names[0]} con {names[1]}"
    p = nearest_poi(R.coord[n], pois)
    if names and p:
        return f"{names[0]} - {p}"
    if names:
        return names[0]
    if p:
        return p
    # unnamed way: the nearest named street along the route
    for m in sorted(context, key=lambda m: haversine(R.coord[m], R.coord[n])):
        for w in R.node_ways[m]:
            nm = R.ways[w].get("name")
            if nm and not nm.lower().startswith(("salida", "entrada", "acceso")):
                return street_label(nm)
    return "Parada"


def nearest_poi(lonlat, pois, maxd=120):
    best, bd = None, maxd
    for name, ll in pois:
        if abs(ll[0] - lonlat[0]) > 0.002 or abs(ll[1] - lonlat[1]) > 0.002:
            continue
        d = haversine(ll, lonlat)
        if d < bd:
            best, bd = name, d
    return best


PLACES: list[tuple] = []


def load_pois():
    keep = ("amenity=school", "amenity=university", "amenity=hospital", "amenity=clinic", "shop=mall",
            "shop=supermarket", "amenity=place_of_worship", "leisure=park", "amenity=marketplace",
            "tourism=hotel", "amenity=police", "leisure=stadium", "place=")
    out = []
    for p in csv.DictReader(open(ROOT / "raw" / "osm" / "pois.csv", encoding="utf-8")):
        ll = (float(p["lon"]), float(p["lat"]))
        if p["kind"].startswith("place="):
            PLACES.append((p["name"], ll))
        if p["kind"].startswith(keep):
            out.append((p["name"], ll))
    # landmarks from Photon/estimates name places too (Villas del Palmar, Zazué, ...)
    for r in csv.DictReader(open(ROOT / "sources" / "landmarks.csv", encoding="utf-8")):
        if r["source"].startswith("photon:") and not r["key"].startswith(("rot_", "term_")):
            PLACES.append((r["source"].split(":", 1)[1].split(" (")[0], (float(r["lon"]), float(r["lat"]))))
    return out


def project(R: RoadNet, path: list[int], cum: list[float], lonlat) -> list[tuple[float, int, float]]:
    """All passes of the shape within MAX_OSM of a point: (dist_along, nearest node index, offset)."""
    lon0, lat0 = lonlat
    kx, ky = 111320 * math.cos(math.radians(lat0)), 110540
    hits = []
    for i in range(len(path) - 1):
        (x1, y1), (x2, y2) = R.coord[path[i]], R.coord[path[i + 1]]
        if abs(x1 - lon0) > 0.003 and abs(x2 - lon0) > 0.003:
            continue
        ax, ay, bx, by = (x1 - lon0) * kx, (y1 - lat0) * ky, (x2 - lon0) * kx, (y2 - lat0) * ky
        dx, dy = bx - ax, by - ay
        L2 = dx * dx + dy * dy
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, -(ax * dx + ay * dy) / L2))
        d = math.hypot(ax + t * dx, ay + t * dy)
        if d <= MAX_OSM:
            along = cum[i] + t * (cum[i + 1] - cum[i])
            hits.append((along, i if t < 0.5 else i + 1, d))
    # one hit per pass: keep the closest within each 100 m stretch
    hits.sort()
    passes = []
    for h in hits:
        if passes and h[0] - passes[-1][0] < 100:
            if h[2] < passes[-1][2]:
                passes[-1] = h
        else:
            passes.append(h)
    return passes


def disambiguate(R: RoadNet, stops: dict, pois: list[tuple]) -> None:
    """Same name for several stops (long roads): add the nearest landmark, then a direction letter."""
    groups = defaultdict(list)
    for sid, st in stops.items():
        if st["source"] != "terminal":
            groups[st["stop_name"]].append(sid)
    for name, sids in groups.items():
        if len(sids) < 2 and name != "Parada":
            continue
        for sid in sids:
            st = stops[sid]
            ll = (st["stop_lon"], st["stop_lat"])
            p = nearest_poi(ll, pois, maxd=400) or nearest_poi(ll, PLACES, maxd=1500) \
                or nearest_poi(ll, PLACES, maxd=4000)
            if p and p not in name:
                st["stop_name"] = p if name == "Parada" else f"{name} - {p}"
    # still equal: number them from south to north
    groups = defaultdict(list)
    for sid, st in stops.items():
        groups[st["stop_name"]].append(sid)
    for name, sids in groups.items():
        if len(sids) > 1:
            for k, sid in enumerate(sorted(sids, key=lambda x: stops[x]["stop_lat"]), 1):
                stops[sid]["stop_name"] = f"{name} ({k})"


def extra_stops() -> list[dict]:
    """Stops of another source for this network (sources/moovit_stops.csv), treated like OSM stops."""
    f = CFG["extra_stops"]
    if not f or not f.exists():
        return []
    return [{"osm_id": "", "name": "", "src": r["source"], "lonlat": (float(r["lon"]), float(r["lat"]))}
            for r in csv.DictReader(open(f, encoding="utf-8"))]


def main() -> int:
    R = RoadNet()
    paths = json.load(open(CFG["out"] / "shape_nodes.json"))
    lm = {}
    for f in CFG["landmarks"]:
        if f.exists():
            lm.update({r["key"]: r for r in csv.DictReader(open(f, encoding="utf-8"))})
    pois = load_pois()
    osm = osm_stops() + extra_stops()
    terminals = dict(TERMINALS) if NET == "sm" else \
        {k: r["note"] for k, r in lm.items() if k.startswith("desp_")} | {"term_gaira": TERMINALS["term_gaira"]}

    # terminal node per terminal landmark (same snapping as build_shapes)
    term_nodes = {}
    for key, name in terminals.items():
        r = lm[key]
        n = R.nearest((float(r["lon"]), float(r["lat"])), name=r["street"] or None)
        term_nodes[n] = (key, name)

    stops: dict[str, dict] = {}
    route_stops: dict[str, list[tuple[float, str]]] = {}
    chosen_nodes: set[int] = set()

    def add_stop(node: int, source: str, name: str | None = None, osm_id: str = "",
                 context: list[int] = ()) -> str:
        sid = f"{CFG['stop_prefix']}-n{node}"
        if sid not in stops:
            lon, lat = R.coord[node]
            if node in term_nodes:
                source, name = "terminal", term_nodes[node][1]
            stops[sid] = {"stop_id": sid, "stop_name": name or node_name(R, node, pois, context),
                          "stop_lat": round(lat, 6), "stop_lon": round(lon, 6),
                          "source": source, "osm_id": osm_id}
        elif osm_id and not stops[sid]["osm_id"]:
            stops[sid]["osm_id"] = osm_id
            stops[sid]["source"] = "osm"
        chosen_nodes.add(node)
        return sid

    # longest routes first: their estimated stops become the shared ones
    order = sorted(paths, key=lambda r: -len(paths[r]))
    for route in order:
        path = paths[route]
        cum = [0.0]
        for a, b in zip(path, path[1:]):
            cum.append(cum[-1] + haversine(R.coord[a], R.coord[b]))
        pos = {n: i for i, n in enumerate(path)}

        def ctx(node: int) -> list[int]:
            i = pos[node]
            return path[max(0, i - 40): i + 41]
        fixed: list[tuple[float, str]] = []
        # terminals: start and end of the loop
        fixed.append((0.0, add_stop(path[0], "terminal" if path[0] in term_nodes else "estimated")))
        fixed.append((cum[-1], add_stop(path[-1], "terminal" if path[-1] in term_nodes else "estimated")))
        # terminals passed on the way (e.g. SM103 passes Gaira)
        for i, n in enumerate(path[1:-1], 1):
            if n in term_nodes:
                fixed.append((cum[i], add_stop(n, "terminal")))
        # OSM stops on this route
        for s in osm:
            for along, idx, _ in project(R, path, cum, s["lonlat"]):
                fixed.append((cum[idx], add_stop(path[idx], s.get("src", "osm"), s["name"] or None, s["osm_id"],
                                              ctx(path[idx]))))
        fixed.sort()
        # drop fixed stops that crowd each other (keep terminals)
        kept: list[tuple[float, str]] = []
        for along, sid in fixed:
            if kept and along - kept[-1][0] < MIN_SEP and stops[sid]["source"] != "terminal" \
                    and along < cum[-1]:
                continue
            kept.append((along, sid))
        # fill gaps
        result: list[tuple[float, str]] = []
        for (a0, s0), (a1, s1) in zip(kept, kept[1:] + [(None, None)]):
            result.append((a0, s0))
            if a1 is None:
                break
            last = a0
            while a1 - last > GAP + 150:
                lo, hi = last + WINDOW[0], min(last + WINDOW[1], a1 - MIN_SEP)
                cand = [i for i in range(len(path)) if lo <= cum[i] <= hi]
                if not cand:
                    # long edge without nodes (e.g. the doble calzada): first node after the window
                    nxt = next((i for i in range(len(path)) if cum[i] > hi), None)
                    if nxt is None or cum[nxt] > a1 - MIN_SEP:
                        break
                    cand = [nxt]
                target = last + GAP

                def score(i):
                    n = path[i]
                    named = {R.ways[w].get("name") for w in R.node_ways[n] if R.ways[w].get("name")}
                    s = abs(cum[i] - target)
                    if n in chosen_nodes:
                        s -= 200          # reuse another route's stop
                    elif len(named) >= 2:
                        s -= 100          # crossing of two named streets
                    return s
                i = min(cand, key=score)
                result.append((cum[i], add_stop(path[i], "estimated", context=ctx(path[i]))))
                last = cum[i]
        route_stops[route] = result

    # stops dropped while thinning (MIN_SEP) are not used by any route
    used_ids = {sid for lst in route_stops.values() for _, sid in lst}
    stops = {k: v for k, v in stops.items() if k in used_ids}
    disambiguate(R, stops, pois)

    # write
    out = CFG["out"]
    with open(out / "stops.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["stop_id", "stop_name", "stop_lat", "stop_lon", "source", "osm_id"])
        w.writeheader()
        w.writerows(sorted(stops.values(), key=lambda s: s["stop_id"]))
    with open(out / "route_stops.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["route", "seq", "stop_id", "dist_m"])
        for route in sorted(route_stops):
            for seq, (along, sid) in enumerate(route_stops[route], 1):
                w.writerow([route, seq, sid, round(along)])

    used = defaultdict(set)
    for r, lst in route_stops.items():
        for _, sid in lst:
            used[sid].add(r)
    by_src = defaultdict(int)
    for s in stops.values():
        by_src[s["source"]] += 1
    print(f"{len(stops)} stops ({dict(by_src)}), "
          f"{sum(1 for v in used.values() if len(v) > 1)} shared by 2+ routes")
    for r in sorted(route_stops):
        lst = route_stops[r]
        gaps = [b[0] - a[0] for a, b in zip(lst, lst[1:])]
        print(f"  {r}: {len(lst):3} stops, mean gap {sum(gaps) / len(gaps):4.0f} m, max {max(gaps):5.0f} m, "
              f"osm {sum(1 for _, s in lst if stops[s]['source'] == 'osm')}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
