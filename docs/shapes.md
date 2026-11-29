# Shapes (29 nov 2026)

OSM heeft in Santa Marta **geen enkele busroute-relatie**. De shapes worden daarom zelf gerouteerd:

1. `data/vias/SM1xx.txt` – via-punten per route, met de hand overgenomen uit de officiële trajecttekst
   (`raw/web/itinerarios.json`) en gecontroleerd tegen de routekaart (`raw/web/Ruta-1xx-scaled.jpg`).
   Syntax staat in `scripts/build_shapes.py`.
2. `data/landmarks.csv` – vaste punten (terminals, glorietas, wijken, POI's) met bron; `data/zones.csv` – hints voor
   kruispunten (Rodadero/Gaira hebben een eigen calle/carrera-nummering).
3. `scripts/build_shapes.py` routeert via-punt na via-punt over het OSM-wegennet (`scripts/roadnet.py`, eenrichtingsverkeer
   en rotondes gerespecteerd; geen externe router nodig) → `data/shapes.geojson` (één rondrit per route) en
   `data/shapes_report.csv` (lengte, via-punten, todo's, omwegen).

## Aannames
- **Terminal de Transferencia Mamatoco** (La Bolivariana, tussen Calle 29/Av. del Libertador en de Troncal): positie geschat, ingang aan Calle 29.
- **Terminal de La Lucha**: geschat bij de Rotonda de La Lucha (Av. del Ferrocarril).
- Glorieta de la Piragua = Rotonda José Benito Barrios; Glorieta del Buenavista = rotonde bij de Quinta de San Pedro.
- Waar tekst en kaart verschillen, volgt de shape de kaart: SM105 (rondrit Bastidas–centro, niet via Mamatoco),
  SM108 (geen retorno bij het nieuwe stadion), SM117 (niet via El Yucal), SM118 (zuidpunt Don Jaca), SM119 (eindigt in Mamatoco, niet Gaira).
- Kruispunten uit de tekst die in OSM niet bestaan (andere nummering) zijn vervangen door een punt op de genoemde straat.

## Photon (29 nov 2026)
`scripts/geocode_places.py` (Action *Geocode places with Photon*, `PHOTON_URL`) zoekt de plekken uit `data/geocode_queries.csv`
op → `raw/geocode/photon.json`. Overgenomen in `data/landmarks.csv` (bron `photon:`): Zazué (retorno SM118, La Paz),
Villas del Palmar (retorno SM114/SM120), Bavaria, Villas de Santa Cruz, Parque de Santa Cruz, El Parque, Los Nogales,
Sociedad Portuaria, Alfonso López, Av. Tamaca = Carrera 2 (Rodadero). La Bolivariana bevestigt de geschatte positie van de terminal Mamatoco.
Niet gevonden: Timayui, La Rosalía, Andrea Carolina, Las Malvinas, Pamplonita, 8 de Febrero, Villa del Carmen, Nacho Vives,
Punta Arrecha, Altos de Bahía Concha, Santa Fe, Tayrona, Los Fundadores, El Manantial, Terminal Mamatoco zelf.

## Nog te doen (`todo` in de via-bestanden)
Recorridos internos zonder punt in OSM of Photon: Timayui (SM102, SM109), Santropel/Taganga (SM102), Andrea Carolina (SM106, SM108),
Altos de Bahía Concha (SM107), Gaira intern (SM107), Av. de los Estudiantes (SM107, SM117), Nacho Vives (SM111),
Santa Fe/Tayrona (SM112, SM113), Calle 38/Carrera 14/Calle 33/Carrera 18 (SM112), Bastidas Diagonal 9/Carrera 35 (SM105),
El Manantial (SM118), La Rosalía (SM121), 8 de Febrero/Las Malvinas/Pamplonita (SM122), Ciudad Equidad manzana 10 (SM104, SM119),
glorieta vía alterna (SM116), Carrera 24F (SM115), retorno nuevo estadio (SM108, weggelaten).
Hiervoor zijn handmatige punten nodig (lokale kennis of de routekaarten).
