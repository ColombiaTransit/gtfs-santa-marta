# Feed huidig net (TPC) – `gtfs-tpc.zip`

De routes die nu in Santa Marta rijden: de genummerde TPC-routes 01–25, gereden door
**Consorcio Ziruma** (Cootransmag, Rodamar, Rodaturs) en **Transportes Bastidas**. Het geplande
SETP-net SM101–SM122 staat in de andere feed (`gtfs.zip`).

## Bouwen

```
python scripts/import_moovit.py <moovit-gtfs.zip>   # alleen bij nieuwe Moovit-data
python scripts/build_shapes.py --net tpc            # tpc/shapes.geojson, shape_nodes.json, shapes_report.csv
python scripts/build_stops.py --net tpc             # tpc/stops.csv, route_stops.csv
python scripts/build_gtfs_tpc.py                    # tpc/gtfs/*.txt, gtfs-tpc.zip
```

De Action **Build feed** doet dit automatisch voor beide feeds en valideert ze (MobilityData 7.1.0).

## Bestanden

- `tpc/routes.csv`: routelijst (sleutel, nummer, naam, vervoerder, bron, notitie).
- `tpc/vias/<sleutel>.txt`: via-punten per route, ida en regreso gescheiden door `>>>`.
  De syntax staat in [`shapes.md`](shapes.md); `ptd lat,lon,koers` is een punt dat alleen op een weg met
  ongeveer die rijrichting snapt.
- `tpc/landmarks.csv`: extra herkenningspunten (despachos, rotondes, universiteiten) bovenop `data/landmarks.csv`.
- `tpc/moovit_stops.csv`: haltelocaties uit de Moovit-feed, gebruikt zoals OSM-haltes.

## Bronnen per route

| Route | Bron trajecten |
|---|---|
| 03, 15, 16, 03A, 03B, 03D, TAG | Moovit-feed (agency "STU", vóór 2024): via-punten om de 250 m langs de Moovit-shape, opnieuw gerouteerd over OSM |
| 01, 02, 11, 20 | trajectteksten alcaldía Santa Marta 2020 |
| 04, 04A | alcaldía, Boletín feb 2019 |
| 12, 18 | Consorcio Ziruma, feb 2024 (Resolución 1930/2023) |
| 19 | alcaldía, jun 2020 |

De ruwe Moovit-zip staat niet in de repo; alleen de afgeleide via-punten en haltelocaties.
03A, 03B, 03D en TAG zijn Moovit-namen; hun huidige nummer is onbekend.

## Aannames

- Geen dienstregeling bekend: frequenties. Werkdagen 05:00–20:30, elke 10 min in de spits en 15 min daartussen;
  zaterdag elke 15 min; zon- en feestdagen 06:00–20:00, elke 20 min.
- Rijtijd per wegtype plus 15 s per halte (zoals `build_gtfs.py`).
- Haltes: OSM- en Moovit-haltes, aangevuld met geschatte haltes om de ~400 m. Busetas stoppen in de praktijk op verzoek.
- Tarief 2.950 COP (Decreto Distrital 237/2026, zonder airco).
- Kleuren per vervoerder: Ziruma groen, Bastidas rood (geen officiële kleuren).

## Open punten

- **Ontbrekende routes:** 05–10, 13, 14, 17 en 21–25. Van deze routes is geen traject gevonden.
  Van 22 (Santa Rita – Almendros) en 25 (Bastidas – Av. del Río) is alleen de naam bekend.
- Onopgeloste via-punten (`todo` in de via-bestanden):
  - San Tropel (04);
  - Villa del Mar (11, 19);
  - Terranova, Reservas de Curinca en Sierra Dentro (12);
  - Av. de los Estudiantes (20).
- Despachos Líbano en La Rosalía zijn geschat.
- R20 ida maakt een omweg tussen El Cisne en Yucal (3,4 km voor 1,3 km hemelsbreed). Dat is mogelijk echt, maar het is niet gecontroleerd.
