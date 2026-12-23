#!/usr/bin/env python3
"""
Build a GTFS file for the PLANNED network SM101-SM122 of the SETP. These
routes do not run yet (December 2026). Do not load it in a trip planner.

Input: planned/ (lines, stops and itineraries) and raw/osm/ (roads).

ASSUMPTIONS (the SETP publishes no timetables; see planned/README.md):
- one circular trip per route (the loop of the itinerary), frequency based;
- service hours and headways in SERVICE below, taken from what the current
  TPC routes run according to the news (04:00/05:00–20:30, 5–15 min);
- running times from the road type of every edge (SPEED) plus DWELL per stop;
- Colombian public holidays run the Sunday service.

Writes gtfs/*.txt and gtfs.zip.
"""

from __future__ import annotations

import csv
import datetime as dt
import json
import re
import sys
import zipfile
from pathlib import Path

import holidays

sys.path.insert(0, str(Path(__file__).resolve().parent))
from roadnet import RoadNet, haversine  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "build" / "planned"
START = dt.date.today()
END = dt.date(2027, 12, 31)
TZ = "America/Bogota"

AGENCY = {"agency_id": "SETP", "agency_name": "SETP Santa Marta",
          "agency_url": "https://setpsantamarta.gov.co/", "agency_timezone": TZ,
          "agency_lang": "es", "agency_phone": "+57 605 431 7777"}
ROUTE_COLOR, TEXT_COLOR = "0B4F8C", "FFFFFF"        # dark blue of the official route maps

# km/h per OSM highway type (busetas in mixed traffic, stops on demand)
SPEED = {"motorway": 35, "trunk": 30, "primary": 24, "secondary": 20, "tertiary": 18,
         "unclassified": 16, "residential": 15, "living_street": 10, "service": 12, "road": 15}
DWELL = 15            # s per stop

# service_id -> list of (start, end, headway in minutes); end = last departure + 1 s
SERVICE = {
    "LAB": [("05:00", "09:00", 8), ("09:00", "16:00", 12), ("16:00", "19:30", 8), ("19:30", "20:31", 15)],
    "SAB": [("05:00", "20:31", 12)],
    "DOM": [("06:00", "20:01", 15)],
}
LOWER = {"de", "del", "y", "a"}


def title(text: str) -> str:
    """'SANTA RITA (Aeropuerto – Av.SantaRita)' -> 'Santa Rita (Aeropuerto – Av. Santa Rita)'."""
    text = re.sub(r"Av\.(?=\S)", "Av. ", text)
    text = text.replace("SantaRita", "Santa Rita").replace("–", " – ")
    text = re.sub(r"\s-(?=\S)", " – ", text)                      # 'Centro -Nacho'
    text = re.sub(r"\bVIA\b", "VÍA", text)
    text = re.sub(r"\s+", " ", text).strip()
    words = []
    for i, w in enumerate(text.split(" ")):
        lw = w.lower()
        if i and lw in LOWER:
            words.append(lw)
        elif w.isupper() or w.islower():
            words.append(w[:1].upper() + w[1:].lower() if not w.startswith("(") else "(" + w[1:2].upper() + w[2:].lower())
        else:
            words.append(w)
    return " ".join(words).replace("( ", "(")


def secs(hhmm: str) -> int:
    h, m = hhmm.split(":")
    return int(h) * 3600 + int(m) * 60


def hms(s: int) -> str:
    return f"{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}"


