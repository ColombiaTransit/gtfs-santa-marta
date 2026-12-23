"""Build the GTFS feed for the city buses (TPC) that run today in Santa Marta from the tables in data/.

Lines are rebuilt from published street lists. Most stops, all travel times and most headways are estimates. See README.md.
"""
import argparse
import calendar
import csv
import io
import json
import math
import zipfile
from collections import defaultdict
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

import holidays

ROOT = Path(__file__).resolve().parents[1]
MONTHS = 3
FARE = "2950.00"  # COP, bus without air conditioning, Decreto Distrital 237 of 2026
SETP = "https://setpsantamarta.gov.co/"
NOTE = "Recorrido aproximado. Los paraderos, las horas de paso y la frecuencia son estimados: los buses también paran a pedido."
DAY_NAMES = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday")
SERVICES = {"weekday": (1, 1, 1, 1, 1, 0, 0), "saturday": (0, 0, 0, 0, 0, 1, 0), "sunday": (0, 0, 0, 0, 0, 0, 1)}
LAST = {"R15": "22:30"}  # Published for route 15 only
AGENCIES = {"ZIRUMA": "Consorcio Ziruma", "BASTIDAS": "Transportes Bastidas"}


def read(name):
    with (ROOT / "data" / f"{name}.csv").open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def clock(seconds):
    s = int(seconds)
    return f"{s // 3600:02d}:{s // 60 % 60:02d}:{s % 60:02d}"


def end_date(start, months):
    year, month = divmod(start.year * 12 + start.month - 1 + months, 12)
    return date(year, month + 1, min(start.day, calendar.monthrange(year, month + 1)[1])) - timedelta(days=1)


def bands(route, day):
    """(start, end, minutes): the daytime headway, longer on Sundays and in the evening."""
    every, slow = int(route["headway_min"]), math.ceil(1.5 * int(route["headway_min"]))
    if day == "sunday":
        return [("06:00", "20:00", slow)]
    if day == "saturday":
        every = math.ceil(1.25 * every)
    return [("05:00", "19:30", every), ("19:30", LAST.get(route["route_id"], "20:30"), slow)]


def build(start):
    end = end_date(start, MONTHS)
    code = lambda d: d.strftime("%Y%m%d")
    routes = {r["route_id"]: r for r in read("routes")}
    patterns = defaultdict(list)
    for r in read("patterns"):
        patterns[r["pattern_id"]].append(r)
    if set(patterns) != {f"{r}_{d}" for r in routes for d in (0, 1)}:
        raise ValueError("Every route needs two directions")

    t = defaultdict(list)
    for aid, name in AGENCIES.items():
        t["agency"].append(dict(agency_id=aid, agency_name=name, agency_url=SETP, agency_timezone="America/Bogota", agency_lang="es"))
    for rid, r in routes.items():
        t["routes"].append(dict(route_id=rid, agency_id=r["agency_id"], route_short_name=r["short_name"], route_long_name=r["name"], route_desc=NOTE, route_type=3))
        t["route_networks"].append(dict(network_id="tpc", route_id=rid))
    for r in read("stops"):
        t["stops"].append(dict(stop_id=r["stop_id"], stop_name=r["stop_name"], stop_lat=r["lat"], stop_lon=r["lon"]))
    for r in read("shapes"):
        t["shapes"].append(dict(shape_id=r["pattern_id"], shape_pt_lat=r["lat"], shape_pt_lon=r["lon"], shape_pt_sequence=r["sequence"],
                                shape_dist_traveled=r["shape_dist_traveled"]))
    for name, days in SERVICES.items():
        t["calendar"].append(dict(service_id=name, **dict(zip(DAY_NAMES, days)), start_date=code(start), end_date=code(end)))
    for day in sorted(holidays.country_holidays("CO", years=range(start.year, end.year + 1))):
        if start <= day <= end and day.weekday() != 6:
            t["calendar_dates"].append(dict(service_id="saturday" if day.weekday() == 5 else "weekday", date=code(day), exception_type=2))
            t["calendar_dates"].append(dict(service_id="sunday", date=code(day), exception_type=1))

    for pid, stops in patterns.items():
        rid, direction = pid.split("_")
        for day in SERVICES:
            trip = f"{pid}-{day}"
            t["trips"].append(dict(route_id=rid, service_id=day, trip_id=trip, trip_headsign=routes[rid][("ida", "regreso")[int(direction)] + "_headsign"],
                                   direction_id=direction, shape_id=pid))
            for s in stops:
                time = clock(s["run_seconds"])
                t["stop_times"].append(dict(trip_id=trip, arrival_time=time, departure_time=time, stop_id=s["stop_id"], stop_sequence=s["sequence"],
                                            shape_dist_traveled=s["shape_dist_traveled"], timepoint=0))
            for first, last, every in bands(routes[rid], day):
                t["frequencies"].append(dict(trip_id=trip, start_time=first + ":00", end_time=last + ":00", headway_secs=every * 60, exact_times=0))

    t["networks"].append(dict(network_id="tpc", network_name="TPC Santa Marta"))
    t["fare_media"].append(dict(fare_media_id="cash", fare_media_name="Efectivo", fare_media_type=0))
    t["fare_products"].append(dict(fare_product_id="single", fare_product_name="Pasaje", fare_media_id="cash", amount=FARE, currency="COP"))
    t["fare_leg_rules"].append(dict(leg_group_id="tpc", network_id="tpc", fare_product_id="single"))
    t["feed_info"].append(dict(feed_publisher_name="ColombiaTransit", feed_publisher_url="https://colombiatransit.co", feed_lang="es",
                               feed_start_date=code(start), feed_end_date=code(end), feed_version=code(start),
                               feed_contact_url="https://github.com/ColombiaTransit/gtfs-santa-marta/issues"))
    t["attributions"] += [
        dict(attribution_id="osm", organization_name="OpenStreetMap contributors (ODbL)", is_producer=1, attribution_url="https://www.openstreetmap.org/copyright"),
        dict(attribution_id="moovit", organization_name="Moovit (some stop positions and lines)", is_producer=1, attribution_url="https://moovitapp.com")]
    return t


def write(tables, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, rows in sorted(tables.items()):
            f = io.StringIO(newline="")
            writer = csv.DictWriter(f, fieldnames=list(dict.fromkeys(k for r in rows for k in r)), restval="", lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)
            z.writestr(f"{name}.txt", f.getvalue())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=date.fromisoformat, default=datetime.now(ZoneInfo("America/Bogota")).date())
    parser.add_argument("--output", type=Path, default=ROOT / "build/gtfs-santa-marta.zip")
    args = parser.parse_args()
    tables = build(args.start)
    write(tables, args.output)
    print(json.dumps({k: len(v) for k, v in tables.items()}))


if __name__ == "__main__":
    main()
