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

## Nog te doen (`todo` in de via-bestanden)
Recorridos internos in wijken zonder punt in OSM: Timayui, Taganga (Santropel), Andrea Carolina, Altos de Bahía Concha,
Gaira (SM107), Líbano 2000/Santa Cruz-circuit, Nacho Vives, Santa Fe/Tayrona, Los Nogales, Villas del Palmar (retorno),
Av. Tamaca/Rodadero Sur, El Manantial, La Rosalía, 8 de Febrero/Las Malvinas/Pamplonita, Bavaria/Mamatoco,
Ciudad Equidad manzana 10, Av. de los Estudiantes, Alfonso López/Bastidas (SM105), glorieta vía alterna (SM116).
Op te lossen met Photon (eigen server) of handmatige punten.
