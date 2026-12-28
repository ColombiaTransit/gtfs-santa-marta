# GTFS Santa Marta city buses (TPC)

GTFS feed for the city buses (*transporte público colectivo*) of Santa Marta in Magdalena, Colombia: the 24 routes of Consorcio Ziruma and Transportes Bastidas.

**Download:** https://github.com/ColombiaTransit/gtfs-santa-marta/releases/latest/download/gtfs-santa-marta.zip

This feed is unofficial. The operators publish no stops or timetables, so most stops are estimates and many headways are from 2016. Lines follow street lists from the municipality, the SETP and the companies. The [release notes](https://github.com/ColombiaTransit/gtfs-santa-marta/releases/latest) list all routes and assumptions.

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
- [Headway, time, vehicles and length on the cards of the STU of 2016](research/stu_cards_2016.csv)
- [Research notes](research/onderzoek.md) (in Dutch)

## Next steps

- Compare the other lines with the satellite maps in the album *Mapa de Rutas STU* of 2016, first 04, 14, 15, 17 and 22.
- Find out which fourth route Transportes Bastidas runs.
- Replace the headways of 2016 and the estimated stops with current ones.
- Check if the SETP has started the new network.

## Realtime research

[Santa Marta GTFS-Realtime research (2026-12-28)](research/santa-marta-realtime-2026-12-28.md) documents Muévete SMR / EXTECH, historical fleet installation versus activation, public news RSS, and current/planned release audits. No public live data source has been verified; keep current and planned networks separate.
