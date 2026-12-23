"""Freeze the lines and stops in build/work/ as the tables in data/ (patterns, shapes, stops).

Run build_shapes.py and build_stops.py first. Adds travel times and cleans the stop names.
"""
import csv
import json
import re

from build_planned import DWELL, SPEED
from build_stops import nearest_poi
from nets import NETS, ROOT
from roadnet import RoadNet, haversine

WORK = NETS["tpc"]["out"]
# Shortened or unclear names in OpenStreetMap
WORDS = [(r"\bDist\b", "Distrital"), (r"\bMix\b", "Mixta"), (r"\bPar Te\b", "Parte"), (r"\bBavariaboston\b", "Bavaria Boston"), (r"\bUrbano Don Jaca\b", "Don Jaca"),
         (r"INSTITUCION NUEVA ENSEÑANZA", "Institución Nueva Enseñanza"), (r"\bSas\b", ""), (r"RokaDura Hostel", ""), (r"\bEduc Bas\b|\bBas Primaria\b", "Primaria"), (r"\bInteg\b", "Integral"), (r"\bCrist\b", "Cristiano"),
         (r"\bPedag\b", "Pedagógica"), (r"\bIed\b", "IED"), (r"\bCai\b", "CAI"), (r"Posos", "Pozos"), (r"Miraflorez", "Miraflores"), (r"Sierra mar", "Sierra Mar"),
         (r"(?i)Azul Bus Para Taganga - ", ""), (r"(?i)rapimercar", "Rapimercar"), (r" / Giancarlo.*", ""), (r"Vía Santa Marta - Ciénaga", "Troncal del Caribe"),
         (r"Rodadero ?- ?Cruce Alcatraces", "Cruce Alcatraces"), (r"Avenida Troncal", "Troncal"), (r"( con |^)Paralela Av\. Troncal del Caribe", r"\1Troncal del Caribe"),
         (r"\b(Calle|Carrera)(\d)", r"\1 \2"), (r"Troncal del Caribe con Troncal del Caribe", "Troncal del Caribe"), (r"Vía Santa Marta - Gaira", "Vía a Gaira")]
DEPOT_RADIUS = 350  # m


def read(path):
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def write(name, rows):
    with (ROOT / "data" / f"{name}.csv").open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def clean(name):
    name = re.sub(r" \(\d+\)$", "", name)
    for a, b in WORDS:
        name = re.sub(a, b, name)
    return re.sub(r"\s+", " ", name).strip(" -")


def main():
    R = RoadNet()
    streets = [(p["name"], R.coord[n]) for p in R.ways.values() if p.get("name") for n in p["nodes"]
               if not p["name"].lower().startswith(("salida", "entrada", "acceso"))]
    paths = json.loads((WORK / "shape_nodes.json").read_text())
    stops = {s["stop_id"]: s for s in read(WORK / "stops.csv")}
    cards = {"R" + r["number"]: 60 * int(r["round_trip_min"]) for r in read(ROOT / "research" / "stu_cards_2016.csv")}
    patterns, shapes = [], []
    seq = {}
    for r in read(WORK / "route_stops.csv"):
        seq.setdefault(r["route"], []).append((float(r["dist_m"]), r["stop_id"]))
    for pid, path in sorted(paths.items()):
        dist, time = [0.0], [0.0]
        for a, b in zip(path, path[1:]):
            d = haversine(R.coord[a], R.coord[b])
            kinds = [R.ways[w].get("highway", "road").replace("_link", "") for w in R.node_ways[a] & R.node_ways[b]]
            dist.append(dist[-1] + d)
            time.append(time[-1] + d / (max((SPEED.get(k, 15) for k in kinds), default=15) / 3.6))
        for i, n in enumerate(path):
            if i and dist[i] - dist[i - 1] < 0.05:
                continue
            lon, lat = R.coord[n]
            shapes.append(dict(pattern_id=pid, sequence=i + 1, lat=round(lat, 6), lon=round(lon, 6), shape_dist_traveled=round(dist[i], 1)))
        keep = []
        for at, sid in seq[pid]:
            at = min(at, dist[-1])
            if keep and (at - keep[-1][0] < 60 or sid == keep[-1][1]):
                keep.pop() if len(keep) > 1 else None
                if keep and keep[-1][1] == sid:
                    continue
            keep.append((at, sid))
        for k, (at, sid) in enumerate(keep):
            i = min(range(len(dist)), key=lambda i: abs(dist[i] - at))  # Every stop is at a point of the line
            patterns.append(dict(pattern_id=pid, sequence=k + 1, stop_id=sid, run_seconds=round(time[i] + k * DWELL), shape_dist_traveled=round(dist[i], 1)))
    depots = [(r["note"], (float(r["lon"]), float(r["lat"]))) for r in read(ROOT / "sources" / "depots.csv") if r["key"].startswith(("desp_", "end_"))]
    ends = {seq[pid][i][1] for pid in seq for i in (0, -1)}
    # The cards of the STU give the time of a round trip for some routes. Others get the average difference.
    raw = {}
    for p in patterns:
        raw[p["pattern_id"]] = p["run_seconds"]
    factor = {r: t / (raw[r + "_0"] + raw[r + "_1"]) for r, t in cards.items()}
    mean = sum(cards.values()) / sum(raw[r + d] for r in cards for d in ("_0", "_1"))
    print("time factors", {r: round(f, 2) for r, f in factor.items()}, "other routes", round(mean, 2))
    for p in patterns:
        p["run_seconds"] = round(p["run_seconds"] * factor.get(p["pattern_id"][:3], mean))
    used = {p["stop_id"] for p in patterns}
    out = []
    for sid, s in sorted(stops.items()):
        if sid not in used:
            continue
        at = (float(s["stop_lon"]), float(s["stop_lat"]))
        name = clean(s["stop_name"])
        if name in ("Parada", ""):
            name = clean(min(streets, key=lambda p: haversine(p[1], at))[0])
        if sid in ends:
            name = nearest_poi(at, depots, maxd=DEPOT_RADIUS) or name
        out.append(dict(stop_id=sid, stop_name=name, lat=s["stop_lat"], lon=s["stop_lon"], source=s["source"]))
    write("patterns", patterns)
    write("shapes", shapes)
    write("stops", out)
    print(len(out), "stops,", len(paths), "patterns")


if __name__ == "__main__":
    main()
