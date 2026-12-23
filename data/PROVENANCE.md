# How the data was made

State of 23 December 2026.

## routes.csv

The 24 routes that run today, as far as known. `research/current_routes.csv` lists all numbers, with the names in the [SETP report of 2019](https://setpsantamarta.gov.co/wp-content/uploads/Informe-de-Gestio%CC%81n-2019.pdf) (page 14) and in a [press release of 2022](https://seguimiento.co/la-samaria/la-radiografia-del-sistema-de-transporte-publico-en-santa-marta-57519).

`line_source`:

| Value | Source |
|---|---|
| alcaldia-2019 | [Changes to six routes](https://www.santamarta.gov.co/sala-prensa/noticias/alcaldia-de-santa-marta-ordena-modificacion-en-6-rutas-de-buses-urbanos), municipality |
| stu-2019 | [New route 13](https://santamartaaldia.co/esta-es-la-nueva-ruta-que-tendran-14-buses-del-stu-en-santa-marta/), STU |
| alcaldia-2020 | [Routes 01, 02, 20](https://www.santamarta.gov.co/sala-prensa/noticias/alcaldesa-exige-empresas-de-transporte-publico-colectivo-que-cumplan-con-sus) and [06, 11, 19, 23](https://www.santamarta.gov.co/sala-prensa/noticias/rehabilitadas-otras-cuatro-rutas-de-transporte-publico-colectivo-en-santa-marta), municipality |
| ziruma-2024 | [Longer routes 12 and 18](https://santamartaaldia.co/amplian-dos-rutas-buses-de-servicio-publico-en-santa-marta/), Consorcio Ziruma |
| fiestas-2024 | [Longer hours during the Fiestas del Mar](https://santamartaaldia.co/ampliado-horario-para-5-rutas-de-buses-en-fiestas-del-mar/), SETP |
| stu-2016-12 | Cards *Conoce nuestras rutas* of the STU with the streets, [December 2016](https://x.com/STU_SantaMarta/status/811256627449970693) (album on Facebook). For 08, 10, 21, 24 and 25 also a satellite map with the line |

`headway_source` *setp-2024* is a [notice of February 2024](https://www.opinioncaribe.com/2024/02/12/garantizan-movilidad-para-aficionados-al-partido-union-magdalena-vs-llaneros-f-c/) for a football match. *stu-2016* comes from the cards of the STU, in `research/stu_cards_2016.csv`: the headway on the card, or the time of a round trip divided by the number of vehicles in 2019 if that is longer.

`agency_id`: the SETP says that Transportes Bastidas runs four routes. The SETP names 16, and on the cards 09 and 13 leave from its depot. The fourth is not known, so one route can be under the wrong company. Route 05 also left from this depot, but it is not in the list of 2022 and not in this feed.

## shapes.csv, patterns.csv, stops.csv

1. `sources/vias/` has the points of each route in order. `sources/landmarks.csv` and `sources/depots.csv` give the coordinates of places.
2. `scripts/build_shapes.py` finds the way between the points on the roads of OpenStreetMap (`raw/osm/`), with one-way streets.
3. `scripts/build_stops.py` puts stops on the line: stops of OpenStreetMap and Moovit within 30 metres, and an estimated stop about every 400 metres in between.
4. `scripts/make_tables.py` adds the travel times and cleans the stop names.

Repeat with `python scripts/build_shapes.py && python scripts/build_stops.py && python scripts/make_tables.py`.

`source` in `stops.csv`: *osm*, *moovit* (`sources/moovit_stops.csv`, positions only), *terminal* or *estimated*. Stops lie on the middle of the road. The same stop is used in both directions.

Travel time depends on the type of road (15 to 30 km/h) plus 15 seconds per stop. It is then scaled to the time of a round trip on the card of the STU. That time can include a break at the end.

**Check:** the length of a round trip is within 15% of the card for 23 routes, and within about 5% for 13 of them. Route 20 is 19% shorter and route 01 12%: detours inside Cisne and Ciudad Equidad are probably missing. Routes 21 and 24 start at Bonda in this feed. The buses first drive there from the depot in 20 de Octubre.

## Rights

- Roads and part of the stops and names: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).
- The positions of the *moovit* stops come from a Moovit export. No permission or licence for reuse was found.