def write(name: str, fields: list[str], rows: list[dict]) -> None:
    with open(OUT / name, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main() -> int:
    OUT.mkdir(parents=True, exist_ok=True)
    R = RoadNet()
    names = json.load(open(ROOT / "planned" / "itineraries.json", encoding="utf-8"))
    shapes = {f["properties"]["route"]: f for f in
              json.load(open(ROOT / "planned" / "shapes.geojson", encoding="utf-8"))["features"]}
    paths = json.load(open(ROOT / "planned" / "shape_nodes.json"))
    stops = list(csv.DictReader(open(ROOT / "planned" / "stops.csv", encoding="utf-8")))
    seq = {}
    for r in csv.DictReader(open(ROOT / "planned" / "route_stops.csv", encoding="utf-8")):
        seq.setdefault(r["route"], []).append((int(r["seq"]), r["stop_id"], float(r["dist_m"])))

    write("agency.txt", list(AGENCY), [AGENCY])

    write("stops.txt", ["stop_id", "stop_name", "stop_lat", "stop_lon"],
          [{k: s[k] for k in ("stop_id", "stop_name", "stop_lat", "stop_lon")} for s in stops])

    routes = sorted(seq)
    write("routes.txt", ["route_id", "agency_id", "route_short_name", "route_long_name", "route_desc", "route_type",
                         "route_color", "route_text_color"],
          [{"route_id": r, "agency_id": "SETP", "route_short_name": r,
            "route_long_name": title(names[r]["name"]), "route_desc": "PLANEADA: esta ruta todavía no opera.", "route_type": 3,
            "route_color": ROUTE_COLOR, "route_text_color": TEXT_COLOR} for r in routes])
    write("route_networks.txt", ["network_id", "route_id"], [{"network_id": "setp", "route_id": r} for r in routes])

    # shapes with distance travelled (m)
    shape_rows = []
    for r in routes:
        coords = shapes[r]["geometry"]["coordinates"]
        d = 0.0
        for i, (lon, lat) in enumerate(coords):
            if i:
                d += haversine(coords[i - 1], (lon, lat))
            shape_rows.append({"shape_id": r, "shape_pt_lat": lat, "shape_pt_lon": lon,
                               "shape_pt_sequence": i + 1, "shape_dist_traveled": round(d, 1)})
    shape_rows_len = {}
    for row in shape_rows:
        shape_rows_len[row["shape_id"]] = row["shape_dist_traveled"]
    write("shapes.txt", ["shape_id", "shape_pt_lat", "shape_pt_lon", "shape_pt_sequence",
                         "shape_dist_traveled"], shape_rows)

    # calendar: weekdays, Saturdays, Sundays; holidays -> Sunday service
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

    # running time along each node path, from the road type of each edge
    trips, stop_times, freqs = [], [], []
    for r in routes:
        path = paths[r]
        cum_d, cum_t = [0.0], [0.0]
        for a, b in zip(path, path[1:]):
            d = haversine(R.coord[a], R.coord[b])
            ways = R.node_ways[a] & R.node_ways[b]
            hw = min((R.ways[w].get("highway", "road").replace("_link", "") for w in ways),
                     key=lambda h: -SPEED.get(h, 15), default="road")
            cum_d.append(cum_d[-1] + d)
            cum_t.append(cum_t[-1] + d / (SPEED.get(hw, 15) / 3.6))

        def t_at(dist: float) -> float:
            # linear interpolation of time over distance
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

        shape_len = shape_rows_len[r]
        lst = [(q, s_id, min(dist, shape_len)) for q, s_id, dist in sorted(seq[r])]
        for sid in SERVICE:
            trip_id = f"{r}_{sid}"
            trips.append({"route_id": r, "service_id": sid, "trip_id": trip_id,
                          "trip_headsign": title(names[r]["name"]).split(" (")[0], "direction_id": 0,
                          "shape_id": r})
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

    # fares v2: one flat cash fare on the whole network (2026: Decreto Distrital 237)
    write("networks.txt", ["network_id", "network_name"], [{"network_id": "setp", "network_name": "SETP Santa Marta"}])
    write("fare_media.txt", ["fare_media_id", "fare_media_name", "fare_media_type"],
          [{"fare_media_id": "efectivo", "fare_media_name": "Efectivo", "fare_media_type": 0}])
    write("fare_products.txt", ["fare_product_id", "fare_product_name", "fare_media_id", "amount", "currency"],
          [{"fare_product_id": "pasaje", "fare_product_name": "Pasaje", "fare_media_id": "efectivo",
            "amount": "2950.00", "currency": "COP"}])
    write("fare_leg_rules.txt", ["leg_group_id", "network_id", "fare_product_id"],
          [{"leg_group_id": "setp", "network_id": "setp", "fare_product_id": "pasaje"}])

    write("feed_info.txt", ["feed_publisher_name", "feed_publisher_url", "feed_lang", "feed_start_date",
                            "feed_end_date", "feed_version", "feed_contact_url"],
          [{"feed_publisher_name": "ColombiaTransit",
            "feed_publisher_url": "https://github.com/ColombiaTransit/gtfs-santa-marta",
            "feed_lang": "es", "feed_start_date": START.strftime("%Y%m%d"), "feed_end_date": END.strftime("%Y%m%d"),
            "feed_version": f"{dt.date.today():%Y%m%d}-planned-network-estimated",
            "feed_contact_url": "https://github.com/ColombiaTransit/gtfs-santa-marta/issues"}])

    with zipfile.ZipFile(ROOT / "build" / "gtfs-santa-marta-planned.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for f in sorted(OUT.glob("*.txt")):
            z.write(f, f.name)
    for r in routes:
        rows = [s for s in stop_times if s["trip_id"] == f"{r}_LAB"]
        print(f"{r}: {len(rows)} stops, loop {rows[-1]['arrival_time']}, "
              f"{shapes[r]['properties']['length_km']} km")
    print(f"{len(stops)} stops, {len(trips)} trips, {len(stop_times)} stop_times, {len(cd)} calendar_dates")
    return 0


if __name__ == "__main__":
    sys.exit(main())
