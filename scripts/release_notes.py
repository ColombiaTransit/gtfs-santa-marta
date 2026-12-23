"""Check the built feed and print the release notes in Markdown."""
import csv
import io
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = "https://github.com/ColombiaTransit/gtfs-santa-marta"
LINES = {"stu-2016": "STU, 2016", "alcaldia-2019": "municipality, 2019", "stu-2019": "STU, 2019", "alcaldia-2020": "municipality, 2020", "ziruma-2024": "company, 2024",
         "fiestas-2024": "SETP, 2024", "moovit": "Moovit, before 2024", "estimated": "partly guessed"}


def main(directory):
    notices = json.loads((directory / "validation/report.json").read_text())["notices"]
    count = lambda level: sum(n.get("totalNotices", 0) for n in notices if n.get("severity") == level)
    if count("ERROR"):
        raise SystemExit("Validator errors; refusing release")
    with zipfile.ZipFile(directory / "gtfs-santa-marta.zip") as z:
        rows = lambda name: list(csv.DictReader(io.StringIO(z.read(name + ".txt").decode())))
        routes, stops, info = rows("routes"), rows("stops"), rows("feed_info")[0]
    read = lambda name: list(csv.DictReader((ROOT / "data" / name).open(encoding="utf-8", newline="")))
    source, known = Counter(r["source"] for r in read("stops.csv")), {r["route_id"]: r for r in read("routes.csv")}
    day = lambda d: f"{d[:4]}-{d[4:6]}-{d[6:]}"
    table = "\n".join(f"| {r['route_short_name']} | {r['route_long_name']} | {LINES[k['line_source']]} | {k['headway_min']}{'' if k['headway_source'] == 'setp-2024' else ' (estimate)'} |"
                      for r in routes for k in [known[r["route_id"]]])
    print(f"""GTFS feed for the city buses (TPC) that run today in Santa Marta. Unofficial: made by ColombiaTransit, not by the SETP or the companies.

**A rough feed: the lines follow published street lists, but most stops, all travel times and most headways are estimates. Six routes are missing.**

**Download:** {REPO}/releases/latest/download/gtfs-santa-marta.zip

Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(routes)} routes, {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## Not the new network

The SETP plans a new network with the numbers SM101 to SM122. In December 2026 no sign was found that it runs. In June 2026 the manager of the SETP [said](https://www.opinioncaribe.com/2026/06/24/chatarra-tecnologica-como-21-818-millones-desaparecieron-en-los-buses-de-santa-marta/) that the fare system it depends on did not work. Some travel sites mention bus SM101 to the airport. In this feed that is route 03.

`gtfs-santa-marta-planned.zip` has the planned network. It is for research. **Do not load it in a trip planner.**

## Assumptions

- **Lines:** street lists from 2016 to 2024, joined over the roads of OpenStreetMap. Small detours inside neighbourhoods can be missing. Changes since then may not be known.
- **Route 07:** no street list was found. The ends and a few streets are known; the rest is like route 02.
- **Route 22:** a poster of 2016. In 2025 the SETP called it *Santa Rita - Los Almendros*, so it may have changed.
- **Routes 14, 15 and 17:** lines of a Moovit export from before 2024.
- **Stops:** {source['moovit']} positions from Moovit, {source['osm']} from OpenStreetMap, {source['estimated'] + source['terminal']} estimated. Buses also stop on request. One stop is used for both directions.
- **Headways:** routes 06, 07, 15, 20 and 23 have the headway that the SETP gave in February 2024 for the evening of a football match. The other routes have 8 minutes, the middle of those five. In 2022 the companies spoke of 5 to 7 minutes on most routes.
- **Saturdays** have a 25% longer headway. Evenings after 19:30, Sundays and public holidays have a 50% longer one.
- **Hours:** 05:00-20:30, Sundays and public holidays 06:00-20:00. Route 15 runs until 22:30, as published in 2025.
- **Travel time:** 15 to 19 km/h, from the type of road plus 15 seconds per stop.
- **Fare:** COP 2,950 (Decreto Distrital 237 of 2026). Buses with air conditioning cost COP 3,050; that is not in the feed.
- **Company:** Transportes Bastidas runs four routes. Only 16 is known by number. The others are shown under Consorcio Ziruma.

## Missing

- **Routes 08, 09, 10, 21, 24 and 25:** no street list was found.
- **Route 17:** the part to Altos de Bahía Concha.
- **Service to the south:** in May 2026 local councillors reported that buses by Calle 39 and El Pando [no longer came](https://hoydiariodelmagdalena.com.co/1290380/ediles-solicitan-al-setp-retomar-rutas-hacia-el-sur/). Route 13 still enters El Pando in this feed.

## Routes

| Route | Name | Source of the line | Every (min) |
|---|---|---|---|
{table}

Corrections are welcome as an [issue]({REPO}/issues), in Spanish or English. [PROVENANCE.md]({REPO}/blob/main/data/PROVENANCE.md) describes the sources and rights.

Contains data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright). No licence for reuse was found for the Moovit data.

> **En español:** feed no oficial de los buses urbanos actuales, no de las rutas nuevas SM101 a SM122, que todavía no operan. Los recorridos son aproximados. La mayoría de los paraderos y frecuencias y todas las horas de paso son estimados. Faltan las rutas 08, 09, 10, 21, 24 y 25.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
