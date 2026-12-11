#!/usr/bin/env python3
"""
Build the GTFS feed for the routes that run today in Santa Marta (TPC routes
01–25 of Consorcio Ziruma and Transportes Bastidas), from:

    tpc/routes.csv                                route names and operators
    tpc/shapes.geojson, tpc/shape_nodes.json      (build_shapes.py --net tpc)
    tpc/stops.csv, tpc/route_stops.csv            (build_stops.py --net tpc)

Shape keys are '<route>_0' (ida) and '<route>_1' (regreso); a key without a
suffix is a one-way route. Each direction is one trip pattern.

ASSUMPTIONS (no operator publishes timetables; see docs/tpc.md):
- frequency based, service hours and headways in SERVICE below, from what the
  news says about the TPC (04:00/05:00–20:30, busetas every 8–15 min);
- running times from the road type of every edge plus a dwell per stop, as in
  build_gtfs.py;
- Colombian public holidays run the Sunday service.

Writes tpc/gtfs/*.txt and gtfs-tpc.zip.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import sys
import zipfile
from pathlib import Path

import holidays

sys.path.insert(0, str(Path(__file__).resolve().parent))
from build_gtfs import DWELL, SPEED, TZ, hms  # noqa: E402
from roadnet import RoadNet, haversine  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tpc"
OUT = SRC / "gtfs"
START = dt.date.today()
END = dt.date(2027, 12, 31)

AGENCIES = [
    {"agency_id": "ZIRUMA", "agency_name": "Consorcio Ziruma",
     "agency_url": "https://setpsantamarta.gov.co/", "agency_timezone": TZ, "agency_lang": "es"},
    {"agency_id": "BASTIDAS", "agency_name": "Transportes Bastidas S.C.A.",
     "agency_url": "https://setpsantamarta.gov.co/", "agency_timezone": TZ, "agency_lang": "es"},
]
COLOR = {"ZIRUMA": ("1B7F3B", "FFFFFF"), "BASTIDAS": ("B71C1C", "FFFFFF")}

# service_id -> list of (start, end, headway in minutes); end = last departure + 1 s
SERVICE = {
    "LAB": [("05:00", "09:00", 10), ("09:00", "16:00", 15), ("16:00", "19:30", 10), ("19:30", "20:31", 20)],
    "SAB": [("05:00", "20:31", 15)],
    "DOM": [("06:00", "20:01", 20)],
}


def write(name: str, fields: list[str], rows: list[dict]) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    OUT.mkdir(exist_ok=True)
    R = RoadNet()
    meta = {r["route_key"]: r for r in csv.DictReader(open(SRC / "routes.csv", encoding="utf-8"))}
    shapes = {f["properties"]["route"]: f for f in
              json.load(open(SRC / "shapes.geojson", encoding="utf-8"))["features"]}
    paths = json.load(open(SRC / "shape_nodes.json"))
    stops = list(csv.DictReader(open(SRC / "stops.csv", encoding="utf-8")))
    seq: dict[str, list] = {}
    for r in csv.DictReader(open(SRC / "route_stops.csv", encoding="utf-8")):
        seq.setdefault(r["route"], []).append((int(r["seq"]), r["stop_id"], float(r["dist_m"])))

    write("agency.txt", list(AGENCIES[0]), AGENCIES)
    used = {s for lst in seq.values() for _, s, _ in lst}
    write("stops.txt", ["stop_id", "stop_name", "stop_lat", "stop_lon"],
          [{k: s[k] for k in ("stop_id", "stop_name", "stop_lat", "stop_lon")} for s in stops
           if s["stop_id"] in used])

    patterns = sorted(seq)                       # 'R01_0', 'R01_1', 'MTAG', ...
    keys = sorted({p.split("_")[0] for p in patterns}, key=lambda k: (meta[k]["route_short_name"], k))
    write("routes.txt", ["route_id", "agency_id", "route_short_name", "route_long_name", "route_desc",
                         "route_type", "route_color", "route_text_color"],
          [{"route_id": k, "agency_id": meta[k]["agency_id"], "route_short_name": meta[k]["route_short_name"],
            "route_long_name": meta[k]["route_long_name"],
            "route_desc": "Recorrido estimado (fuente: " + ("Moovit" if meta[k]["source"] == "moovit"
                                                            else "noticias / alcaldía") + ")",
            "route_type": 3, "route_color": COLOR[meta[k]["agency_id"]][0],
            "route_text_color": COLOR[meta[k]["agency_id"]][1]} for k in keys])
    write("route_networks.txt", ["network_id", "route_id"], [{"network_id": "tpc", "route_id": k} for k in keys])

    shape_rows, shape_len = [], {}
    for p in patterns:
        coords = shapes[p]["geometry"]["coordinates"]
        d = 0.0
        for i, (lon, lat) in enumerate(coords):
            if i:
                d += haversine(coords[i - 1], (lon, lat))
            shape_rows.append({"shape_id": p, "shape_pt_lat": lat, "shape_pt_lon": lon,
                               "shape_pt_sequence": i + 1, "shape_dist_traveled": round(d, 1)})
        shape_len[p] = d
    write("shapes.txt", ["shape_id", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence",
                         "shape_dist_traveled"], shape_rows)

    write("calendar.txt", ["service_id", "monday", "tuesday", "wednesday", "thursday", "friday", "saturday",
                           "sunday", "start_date", "end_date"],
          [{"service_id": sid, **{d: int(d in days) for d in ("monday", "tuesday", "wednesday", "thursday",
                                                                 "friday", "saturday", "sunday")},
            "start_date": START.strftime("%Y%m%d"), "end_date": END.strftime("%Y%m%d")}
           for sid, days in (("LAB", {"monday", "tuesday", "wednesday", "thursday", "friday"}),
                             ("SAB", {"saturday"}), ("DOM", {"sunday"}))])
    hol = holidays.Colombia(years=range(START.year, END.year + 1))
    cd = []
    for day in sorted(hol):
        if not START <= day <= END or day.weekday() == 6:
            continue
        cd.append({"service_id": "LAB" if day.weekday() < 5 else "SAB", "date": day.strftime("%Y%m%d"),
                   "exception_type": 2})
        cd.append({"service_id": "DOM", "date": day.strftime("%Y%m%d"), "exception_type": 1})
    write("calendar_dates.txt", ["service_id", "date", "exception_type"], cd)

    trips, stop_times, freqs = [], [], []
    for p in patterns:
        key, _, d_id = p.partition("_")
        direction = int(d_id or 0)
        ends = [e.strip() for e in meta[key]["route_long_name"].split("–")]
        headsign = ends[0] if direction == 1 else ends[-1]
        path = paths[p]
        cum_d, cum_t = [0.0], [0.0]
        for a, b in zip(path, path[1:]):
            d = haversine(R.coord[a], R.coord[b])
            ways = R.node_ways[a] & R.node_ways[b]
            hw = min((R.ways[w].get("highway", "road").replace("_link", "") for w in ways),
                     key=lambda h: -SPEED.get(h, 15), default="road")
            cum_d.append(cum_d[-1] + d)
            cum_t.append(cum_t[-1] + d / (SPEED.get(hw, 15) / 3.6))
        scale = shape_len[p] / cum_d[-1] if cum_d[-1] else 1.0

        def t_at(dist: float) -> float:
            dist /= scale
            lo, hi = 0, len(cum_d) - 1
            while hi - lo > 1:
                mid = (lo + hi) // 2
                if cum_d[mid] <= dist:
                    lo = mid
                else:
                    hi = mid
            span = cum_d[hi] - cum_d[lo]
            f = 0 if span == 0 else (dist - cum_d[lo]) / span
            return cum_t[lo] + f * (cum_t[hi] - cum_t[lo])

        lst = []
        for q, s_id, dist in sorted(seq[p]):
            dist = min(dist, shape_len[p])
            if lst and dist <= lst[-1][2] + 1:
                lst.pop()              # two stops at one spot (end of the shape): keep the later one
            lst.append((q, s_id, dist))
        for sid in SERVICE:
            trip_id = f"{p}_{sid}"
            trips.append({"route_id": key, "service_id": sid, "trip_id": trip_id, "trip_headsign": headsign,
                          "direction_id": direction, "shape_id": p})
            prev = -1
            for k, (_, stop_id, dist) in enumerate(lst):
                t = int(round(t_at(dist) + k * DWELL))
                t = max(t, prev + 1) if k else 0
                prev = t
                stop_times.append({"trip_id": trip_id, "arrival_time": hms(t), "departure_time": hms(t),
                                   "stop_id": stop_id, "stop_sequence": k + 1,
                                   "shape_dist_traveled": round(dist, 1), "timepoint": 0})
            stop_times[-len(lst)]["timepoint"] = 1
            stop_times[-1]["timepoint"] = 1
            for start, end, hw in SERVICE[sid]:
                freqs.append({"trip_id": trip_id, "start_time": start + ":00", "end_time": end + ":00",
                              "headway_secs": hw * 60, "exact_times": 0})
    write("trips.txt", ["route_id", "service_id", "trip_id", "trip_headsign", "direction_id", "shape_id"], trips)
    write("stop_times.txt", ["trip_id", "arrival_time", "departure_time", "stop_id", "stop_sequence",
                             "shape_dist_traveled", "timepoint"], stop_times)
    write("frequencies.txt", ["trip_id", "start_time", "end_time", "headway_secs", "exact_times"], freqs)

    # fares v2: flat cash fare (2026: Decreto Distrital 237, COP 2.950)
    write("networks.txt", ["network_id", "network_name"], [{"network_id": "tpc", "network_name": "TPC Santa Marta"}])
    write("fare_media.txt", ["fare_media_id", "fare_media_name", "fare_media_type"],
          [{"fare_media_id": "efectivo", "fare_media_name": "Efectivo", "fare_media_type": 0}])
    write("fare_products.txt", ["fare_product_id", "fare_product_name", "fare_media_id", "amount", "currency"],
          [{"fare_product_id": "pasaje", "fare_product_name": "Pasaje", "fare_media_id": "efectivo",
            "amount": "2950.00", "currency": "COP"}])
    write("fare_leg_rules.txt", ["leg_group_id", "network_id", "fare_product_id"],
          [{"leg_group_id": "tpc", "network_id": "tpc", "fare_product_id": "pasaje"}])

    write("feed_info.txt", ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date",
                            "feed_end_date", "feed_version", "feed_contact_url"],
          [{"feed_publisher_name": "ColombiaTransit",
            "feed_publisher_url": "https://github.com/ColombiaTransit/gtfs-santa-marta",
            "feed_lang": "es", "feed_start_date": START.strftime("%Y%m%d"), "feed_end_date": END.strftime("%Y%m%d"),
            "feed_version": f"{dt.date.today():%Y%m%d}-tpc-estimated",
            "feed_contact_url": "https://github.com/ColombiaTransit/gtfs-santa-marta/issues"}])

    with zipfile.ZipFile(ROOT / "gtfs-tpc.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.glob("*.txt")):
            z.write(f, f.name)
    for p in patterns:
        rows = [s for s in stop_times if s["trip_id"] == f"{p}_LAB"]
        print(f"{p:7s} {len(rows):3d} stops, {rows[-1]['arrival_time']}, {shape_len[p] / 1000:.1f} km")
    print(f"{len(used)} stops, {len(keys)} routes, {len(trips)} trips, {len(stop_times)} stop_times")
    return 0


if __name__ == "__main__":
    sys.exit(main())
