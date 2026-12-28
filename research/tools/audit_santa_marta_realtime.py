"""Audit current and research-only planned Santa Marta GTFS ZIPs offline."""
import argparse
import collections
import csv
import hashlib
import io
import json
from pathlib import Path
import zipfile


def audit(path):
    path = Path(path)
    with zipfile.ZipFile(path) as archive:
        def rows(name):
            with archive.open(name + ".txt") as source:
                return list(csv.DictReader(io.TextIOWrapper(source, encoding="utf-8-sig")))
        routes, trips, frequencies, agencies = (rows(n) for n in
                                                ("routes", "trips", "frequencies", "agency"))
        route_ids = {r["route_id"] for r in routes}
        trip_ids = {t["trip_id"] for t in trips}
        return {
            "sha256": hashlib.sha256(path.read_bytes()).hexdigest(),
            "counts": {name: len(rows(name)) for name in (
                "agency", "routes", "trips", "stops", "stop_times", "shapes",
                "frequencies", "calendar", "calendar_dates")},
            "route_types": dict(sorted(collections.Counter(r["route_type"] for r in routes).items())),
            "routes_by_agency": dict(sorted(collections.Counter(r["agency_id"] for r in routes).items())),
            "route_ids": sorted(route_ids),
            "agency_timezones": sorted({a["agency_timezone"] for a in agencies}),
            "frequency_exact_times": dict(sorted(collections.Counter(f.get("exact_times", "") for f in frequencies).items())),
            "unmatched_trip_route_ids": sorted({t["route_id"] for t in trips} - route_ids),
            "unmatched_frequency_trip_ids": sorted({f["trip_id"] for f in frequencies} - trip_ids),
            "preoperational_route_candidates": sorted(route_ids.intersection({"R03", "R11", "R16"})),
            "declared_planned_routes": sum(r.get("route_desc", "").startswith("PLANEADA") for r in routes),
            "feed_info": rows("feed_info"),
        }


def compare(current, planned):
    c, p = audit(current), audit(planned)
    return {
        "current": c,
        "planned_research_only": p,
        "overlapping_route_ids": sorted(set(c["route_ids"]) & set(p["route_ids"])),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("current_zip", type=Path)
    parser.add_argument("planned_zip", type=Path)
    args = parser.parse_args()
    print(json.dumps(compare(args.current_zip, args.planned_zip), ensure_ascii=False, indent=2))
