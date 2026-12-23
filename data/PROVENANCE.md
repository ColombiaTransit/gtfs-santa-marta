# How the data was made

State of 23 December 2026.

## routes.csv

The routes that run today and for which a line could be made: 18 of about 24. `research/current_routes.csv` lists all numbers, with the names in the [SETP report of 2019](https://setpsantamarta.gov.co/wp-content/uploads/Informe-de-Gestio%CC%81n-2019.pdf) (page 14) and in a [press release of 2022](https://seguimiento.co/la-samaria/la-radiografia-del-sistema-de-transporte-publico-en-santa-marta-57519).

`line_source`:

| Value | Source |
|---|---|
| stu-2016 | [Poster with street list and map](https://www.facebook.com/STUSantaMarta/photos/comienza-a-operar-nueva-ruta-de-transporte-en-santa-marta-a-partir-del-pr%C3%B3ximo-l/538314529699620/), STU, September 2016. A later [notice](https://www.santamarta.gov.co/sala-prensa/noticias/alcaldia-y-stu-colocan-disposicion-de-los-samarios-buses-para-el-acceso-al) gives the same ends |
| alcaldia-2019 | [Changes to six routes](https://www.santamarta.gov.co/sala-prensa/noticias/alcaldia-de-santa-marta-ordena-modificacion-en-6-rutas-de-buses-urbanos), municipality |
| stu-2019 | [New route 13](https://santamartaaldia.co/esta-es-la-nueva-ruta-que-tendran-14-buses-del-stu-en-santa-marta/), STU |
| alcaldia-2020 | [Routes 01, 02, 20](https://www.santamarta.gov.co/sala-prensa/noticias/alcaldesa-exige-empresas-de-transporte-publico-colectivo-que-cumplan-con-sus) and [06, 11, 19, 23](https://www.santamarta.gov.co/sala-prensa/noticias/rehabilitadas-otras-cuatro-rutas-de-transporte-publico-colectivo-en-santa-marta), municipality |
| ziruma-2024 | [Longer routes 12 and 18](https://santamartaaldia.co/amplian-dos-rutas-buses-de-servicio-publico-en-santa-marta/), Consorcio Ziruma |
| fiestas-2024 | [Longer hours during the Fiestas del Mar](https://santamartaaldia.co/ampliado-horario-para-5-rutas-de-buses-en-fiestas-del-mar/), SETP |
| moovit | A Moovit export of the lines of the STU, from before 2024 |
| estimated | Route 07: ends and a few streets from notices of the SETP, the rest like route 02. The sign on a bus in a fare notice of 2026 reads Av. Libertador, Minuto, La 30, Gaira, Rodadero |

`headway_source` *setp-2024* is a [notice of February 2024](https://www.opinioncaribe.com/2024/02/12/garantizan-movilidad-para-aficionados-al-partido-union-magdalena-vs-llaneros-f-c/) for a football match. *estimated* is 8 minutes, the middle of the five published values.

`agency_id`: the SETP says that Transportes Bastidas runs four routes. Only 16 is known by number. The other routes are shown under Consorcio Ziruma, so up to three of them can have the wrong company.

## shapes.csv, patterns.csv, stops.csv

1. `sources/vias/` has the points of each route in order. `sources/landmarks.csv` and `sources/depots.csv` give the coordinates of places.
2. `scripts/build_shapes.py` finds the way between the points on the roads of OpenStreetMap (`raw/osm/`), with one-way streets.
3. `scripts/build_stops.py` puts stops on the line: stops of OpenStreetMap and Moovit within 30 metres, and an estimated stop about every 400 metres in between.
4. `scripts/make_tables.py` adds the travel times and cleans the stop names.

Repeat with `python scripts/build_shapes.py && python scripts/build_stops.py && python scripts/make_tables.py`.

`source` in `stops.csv`: *osm*, *moovit* (`sources/moovit_stops.csv`, positions only), *terminal* or *estimated*. Stops lie on the middle of the road. The same stop is used in both directions.

Travel time depends on the type of road (15 to 30 km/h) plus 15 seconds per stop. This gives 15 to 19 km/h.

## Rights

- Roads and part of the stops and names: © OpenStreetMap contributors, [ODbL](https://www.openstreetmap.org/copyright).
- The lines of routes 14, 15 and 17 and the positions of the *moovit* stops come from a Moovit export. No permission or licence for reuse was found.
