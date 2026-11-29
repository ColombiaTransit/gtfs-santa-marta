# GTFS (29 nov 2026)

`scripts/build_gtfs.py` → `gtfs/*.txt` en `gtfs.zip`. Action **Build feed** bouwt shapes, haltes en GTFS opnieuw, valideert
(MobilityData 7.1.0) en commit; start ook vanzelf bij een push naar via-punten, landmarks of de build-scripts.

**Dit is het geplande net SM101–SM122** (zie `docs/onderzoek.md`): de routes die het SETP na de huidige TPC-routes 01–25 wil
invoeren. Alles behalve de trajecten is geschat.

## Aannames
- **Ritten:** per route één rondrit (de lus uit de trajecttekst), via `frequencies.txt` (`exact_times=0`).
- **Dagtypes:** LAB (ma–vr), SAB, DOM; Colombiaanse feestdagen (python `holidays`) rijden DOM.
- **Bedrijfstijden en frequenties** (naar het huidige net: 04:00/05:00–20:30, 5–15 min):
  - LAB: 05:00–09:00 elke 8 min, 09:00–16:00 elke 12, 16:00–19:30 elke 8, 19:30–20:30 elke 15;
  - SAB: 05:00–20:30 elke 12; DOM: 06:00–20:00 elke 15.
- **Rijtijden:** per wegdeel naar OSM-wegtype (trunk 30, primary 24, secondary 20, tertiary 18, residential 15 km/h …) + 15 s per halte.
  Gemiddeld ~17 km/h; rondritten van 14 min (SM122) tot 2 u 44 (SM103).
- **Tarief (fares v2):** één netwerk `setp` (`route_networks.txt`), contant, 2.950 COP (Decreto Distrital 237/2026, buseta zonder airco).
  Het airco-tarief (3.050) is niet gemodelleerd: niet bekend welke voertuigen/routes.
- **Haltes:** zie `docs/haltes.md` (508 haltes, grotendeels geschat).
- Geldig vanaf de bouwdatum t/m 31-12-2027.

## Validatie
Geen fouten. Enige waarschuwing kan `trip_coverage_not_active_for_next7_days` zijn op een zondag (alleen DOM actief).
