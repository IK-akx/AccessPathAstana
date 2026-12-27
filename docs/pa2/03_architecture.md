# 3. Architecture and design

The package from October contained a simple context, use case and component diagram. The diagrams below replace the context and component diagrams. The container view, data model, route sequence and report states are new. Solid green boxes already work in the proof of concept. Dashed boxes are planned.

## 3.1 System context (C4 level 1)

![Figure 1. System context](../../diagrams/pa2/c4_1_context.png)

## 3.2 Containers (C4 level 2)

![Figure 2. Containers and their state on 27 December 2026](../../diagrams/pa2/c4_2_containers.png)

The backend is one process with clear modules. Routing reads only from memory, so a slow database does not slow down a route request.

## 3.3 Components of the API and routing process (C4 level 3)

![Figure 3. Components](../../diagrams/pa2/c4_3_components.png)

The routing module does not know about HTTP or the database. It can therefore be tested alone and reused in the evaluation scripts.

## 3.4 Data design

![Figure 4. Data model](../../diagrams/pa2/data_model.png)

The full schema is in `backend/db/schema.sql` and was run on PostgreSQL 16 with PostGIS 3.4. The diagram leaves out some columns and two supporting tables, `pilot_area` and `mobility_profile`. Main rules:

- **Unknown is stored as NULL**, never as zero. For kerbs there is also a flag, because a crossing can have one known kerb and one that nobody described.
- **Imported and observed data are separate.** `edge` comes from OSM and `observation` from the field audit. A new import does not erase field work.
- **Edge IDs are stable.** They use the OSM way number, segment and direction, so a confirmed closure still applies after a new import. If an OSM editor splits a way, the ID changes, so each import must list closures that no longer match (part of PB-10).
- **The database protects important rules.** An observer cannot verify their own observation. A decision needs a reason. A photo cannot be saved before its EXIF data are removed.
- The catalogue uses `place` for the location and `observation` for steps, ramp and lift, so it follows the same rules for source and date.

## 3.5 Behaviour

![Figure 5. Route request](../../diagrams/pa2/sequence_route.png)

![Figure 6. States of a barrier report](../../diagrams/pa2/state_report.png)

## 3.6 Interfaces

| Endpoint | Who | Result | State |
|---|---|---|---|
| GET /v1/profiles | anyone | presets with limits, weights and required attributes | PoC |
| POST /v1/routes | anyone | 200 GeoJSON line with explanation; 409 NO_ROUTE or DATA_INSUFFICIENT; 422 OUTSIDE_PILOT or NO_CONNECTED_EDGE | PoC |
| GET /v1/barriers?bbox= | anyone | public barrier details without the author | Sprint 2 |
| GET /v1/places?bbox=&category= | anyone | published places | Sprint 2 |
| GET /v1/places/{id} | anyone | entrance attributes with source, date and status | Sprint 2 |
| POST /v1/reports | contributor | 201 with ID and pending status; the same idempotency key returns the first report | Sprint 2 |
| GET /v1/reports/mine | contributor | own reports with status and reason | Sprint 2 |
| PATCH /v1/moderation/reports/{id} | moderator | new status; 409 if another moderator was faster | Sprint 2 |

The import runs as a command on the server, not as the web endpoint outlined in October. This removes one privileged entry point. FastAPI generates the OpenAPI description at `/docs` for the endpoints that exist.

## 3.7 Architecture decisions

The full records are in `docs/pa2/adr/`.

- [ADR-01. Own routing module with the graph in memory](adr/ADR-01-routing-engine.md)
- [ADR-02. Unknown data are a separate state, not a default value](adr/ADR-02-unknown-data.md)
- [ADR-03. Confirmed reports are a layer over the graph](adr/ADR-03-report-effects.md)
- [ADR-04. Server with personal data in Kazakhstan](adr/ADR-04-hosting.md)
