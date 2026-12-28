# Santa Marta — GTFS-Realtime research

Date: 2026-12-28. **Decision: official app and fleet-system plans identified;
no confirmed live passenger feed.** The current TPC route network and the
planned SETP network must remain separate.

## 1. Official app and platform

| Item | Evidence |
| --- | --- |
| App name | **Muévete SMR** |
| Responsible organizations | SETP Santa Marta S.A.S. and EXTECH S.A.S. |
| App evidence | [EXTECH privacy policy](https://extech.com.co/politica-privacidad/), effective 2023-12-01; describes an app account, routing and other services. [Dec 30 2023 report](https://diariolalibertad.com/2023/12/30/santa-marta-revoluciona-su-transporte-publico-alcaldesa-johnson-presenta-avances-del-setp/) confirms its name in connection with QR payment. |
| Public download | No verified current Google Play/App Store listing, APK or package ID located; no relevant Library title match. |
| Frontend / API | No official working public app endpoint, live ETA sample or public vehicle position source found. |
| Technical provider | EXTECH was established to implement technology, fleet control, customer information and fare collection ([Decreto 555/2023, p. 4–5](https://www.santamarta.gov.co/sites/default/files/dec_555_de_29_dic_2023.pdf#page=4)). |

Direct HTTP requests to the EXTECH homepage and policy both returned 503;
the app policy was available in the indexed web result. This means we can
identify the app, not verify its current operation. No domain guessing, account
creation, private platform queries, wallet/payment or personal data handling.
The 2023 [report describing the planned passenger app](https://hoydiariodelmagdalena.com.co/archivos/882863/el-setp-esta-proximo-a-iniciar-operaciones/)
specifies route planning and expected bus arrival times. No assurance those
features were deployed or remain available in December 2026.

The [2020–2023 SETP management report, p. 152](https://setpsantamarta.gov.co/wp-content/uploads/INFORME-DE-GESTION-SETP-2020-2023.pdf#page=152)
identifies contract LP-SETPSM-01-2023 and Unión Temporal Recaudo TPC Santa Marta
as the fleet/fare/passenger technology contractor.
[ALDESARROLLO](https://aldesarrollo.gov.co/contrato-337/) documents its involvement.
The [2021 management report, p. 34](https://setpsantamarta.gov.co/wp-content/uploads/INFORME-DE-GESTION-RENDICION-DE-CUENTAS-2021.pdf#page=34)
specifies that the SETP should retain ownership of operation-generated data.
The privacy policy also attributes the Muévete SMR database to SETP. Neither
statement creates an open-data license. The 2023 contract/installation and QR
refresh cadence are not evidence of live service updates or a public API.

## 2. Fleet installation vs. actual operation

[Official bulletin 0607, 28 October 2024 (posted 29 October)](https://setpsantamarta.gov.co/2024/10/29/bol-no-0607-establecidas-las-tres-primeras-rutas-con-las-que-empezara-a-operar-el-setp/)
reports:

- Three preoperational routes, 03 and 11 (Consorcio Ziruma, 58 vehicles), and
  16 (Transportes Bastidas, 28 vehicles), total 86.
- 509 total planned vehicles, **477 described as operational/readied**, and
  **433 with all technology installed** (349 Ziruma, 84 Bastidas).
- The first phase concerns 24 existing TPC routes; 22 new routes are conditional
  on full operation of centralized fare collection.

The previous Dutch research note conflated the 477 ready vehicles with live
tracking. Correct interpretation: 433 was the installation count at that date;
neither is a December 2026 measurement of live-feed vehicles.

Current deployment evidence prevents assuming the system is live:

- [Official SETP communiqué 0100, 20 April 2026](https://setpsantamarta.gov.co/2026/04/20/comunicado-a-la-opinion-publica-no-0100-de-2026/)
  acknowledges implementation deficiencies in the fare and fleet-control
  system and that it is pursuing official operation.
- [Procuraduría announcement, 2026](https://www.procuraduria.gov.co/Pages/procuraduria-indaga-presuntas-irregularidades-contratos-transporte-santa-marta.aspx)
  reports that launch of the contracted fare, control and passenger information
  equipment had not been evidenced as of June 2025. This is a reported finding
  in an ongoing investigation, not a judgment on any party.
- [June 2026 reporting](https://www.opinioncaribe.com/2026/06/24/chatarra-tecnologica-como-21-818-millones-desaparecieron-en-los-buses-de-santa-marta/)
  documents continuing technical difficulties.
- [Official April 2026 electric-bus pilot report](https://setpsantamarta.gov.co/2026/04/27/bol-n1707-administracion-pinedo-culmino-prueba-piloto-de-bus-electrico-y-consolido-la-evaluacion-de-alternativas-de-movilidad/)
  confirms a completed pilot on the airport corridor, not general activation
  of the planned network or realtime feed.

No newer confirmed start of live fleet/passenger technology or of the SM101–122
network was located in this audit. Preserve the existing TPC feed and do not
promote the planned file to production.

## 3. Other public sources tested

| Source | Findings |
| --- | --- |
| [SETP operations/routes](https://setpsantamarta.gov.co/infraestructura-y-operaciones/operaciones/) | HTTP 200; 22 distinct route map/image numbers 101–122, existing planned static material, not proof services run. |
| [SETP official news RSS](https://setpsantamarta.gov.co/feed/) | HTTP 200 RSS, 10 items; latest published item in the response: 2026-04-27 20:02:15 UTC. General institutional news, no fresh structured service disruption feed. |
| [RutaGo public frontend](https://rutago.netlify.app/) | HTTP 200 HTML shell; application source publicly available. |
| [RutaGo frontend route service](https://github.com/Juan7diaz/RutaGo-Frontend/blob/main/src/services/busroute.js), [backend route handlers](https://github.com/Juan7diaz/RutaGo-Backend/blob/main/src/routes/busroute.routes.ts) and [entity](https://github.com/Juan7diaz/RutaGo-Backend/blob/main/src/entities/Busroute.entities.ts) | Project last updated in 2024. The GET /busroute route is guarded by JWT validation in source; model stores ID, name, active flag and geometry, not observed vehicle positions or ETAs. No backend calls, no authentication bypass, no reuse of route data without provenance. This is a route-catalogue project, not proven realtime. Unrelated RutaGo taxi/delivery apps excluded. |
| [Moovit STU](https://moovitapp.com/index/en/public_transit-lines-Santa_Marta-3120-853984) | City-specific route catalogue exists. [Route 03 Bonda–airport](https://moovitapp.com/index/es-419/transporte_p%C3%BAblico-line-03-Santa_Marta-3120-853984-206631-0) and [reverse](https://moovitapp.com/index/es-419/transporte_p%C3%BAblico-line-03-Santa_Marta-3120-853984-206632-0) expose regular scheduled frequencies and generic realtime language, not an actual timestamped vehicle sample. Directions even differ in published weekend service. [Stop page](https://moovitapp.com/index/es-419/transporte_p%C3%BAblico-Aeropuerto_2_100-Santa_Marta-stop_8959080-3120) labels its table as Monday scheduled times, despite recent update date. No new extraction, no confirmed live feed or reuse rights. |
| Rome2rio | Existing research notes numbered stops and schedule listings; origin and license unverified. No new RT evidence. |
| Consorcio Ziruma / Transportes Bastidas | No independent public passenger app or realtime endpoint confirmed. |
| Ride-hailing, airport transfers and individual taxi apps | Outside fixed-route TPC scope. |

The RSS is a candidate for manually reviewing official operational notices, not
an alert feed. A news article timestamp is not an active period. Existing
[Fiestas del Mar route notices](https://setpsantamarta.gov.co/wp-content/uploads/modificacion-rutas-fiestas-del-mar.pdf)
show that the authority publishes route-specific temporary modifications;
request a structured notice interface rather than automatically reclassifying
general news. Do not publish expired or unverifiable notices.
Sanitized response metadata is in [HTTP evidence](santa-marta-realtime-http-2026-12-28.json).

## 4. Audit of both published GTFS files

[Release v2026.12.23-4](https://github.com/ColombiaTransit/gtfs-santa-marta/releases/tag/v2026.12.23-4)
contains two distinct assets, both downloaded and SHA-256 verified:

| Metric | Current TPC | Planned / research only |
| --- | ---: | ---: |
| Routes | 24 | 22 |
| Agencies | 2 | 1 |
| Stops | 556 | 524 |
| Trips | 144 | 66 |
| Stop times | 8,487 | 4,341 |
| Frequency rows (all exact_times=0) | 240 | 132 |
| Validity start | 2026-12-23 | 2026-12-23 |
| Validity end | 2027-03-22 | 2027-12-31 |
| Route IDs | R01–R25 excluding R05 | SM101–SM122 |
| Asset | gtfs-santa-marta.zip | gtfs-santa-marta-planned.zip |

Current asset SHA-256 b4a39a3df50fae7a1261962f6890a06fd3a073c06d95231f9c26069d6783d07b.
Planned asset SHA-256 4043fc685975867dbe8502ccb933a752ec594fa495101971e74f63d2e9a3466e.
The two have no overlapping route_id values. All planned route descriptions
declare that the route is not yet operating. No orphan trip-to-route or
frequency-to-trip references. See [audit](santa-marta-realtime-audit-2026-12-28.json).

Current feed assigns 21 routes to Ziruma and 3 to Bastidas; official 2024 plan
expects 20/4. The fourth Bastidas route is still unknown (see existing
[data provenance](../data/PROVENANCE.md)). Do not silently force that crosswalk.

The most promising first mappings are **03 -> R03**, **11 -> R11**,
**16 -> R16**, because the 2024 bulletin identifies their respective operators.
This is only a route-level candidate; it does not prove a live feed for these
three routes. Obtain current operational IDs and validate direction, stops,
and start times before mapping. Never map R03 to SM103 by number resemblance,
or use planned IDs until official activation is confirmed. Frequency-based
service (exact_times=0) requires actual instance start_date/start_time and
confirmed direction. Do not calculate fictitious live delays from estimates.

## 5. Readiness / next steps

| GTFS-RT type | Status |
| --- | --- |
| VehiclePositions | Historical equipment and test-phase evidence; no live observation sample |
| TripUpdates | Intended in passenger app; no ETA with timestamp verified |
| ServiceAlerts | General official RSS/temporary notices are a lead, not a structured live feed |
| Static enhancement | Existing published current and research-only networks already separate |

1. Contact SETP and EXTECH for current status of Muévete SMR, package and official
   download, operational fleet interface, and permission/licensing for
   publishing anonymized public-transport data.
2. Ask whether TPC routes 03/11/16 have a current independent GPS export during
   the transition, and request operator ID/direction/stop crosswalk, particularly
   the missing fourth Bastidas route.
3. Ask the authority about official alert publications, effective validity
   and affected routes with machine-readable format.
4. Only after an authorized active feed is established, validate freshness,
   timestamps, route matching and real trip instances. No synthetic feeds,
   private-account access, production polling or generator/release modifications.
5. [Draft Spanish request](solicitud-gtfs-rt-santa-marta.md) prepared, not sent.

Offline reproducibility (Python standard library):

```sh
python3 research/tools/audit_santa_marta_realtime.py gtfs-santa-marta.zip gtfs-santa-marta-planned.zip
SM_CURRENT_ZIP=gtfs-santa-marta.zip SM_PLANNED_ZIP=gtfs-santa-marta-planned.zip python3 -m unittest discover -s research/tools -p test_santa_marta_realtime.py -v
```

All five audit tests passed locally.
