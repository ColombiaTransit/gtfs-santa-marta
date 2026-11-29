#!/usr/bin/env python3
"""
Look up the places in data/geocode_queries.csv (barrios and landmarks from the
itinerary texts that have no point in our OSM export) with our own Photon.

Writes raw/geocode/photon.json: per key the query, the bias point and up to
8 candidates. Already cached keys with the same query are skipped.

The Photon URL comes from PHOTON_URL (secret, or the organization variable).
It is kept out of the log and of error messages. The server sits behind
Cloudflare, so requests carry browser headers.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "raw" / "geocode" / "photon.json"
BBOX = "-74.26,11.08,-74.06,11.32"            # min lon, min lat, max lon, max lat (Santa Marta)

HEADERS = {
    "User-Agent": ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                   "(KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36"),
    "Accept": "application/json,text/html;q=0.9,*/*;q=0.8",
    "Accept-Language": "es-CO,es;q=0.9,en;q=0.8",
}
KEEP = ("name", "street", "housenumber", "district", "locality", "city", "osm_key", "osm_value",
        "type", "osm_type", "osm_id", "extent")


def base_url() -> str:
    url = os.environ.get("PHOTON_URL", "").strip().rstrip("/")
    if not url:
        sys.exit("PHOTON_URL is not set")
    return url if url.endswith("/api") else url + "/api"


def scrub(text: str, secret: str) -> str:
    host = re.sub(r"^https?://", "", secret).split("/")[0]
    return str(text).replace(secret, "<PHOTON_URL>").replace(host, "<photon-host>")


def main() -> int:
    api = base_url()
    s = requests.Session()
    s.headers.update(HEADERS)
    cache = json.loads(CACHE.read_text(encoding="utf-8")) if CACHE.exists() else {}
    rows = list(csv.DictReader((ROOT / "data" / "geocode_queries.csv").open(encoding="utf-8")))
    todo = [r for r in rows if cache.get(r["key"], {}).get("query") != r["query"]]
    print(f"{len(todo)} places to look up ({len(cache)} cached)")
    errors = 0
    for r in todo:
        params = {"q": f"{r['query']}, Santa Marta", "lat": r["bias_lat"], "lon": r["bias_lon"],
                  "limit": 8, "bbox": BBOX}
        try:
            resp = s.get(api, params=params, timeout=30)
            if resp.status_code != 200:
                raise RuntimeError(f"HTTP {resp.status_code}")
            feats = resp.json().get("features", [])
        except Exception as exc:  # noqa: BLE001
            errors += 1
            print(f"  {r['key']}: failed ({scrub(type(exc).__name__ + ': ' + str(exc), api)})")
            if errors >= 5 and errors == todo.index(r) + 1:
                print("Every request fails; stopping.")
                break
            continue
        cache[r["key"]] = {
            "query": r["query"],
            "bias": [float(r["bias_lat"]), float(r["bias_lon"])],
            "results": [{"lat": f["geometry"]["coordinates"][1], "lon": f["geometry"]["coordinates"][0],
                         **{k: f["properties"][k] for k in KEEP if f["properties"].get(k) is not None}}
                        for f in feats],
        }
        best = cache[r["key"]]["results"][:1]
        print(f"  {r['key']}: {len(feats)} -> {best[0].get('name')} ({best[0].get('osm_key')}={best[0].get('osm_value')})"
              if best else f"  {r['key']}: no result")
        time.sleep(0.1)
    CACHE.parent.mkdir(parents=True, exist_ok=True)
    CACHE.write_text(json.dumps(cache, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    hits = sum(1 for v in cache.values() if v["results"])
    print(f"done: {len(cache)} cached, {hits} with results, {errors} errors")
    return 1 if todo and errors == len(todo) else 0


if __name__ == "__main__":
    sys.exit(main())
