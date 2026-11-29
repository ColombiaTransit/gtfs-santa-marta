# Haltes (29 nov 2026)

Het SETP publiceert geen haltes; busetas stoppen grotendeels op verzoek. `scripts/build_stops.py` maakt per route een haltelijst langs
de shape (`data/shape_nodes.json`):

1. **terminal** – begin/eind van de rondrit: Terminal de Transferencia Gaira (OSM), Mamatoco en La Lucha (geschat, zie `docs/shapes.md`).
2. **osm** – OSM-bushaltes binnen 30 m van de shape (59). Vertrekpunten van langeafstandsbedrijven (Marsol, Berlinastur, Brasilia,
   bussen naar Tayrona/Palomino/Minca) worden overgeslagen.
3. **estimated** – waar het gat groter is dan ~550 m een halte ~400 m na de vorige, bij voorkeur op een knoop die een andere route al
   gebruikt (gedeelde halte), anders op een kruising van twee straten met naam ("Calle 22 con Carrera 5").

Elke halte ligt op een OSM-knoop: `stop_id` = `SM-n<node>`, stabiel zolang het wegennet niet verandert; routes over dezelfde straat
delen haltes. De straatkant is onbekend: een halte geldt voor beide richtingen (op de gescheiden doble calzada krijgt elke rijbaan
een eigen halte). Namen langs lange wegen krijgen het dichtstbijzijnde herkenningspunt erbij, anders een volgnummer zuid→noord.

Uitvoer: `data/stops.csv` (stop_id, stop_name, lat, lon, source, osm_id) en `data/route_stops.csv` (route, seq, stop_id, dist_m langs de shape).
Stand: 514 haltes (3 terminal, 59 osm, 452 geschat), 293 gedeeld door 2+ routes, gemiddeld ~400 m, max ~650 m.
