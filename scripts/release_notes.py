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
LINES = {"alcaldia-2019": "municipality, 2019", "stu-2019": "STU, 2019", "alcaldia-2020": "municipality, 2020", "ziruma-2024": "company, 2024",
         "fiestas-2024": "SETP, 2024", "stu-2016-12": "STU, 2016"}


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
    table = "\n".join(f"| {r['route_short_name']} | {r['route_long_name']} | {LINES[k['line_source']]} | {k['headway_min']}{' (2024)' if k['headway_source'] == 'setp-2024' else ' (2016)'} |"
                      for r in routes for k in [known[r["route_id"]]])
    print(f"""GTFS feed for the city buses (TPC) that run today in Santa Marta. Unofficial: made by ColombiaTransit, not by the SETP or the companies.

**A rough feed: the lines follow published street lists, but some of these are from 2016. Most headways and all travel times are from 2016 too. Most stops are estimates.**

**Download:** {REPO}/releases/latest/download/gtfs-santa-marta.zip

Valid from {day(info['feed_start_date'])} to {day(info['feed_end_date'])}. {len(routes)} routes, {len(stops)} stops. MobilityData validator: errors 0, warnings {count('WARNING')}.

## Not the new network

The SETP plans a new network with the numbers SM101 to SM122. In December 2026 no sign was found that it runs. In June 2026 the manager of the SETP [said](https://www.opinioncaribe.com/2026/06/24/chatarra-tecnologica-como-21-818-millones-desaparecieron-en-los-buses-de-santa-marta/) that the fare system it depends on did not work. Some travel sites mention bus SM101 to the airport. In this feed routes 03 and 15 go there.

`gtfs-santa-marta-planned.zip` has the planned network. It is for research. **Do not load it in a trip planner.**

## Assumptions

- **Lines:** street lists from 2016 to 2024, joined over the roads of OpenStreetMap. Eleven lines come from the cards *Conoce nuestras rutas* that the STU published in December 2016. The STU was the organisation of the bus companies. The route numbers are the same today, but streets can have changed.
- **Check:** the STU also gave the length of each route. 23 of the 24 lines are within 14% of it. Route 20 is 19% shorter, so detours inside neighbourhoods are probably missing there.
- **Route 22:** a poster of 2016. In 2025 the SETP called it *Santa Rita - Los Almendros*, so it may have changed.
- **Stops:** {source['moovit']} positions from Moovit, {source['osm']} from OpenStreetMap, {source['estimated'] + source['terminal']} estimated. Buses also stop on request. One stop is used for both directions.
- **Headways:** routes 06, 07, 15, 20 and 23 have the headway that the SETP gave in February 2024 for the evening of a football match. The other routes have the headway on the cards of 2016, or a longer one where there were fewer buses in 2019. In 2022 the companies spoke of 5 to 7 minutes on most routes.
- **Saturdays** have a 25% longer headway. Evenings after 19:30, Sundays and public holidays have a 50% longer one.
- **Hours:** 05:00-20:30, Sundays and public holidays 06:00-20:00. Route 15 runs until 22:30, as published in 2025.
- **Travel time:** the time of a round trip on the cards of 2016, divided over the stops by type of road. That time can include a break. This gives 12 to 23 km/h.
- **Fare:** COP 2,950 (Decreto Distrital 237 of 2026). Buses with air conditioning cost COP 3,050; that is not in the feed.
- **Company:** Transportes Bastidas runs four routes. 09, 13 and 16 are known. The others are shown under Consorcio Ziruma.

## Known limits

- **Route 17:** the feed does not have the part to Altos de Bahía Concha.
- **Service to the south:** in May 2026 local councillors reported that buses by Calle 39 and El Pando [no longer came](https://hoydiariodelmagdalena.com.co/1290380/ediles-solicitan-al-setp-retomar-rutas-hacia-el-sur/). Routes 09, 10 and 13 still serve this area in the feed.

## Routes

| Route | Name | Source of the line | Every (min) |
|---|---|---|---|
{table}

Corrections are welcome as an [issue]({REPO}/issues), in Spanish or English. [PROVENANCE.md]({REPO}/blob/main/data/PROVENANCE.md) describes the sources and rights.

Contains data © OpenStreetMap contributors, available under the [ODbL](https://www.openstreetmap.org/copyright). No licence for reuse was found for the Moovit data.

> **En español:** feed no oficial de los buses urbanos actuales, no de las rutas nuevas SM101 a SM122, que todavía no operan. Los recorridos son aproximados. La mayoría de los paraderos son estimados. Varios recorridos, la mayoría de las frecuencias y los tiempos de viaje son del STU de 2016 y pueden haber cambiado.""")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
