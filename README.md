# GTFS Santa Marta city buses (TPC)

GTFS feed for the city buses (*transporte público colectivo*) of Santa Marta in Magdalena, Colombia: 18 of about 24 routes of Consorcio Ziruma and Transportes Bastidas.

**Download:** https://github.com/ColombiaTransit/gtfs-santa-marta/releases/latest/download/gtfs-santa-marta.zip

This feed is unofficial and largely estimated. The operators publish no stops or timetables. Lines follow street lists from the municipality, the SETP and the companies. The [release notes](https://github.com/ColombiaTransit/gtfs-santa-marta/releases/latest) list all routes and assumptions.

## Planned network

The SETP plans a new network, SM101 to SM122. **It does not run yet** (December 2026). It is a separate file in each release, `gtfs-santa-marta-planned.zip`, for research only. See [planned/](planned/README.md).

## Building and releasing

```sh
pip install 'holidays>=0.60,<1'
python scripts/build_gtfs.py
```

This writes `build/gtfs-santa-marta.zip` from the tables in `data/`. The calendar covers three months from the build date; use `--start` for another date. [PROVENANCE.md](data/PROVENANCE.md) describes the tables, their sources and the rights.

*Build and validate GTFS* does the same with tests and the MobilityData validator. *Release GTFS* publishes the feed when the data or scripts change on `main`, and every month to extend the calendar. The download address stays the same.

*Fetch OSM data from Overpass* refreshes the roads and stops in `raw/osm/`. Start it by hand. It does not change the feed.

## Research

- [All route numbers, with names and number of vehicles](research/current_routes.csv)
- [Research notes](research/onderzoek.md) (in Dutch)

## Next steps

- Find the streets of routes 08, 09, 10, 21, 24 and 25.
- Find a street list for routes 07, 14, 15 and 17.
- The STU published [all its routes](https://x.com/STU_SantaMarta/status/811256627449970693) on Facebook in December 2016. Use that album if it still exists.
- Find out which other three routes Transportes Bastidas runs.
- Replace the estimated headways and stops with real ones.
- Check if the SETP has started the new network.
