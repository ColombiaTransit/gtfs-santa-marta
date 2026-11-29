# gtfs-santa-marta

> **Let op:** deze feed beschrijft het *geplande* SETP-net SM101–SM122. In de praktijk rijden (nov 2026) nog de genummerde TPC-routes 01–25; zie `docs/onderzoek.md`. Dienstregeling, haltes en rijtijden zijn geschat (`docs/gtfs.md`).

GTFS-feed (in opbouw) voor het **SETP Santa Marta** (Sistema Estratégico de Transporte Público), het stadsbusnet van Santa Marta, Colombia.

## Status

Verkenningsfase. Er bestaat geen officiële GTFS of open data. Beschikbaar is:

- routelijst SM101–SM122 met trajectbeschrijving per straat en routekaart (afbeelding) op
  [setpsantamarta.gov.co – Operaciones](https://setpsantamarta.gov.co/infraestructura-y-operaciones/operaciones/);
- tarief 2026 (Decreto Distrital 237/2026): 2.950 COP zonder airco, 3.050 COP met airco.

Niet beschikbaar: haltes met coördinaten, dienstregeling, frequenties.

Zie [`docs/onderzoek.md`](docs/onderzoek.md) voor alle bronnen en [`data/routes_setp.csv`](data/routes_setp.csv) voor de routelijst.

## Actions

- **Fetch SETP route maps and itineraries** – `scripts/fetch_setp_routes.py` haalt de pagina *Operaciones*, de routekaarten en de trajectteksten naar `raw/web/` (`itinerarios.json`).
- **Fetch OSM data from Overpass** – `scripts/fetch_osm.py` exporteert haltes, busroute-relaties, stations, wegennet en POI's naar `raw/osm/` (© OpenStreetMap-bijdragers, ODbL). Gebruikt `OVERPASS_URL`: secret als dat er is, anders de organisatievariabele.

## Shapes

`python scripts/build_shapes.py` → `data/shapes.geojson` (22 routes). Via-punten per route in `data/vias/`, uitleg en open punten in [`docs/shapes.md`](docs/shapes.md).

## Haltes

`python scripts/build_stops.py` → `data/stops.csv` en `data/route_stops.csv` (OSM-haltes + geschatte haltes elke ~400 m). Zie [`docs/haltes.md`](docs/haltes.md).

## GTFS

`python scripts/build_gtfs.py` → `gtfs.zip` (22 routes, 508 haltes, frequenties). Aannames in [`docs/gtfs.md`](docs/gtfs.md). Action **Build feed** bouwt alles opnieuw en valideert.

## Plan

1. Routekaarten en trajectteksten van de SETP-site ophalen (`raw/web/`).
2. OSM controleren op routerelaties en haltes (Overpass-export, ODbL).
3. Shapes: OSM-relaties waar aanwezig, anders GraphHopper langs de trajectbeschrijving.
4. Haltes: OSM / kaarten / Photon; anders interpolatie langs de shape.
5. `frequencies.txt` op basis van (geschatte) frequenties; fares v2.
