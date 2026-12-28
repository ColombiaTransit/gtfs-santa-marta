# Onderzoek SETP Santa Marta (9 nov 2026, bijgewerkt 23 dec 2026)

## Aanvulling 23 dec 2026
- **Route 22:** straatlijst en kaart op een affiche van het STU (sep 2016): San Jorge – Cra 16 – Cra 19 – Ciudadela – Unimagdalena – Cootransmag – La Lucha – Troncal – Mamatoco – Cisne – Ciudad Equidad.
- Een andere kaart met de titel "Ruta 22 (Carrera 19 – La U)" (wedstrijd Unión Magdalena – Tigres) toont een heel ander traject, via het centrum, Bastidas en de Retorno de Banasán. Dat past bij de beschrijving van route 06 in het persbericht. Waarschijnlijk een verkeerde titel; niet gebruikt voor 22.
- Het STU zette in dec 2016 al zijn routes op Facebook (https://x.com/STU_SantaMarta/status/811256627449970693). Alle 25 kaartjes (straten per richting, frequentie, rondrit, voertuigen, km) zijn gelezen; cijfers in `stu_cards_2016.csv`. Het album "Mapa de Rutas STU" heeft ook 25 kaarten; daarvan zijn 01, 02, 06, 08, 09, 10, 12, 13, 18, 19, 20, 21, 23, 24 en 25 bekeken. De straatlijsten van 2019 en 2020 zijn nieuwer en gaan voor als ze verschillen: 06 keert in 2016 bij Bureche, 13 rijdt in 2016 in Líbano door Santa Cruz, 19 begint in 2016 bij Cootransmag, 18 rijdt in 2016 door Curinca en keert bij Bureche, 12 rijdt in 2016 ook La Paz in en gaat ruim 2 km voorbij Don Jaca.
- Het nieuwe net SM101–SM122 rijdt nog niet. Geen bericht over een start gevonden; op 10 jun 2026 noemde de gerente het betaalsysteem nog "inoperante".
- **Officiële nummering 01–27** met aantal voertuigen: Informe de Gestión 2019 van het SETP, p. 14 (`current_routes.csv`).
- De lijst van 23 routes uit 2022 staat in dezelfde volgorde als die nummers, zonder 05 en 13. Route 13 staat in een later bericht. Samen 24: het aantal dat het SETP in 2024 noemt.
- Drie losse lijnen uit de oudere feed (03D, TAG, 04A) staan in geen enkele officiële lijst en zijn vervallen.
- Frequenties februari 2024 (SETP, bij een wedstrijd): 07 elke 7 min; 15 en 20 elke 8; 06 en 23 elke 12.
- Bronnen: https://setpsantamarta.gov.co/wp-content/uploads/Informe-de-Gestio%CC%81n-2019.pdf ·
  https://setpsantamarta.gov.co/wp-content/uploads/modificacion-rutas-fiestas-del-mar.pdf (omleidingen per nummer) ·
  https://www.opinioncaribe.com/2024/02/12/garantizan-movilidad-para-aficionados-al-partido-union-magdalena-vs-llaneros-f-c/ ·
  https://santamartaaldia.co/esta-es-la-nueva-ruta-que-tendran-14-buses-del-stu-en-santa-marta/ (route 13) ·
  https://www.santamarta.gov.co/sala-prensa/noticias/alcaldia-y-stu-colocan-disposicion-de-los-samarios-buses-para-el-acceso-al

De tekst hieronder is van november. Sommige bestandsnamen erin bestaan niet meer.


## Systeem
- SETP Santa Marta S.A.S., ente gestor, opgericht bij Decreto Distrital 470 van 10 nov 2009 (SETP aangenomen bij Decreto 471/2009, gewijzigd door Decreto 090/2018). Gerente: Sandra Britto Linero. Kantoor Calle 30 #54A-21, Mamatoco; tel. +57 605 431 7777.
- Geen BRT/busbaan: busetas/busetones in gemengd verkeer.
- Preoperatieve fase vanaf eind okt 2024 (boletín 0607, 29 okt 2024): eerst routes 03 en 11 (Consorcio Ziruma, 58 busetones) en 16 (Transportes Bastidas, 28 busetas/busetones). Plan: alle 24 bestaande TPC-routes (20 Consorcio Ziruma, 4 Transportes Bastidas), daarna 22 nieuwe routes zodra centraal elektronisch betalen 100% werkt. Vlootplan 509 voertuigen, 477 inzetbaar verklaard en 433 met alle technologie geïnstalleerd (349 Ziruma, 84 Bastidas), volgens [boletín 0607 van 28 oktober 2024](https://setpsantamarta.gov.co/2024/10/29/bol-no-0607-establecidas-las-tres-primeras-rutas-con-las-que-empezara-a-operar-el-setp/). Dit is geen bevestiging van een actuele GPS-feed. Zie [Realtime-onderzoek van 28 december 2026](santa-marta-realtime-2026-12-28.md).
- Vóór SETP: STU (Sistema Integrado de Transporte Urbano), bedrijven Rodaturs, Cootransmag, Transportes Bastidas, Transportes Rodamar; 2022: 23 routes, 559 vertrekken/dag, 58 busetones + 396 busetas + 105 microbuses, frequentie meestal 5–7 min.
- Terminals: Terminal de Transferencia Gaira en Terminal de Transferencia + Patio Taller Mamatoco. Overige vertrekpunten: La Lucha, Curval, Timayui, El Manantial.
- Paro armado ACSN 22–25 sep 2026: vervoer stilgelegd; 24 sep herstart vanaf Mamatoco.
- Mei 2026: ediles klagen dat routes naar het zuiden niet worden gereden.

## Routes
Bron: https://setpsantamarta.gov.co/infraestructura-y-operaciones/operaciones/ — per route volledige trajecttekst + kaartafbeelding (`Ruta-101-scaled.jpg` … `Ruta-122-scaled.jpg`). Geen tijden, frequenties, KMZ of haltes. Lijst in `data/routes_setp.csv`.
- Relatie SM-codes ↔ nummers 03/11/16 (2024) nog onduidelijk.
- SM101 (luchthaven): volgens reissites 05:30–20:00, elke 20–30 min, ~45 min (niet officieel).
- Ook op de pagina: Decreto 201/2017 (reposición vehículos), Resolución 0699/2018 (herstructurering Ruta 4 Taganga); pdf-links zijn leeg.

## Tarieven
- 2026: Decreto Distrital 237 (23 jan 2026): 2.950 COP zonder airco, 3.050 met airco. Geen studententarief.
- Historie: 2017 1.600/1.700; 2023 2.300 (Decreto 211/2022).

## Niet gevonden
- GTFS, open data (datos.gov.co), haltes met coördinaten, dienstregeling.
- OSM nog niet gecontroleerd.

## Overige bronnen
- Scriptie Valentina Peralta González (UCC), hfst. 6.4 met SETP-routekaarten.
- Noordelijke zone (Minca, Bonda, Tayrona, Palomino): intermunicipale/rurale diensten, niet in SETP.

## Regelgeving en twee routenetten (onderzoek 29 nov 2026)

**Belangrijk: de SM101–SM122 rijden (nog) niet.** In de praktijk rijden de genummerde TPC-routes 01–25 (met hulproutes zoals 04A).
- Okt 2024 (boletín 0607): het SETP neemt eerst de **24 bestaande TPC-routes** over (20 Consorcio Ziruma, 4 Transportes Bastidas) en
  voegt daarna **22 nieuwe routes** toe zodra het centrale recaudo 100% werkt. Die 22 = vrijwel zeker SM101–SM122 (pagina *Operaciones*).
- Decreto 232/2021 (decreto transicional), art. 9 (gewijzigd door Decreto 055/2022, gaceta 023 van 12 apr 2022): herstructurering naar
  een esquema operativo por rutas volgens een **Anexo Técnico de Rutas**, gefaseerd; integratie met intermunicipaal in de terminals;
  verplicht gebruik van paraderos. Het anexo zelf is niet gevonden. Decreto 055 noemt geen frequenties of routenummers.
- Decreto 232/2021 wijzigt ook Decreto 090/2018 en Decreto 459/2019 (inhoud 459 niet gevonden) en Decreto 342/2021.
- Resolución 0699/2018 (Secretaría de Movilidad): route naar Taganga (proefroute SETP).
- Paraderos: sinds dec 2019 installeert het SETP 1.140 paraderos, waarvan 67 met meubilair (M10).

**Huidige routes (nieuws 2019–2025)**, operators Consorcio Ziruma (Cootransmag, Rodamar, Rodaturs) en Transportes Bastidas:
| Ruta | Naam / traject | Despacho | Bron |
|---|---|---|---|
| 01 | La Rosalía – Rodadero – Gaira (via Ciudad Equidad, Mamatoco, Libertador, Ferrocarril, Calle 22, Cra 4, Ziruma) | Rosalía | alcaldía 2020 |
| 02 | Bonda – 20 de Octubre – 11 de Nov – Libertador – Ferrocarril – Cra 1 – Calle 22 – Cra 8 – Minuto de Dios – Calle 30 – La Lucha – Troncal – Gaira – Rodadero – Calle 12 – Av. Tamacá | El Curval | Fiestas del Mar 2024 |
| 03 | Bonda – 11 de Nov – Ferrocarril – Cra 1 – Calle 22 – Ziruma – Rodadero – Carretera Turística – Aeropuerto; terug via La Paz | El Curval | Fiestas del Mar 2024 |
| 03F | "LA30", start Don Jaca (Moovit) | Don Jaca | Moovit |
| 04 | Cootransmag – Troncal – La Lucha – UCC – Rot. Mamatoco – Libertador – Cra 24 – Calle 22 – Cra 5 – Ferrocarril – Calle 11/Cra 11 – Taganga – San Tropel | Cootransmag | alcaldía feb 2019 |
| 04A | Cootransmag – El Parque – Santa Cruz – Calle 48 – Curinca – rot. de la U – Ciudadela – Calle 30 – Minuto de Dios – Av. del Río – Cra 5 – Ferrocarril – Mercado – Calle 11 – Cra 16 – Vía Alterna – Cra 11 – Taganga | Cootransmag | alcaldía feb 2019 |
| 06 | Minuto – Bastidas (Cootransmag – La Lucha – Concepción – Santa Cruz – Curinca – Minuto de Dios – centro – Libertador – Bastidas/Chimila) | Cootransmag | alcaldía jun 2020 |
| 11 | Bonda – La Paz (El Curval – Bonda – 11 de Nov – Troncal – UCC – Terminal – Villa del Mar – Unimag – Ferrocarril – Cra 1 – Calle 22 – Cra 4 – Batallón – Ziruma – Rodadero – La Paz) | El Curval | alcaldía 2020, 2024 |
| 12 | Líbano – Don Jaca (Parque – Concepción – Andrea Carolina – Terranova – Líbano – UCC – Bolivariana – Buenavista – Libertador – Ferrocarril – Calle 22 – Cra 4 – Ziruma – Rodadero – Carretera Turística – Don Jaca) | Don Jaca | Ziruma feb 2024, Fiestas del Mar |
| 15 | Don Jaca – La 30 – Timayui (Timayui – Garagoa – 11 de Nov – Buenavista – Troncal – Libertador – Ferrocarril – Cra 1 …; verlengd naar Unimag–Gaira) – **elke ~8 min, 05:00–22:30** | Timayui | SETP/Seguimiento 2024–2025 |
| 16 | Cristo Rey – El Yucal (Ciudad Equidad – Yucal – Buenavista – Libertador – Ferrocarril – Cra 1 – Calle 22 – Cra 4 – Ziruma – Rodadero – Carretera Turística – Cristo Rey); Transportes Bastidas, 28 voertuigen | La Rosalía | Fiestas del Mar 2024 |
| 18 | Av. del Río directo Bastidas (verlengd feb 2024: 17 de Dic, Juan 23, Alfonso López, Pescaito, Cra 1, Playa Prado, Av. del Río, Bavaria, Las Malvinas …) | ? | Ziruma feb 2024 |
| 19 | Troncal – Almendro (El Líbano – Parque – Concepción – Terminal – Villa del Mar – Unimag – Ciudadela – centro – Ferrocarril – Juan XXIII – 17 de Dic – Chimila) | El Líbano | alcaldía jun 2020 |
| 22 | Santa Rita – Los Almendros | ? | SETP 2025 |
| 23 | La U – Minuto – Almendro (Cootransmag – La Lucha – Rot. Mamatoco – UCC – Terminal – Unimag – Ciudadela – Minuto de Dios – centro – Chimila) | Cootransmag | alcaldía jun 2020 |
| 25 | Bastidas – Avenida del Río | ? | SETP 2025 |
Overige namen (2022, 23 routes): Rodadero – Gaira; Gaira – Rodadero – Curval; Aeropuerto; Cra 24 – Taganga – UCC; Minuto – Bastidas;
Gaira – Rodadero – Equidad; Rodadero – Gaira – Calle 2; Pantano; La 39 – 11 Noviembre; La U – La Paz; Líbano – Don Jaca; Avenida del …

**Dienstregeling (nieuws):** normaal 04:00–20:30 (laatste vertrek, Semana Santa 2024); Ruta 15 elke ~8 min 05:00–22:30; nachtroutes
naar Unimag 19:00–22:00 elke 12–15 min met 25–29 voertuigen per route; 2022: 559 vertrekken/dag, meestal elke 5–7 min.

**Andere databronnen:** Rome2rio toont "Ruta 04 - Parada 34" e.d. (operator SETP, elke 15 min) → er bestaat ergens een feed met
genummerde paradas (herkomst onbekend). Moovit: "STU" 15 lijnen, 164 haltes (vermoedelijk 2020).

## Rijden de SM-routes? (gericht gezocht, 29 nov 2026)
**Vergelijking SM ↔ genummerde routes:** geen 1-op-1-nummering (SM101 ≠ 01: 01 = La Rosalía – Gaira, SM101 = Gaira – luchthaven – Santa Rita).
Wel herindeling van bestaande trajecten: SM102 ≈ 04 (Taganga, vanaf Mamatoco identiek); SM115 ≈ 19 (Concepción – Unimag – Ciudadela – 17 de Dic – Chimila/Bastidas);
16 (Ciudad Equidad – Cristo Rey) = SM119 + SM116 geknipt bij Gaira/centro; 11 (Curval – La Paz) = SM110 + SM118; SM109 ≈ begin van 15 (Timayui).
SM103 (Gaira – luchthaven – Bonda) dekt grotendeels 03 (Bonda – luchthaven), maar via de Troncal i.p.v. het centrum.

**Bewijs dat ze (nog) niet rijden:**
- SM-routes = strategie *Rutas por el cambio* (scriptie Peralta: "6.4 Rutas … SM101 …"; alcaldía 10 feb 2021: de routes gaan rijden "con la fase final de la implementación del sistema").
- Okt 2024: 22 nieuwe routes pas als het centrale recaudo 100% werkt.
- Recaudo: contract 2023, $19.840 mln betaald, per 30 jun 2025 niet geleverd/in bedrijf (Contraloría; Opinión Caribe 15 jan 2026: SETP "proyecto inconcluso", start verwacht 1e helft 2026).
  10 jun 2026: gerente noemt het systeem "disfuncional, incompleto e inoperante" (Opinión Caribe 24 jun 2026).
- SETP-persberichten feb 2025 gebruiken nummers 04/11/15/16/19/22/25; elektrische proefbus okt 2025–feb 2026 op "Aeropuerto – Bonda" (geen nummer).
- Alleen reisblogs/luchthavensites noemen "SM101" (vermoedelijk overgenomen van de SETP-site; één site zegt "SM101 printed on the front", niet bevestigd).

## Vervoerders en andere databronnen (29 nov 2026)
- **Consorcio Ziruma** (Cootransmag, Rodamar, Rodaturs; ~20 routes): geen website gevonden; communiceert via sociale media
  (feb 2024 verlenging R012 Líbano – Don Jaca en R018 Av. del Río directo Bastidas; mei 2026 retorno van Av. del Fundador naar Carrera 6;
  2024 heractivering Ruta 10 naar het zuiden/María Eugenia; 24 sep 2026 herstart na paro armado met ~100 busetas vanaf Mamatoco).
- **Cootransmag**: www.cootransmag.com (Troncal del Caribe frente Urb. El Parque = despacho Cootransmag); niet bereikbaar voor Claude.
- **Transportes Bastidas S.C.A.** (~4 routes, o.a. 16): geen website gevonden; schortte 22 sep 2026 alle routes op (2 bussen in brand gestoken).
- **Moovit** (agency "STU", 15 lijnen, 164 haltes; vermoedelijk ~2020–2021, crowdsourced): 03 Bonda – Aeropuerto (54 haltes, 05–22 u, elke 10 min),
  03A Bastidas – Cristo Rey, 03B Timayui – Kra19 – Don Jaca, 03C Yucal – Cristo Rey, 03D Bonda – Ocean – Don Jaca, 03F-LA30 Timayui – Don Jaca (67 haltes),
  03G Líbano – Don Jaca, TAG-CDT Taganga – Central de Transporte. Volledige haltevolgordes (namen grotendeels adressen/"Unnamed Road").
  Moovit-data is niet vrij herbruikbaar → alleen ter controle. Vermoedelijk: 03C ≈ 16, 03G ≈ 12, 03B/03F ≈ 15.
- **Rome2rio**: "Ruta 03 – Parada 50 → Parada 60", "Ruta 04 – Parada 34", "lijn 16 Parada 1636 → 1639", operator SETP, elke 15 min. Bron niet vermeld
  (mogelijk een feed van het SETP aan Google/Rome2rio). Contact volgens Rome2rio: solicitudpqr@setpsantamarta.gov.co, +57 605 431 7777.
- **ColombiaInfo/ColombiaGTFS** map "Santa Marta SETP": alleen een readme (links SETP-site en STU-Facebook), geen GTFS.
- Idee: derecho de petición aan het SETP (solicitudpqr@ / operaciones@) om de actuele routes (recorridos, frecuencias, paraderos), het Anexo Técnico
  de Rutas van Decreto 232/2021 en een eventuele GTFS op te vragen; het SETP heeft een vlootvolgsysteem en 1.140 genummerde paraderos.
