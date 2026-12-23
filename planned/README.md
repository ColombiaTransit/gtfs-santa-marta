# Planned network SM101–SM122

**These routes do not run yet.** The SETP wants to add them when its central fare system works. In June 2026 the manager of the SETP said that this system did not work. No start date was found.

`python scripts/build_planned.py` writes `build/gtfs-santa-marta-planned.zip` from this folder. Do not load it in a trip planner next to the feed of today.

- `itineraries.json`: street lists of the [SETP](https://setpsantamarta.gov.co/infraestructura-y-operaciones/operaciones/), page last updated in April 2023.
- `vias/`: the points of each route, taken from those street lists and the route maps.
- `shapes.geojson`, `shape_nodes.json`, `stops.csv`, `route_stops.csv`: made with `build_shapes.py --net sm` and `build_stops.py --net sm`.

Stops, hours, headways and travel times are all estimates.
