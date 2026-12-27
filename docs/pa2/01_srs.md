# 1. Software requirements specification

## 1.1 Purpose and scope

AccessPath Astana finds pedestrian routes that respect explicit mobility limits inside one pilot area of Astana. It tells the user which data are missing instead of hiding gaps. The scope, stakeholders and MVP are those agreed in the Project Charter. This section turns them into requirements that can be tested.

**What is new since PA1.** Requirements FR-01 to FR-15 and NFR-01 to NFR-08 existed as short statements before the course. In PA2 each one has a measurable acceptance criterion with a given state, an action and an expected result. Five requirements are new:

| New ID | Why it was added |
|---|---|
| FR-16, FR-17 | The supervisor asked for an accessible-location catalogue. PA1 promised it (SC11) but had no requirement for it |
| FR-18 | Interviewees P01 and P04 wanted to know what happened to their report. It was hidden inside FR-08 |
| NFR-09 | Kazakhstan's rules on personal data affect where the server and photos are stored |
| NFR-10 | The OpenStreetMap licence requires attribution |

As a result, success criterion SC4 changes from 14 to 17 Must functional requirements: FR-01 to FR-14 and FR-16 to FR-18.

**Terms.** A *hard limit* is a value the route must never break. A *required attribute* is one that must be known for a preset in strict mode. *Unknown* means that nobody has recorded a value. It never means "accessible".

## 1.2 Functional requirements

Priority: **Must** is needed for the final prototype, **Should** is done only if all Must items pass.

| ID | Priority | The system shall | Acceptance criterion | Source | Test |
|---|---|---|---|---|---|
| FR-01 | Must | offer four presets whose limits the user can edit | Given a preset, when the user changes the kerb limit to 0.05 m, then the request contains 0.05 and the stored preset does not change | R7, P01–P04 | T01 |
| FR-02 | Must | let the user choose origin and destination without GPS | Given GPS is denied, two map taps produce a request. A point outside the pilot area returns OUTSIDE_PILOT, and a point over 60 m from a path returns NO_CONNECTED_EDGE | P03 | T02 |
| FR-03 | Must | return only routes inside the hard limits | For all four presets, 0 returned edges break a known limit in all fixtures | R1, R3 | T03 |
| FR-04 | Must | treat unknown data explicitly | Strict mode returns 0 edges with an unknown required attribute. Exploratory mode works only after the user selects it and lists every unknown attribute type | P02, P04 | T04 |
| FR-05 | Must | explain the route | Every result has distance, unknown-length share, warnings, limits version and snapshot ID | P01, P04 | T05 |
| FR-06 | Must | say clearly when there is no suitable route | A blocked fixture returns NO_ROUTE. A fixture where only missing data block the way returns DATA_INSUFFICIENT. Limits are never relaxed | P04 | T06 |
| FR-07 | Must | guide the user with foreground GPS and text | On a replayed trace the instruction changes within 5 s after the turn point. If accuracy is worse than 25 m, a warning appears. The route is rebuilt only after a tap | P03 | T07 |
| FR-08 | Must | accept a barrier report | A report with type, point and observation time is saved as pending within 3 s on Wi-Fi, with or without a photo | R8, P01 | T08 |
| FR-09 | Must | keep browsing open and reporting signed-in | Routing works without an account. A report without sign-in returns 401 | P03 | T09 |
| FR-10 | Must | let only moderators decide on reports | A contributor gets 403. Each decision stores the actor, time, old and new status and a non-empty reason | R5, R8 | T10 |
| FR-11 | Must | use confirmed reports in new routes | After an impassable report is confirmed, the next route avoids the edge and has a new snapshot ID. A pending report changes nothing | O5 | T11 |
| FR-12 | Must | keep old closures until they are rechecked | A stale closure still blocks the edge. Only a moderator can resolve it | P04 | T12 |
| FR-13 | Must | import map data and report gaps | An import creates a new version, lists rejected ways and gives the unknown share for each attribute | R1, R3 | T13 |
| FR-14 | Must | show barrier details | The card shows source, status, observation date and check date, or "unknown". It never shows who reported it | R5, P04 | T14 |
| FR-15 | Should | use verified external lifts | A lift with unknown status is excluded in strict mode | P03 | T15 |
| FR-16 | Must | show a catalogue of places in the pilot area | The list and map show the same published places. Filtering by category returns only that category | Supervisor, SC11 | T24 |
| FR-17 | Must | show entrance data for a place | Steps, ramp and lift are each shown as yes, no or unknown, with source, date and status. The card states that the path to the place may differ | Supervisor, P01, P04 | T25 |
| FR-18 | Must | show contributors the status of their own reports | A contributor sees all own reports with the current status and the reason, and gets 404 for a report of another person | P01, P04 | T26 |

## 1.3 Non-functional requirements

All are **Must**.

| ID | Quality | Measurable target | Test |
|---|---|---|---|
| NFR-01 | Performance | Route API p95 ≤ 2 s with up to 50,000 directed edges, 10 clients at once and a 2-vCPU, 4 GB server | T16 |
| NFR-02 | Accessible interface | Touch targets ≥ 48 px, text contrast ≥ 4.5:1, core tasks work at 200% text size, status is never shown by colour alone | T17 |
| NFR-03 | Platforms | Core tasks pass on one Android device and one iOS device or simulator. Denied GPS, denied camera and no network each show a way to continue | T18 |
| NFR-04 | Reproducibility | A repeated run with the same snapshot, profile and seed gives the same cost within 1e-6 × max(1, cost) | T19 |
| NFR-05 | Security | 100% of moderator actions without the role are rejected. Deployed traffic uses HTTPS. No location history is stored | T20 |
| NFR-06 | Upload safety | Only valid JPEG and PNG up to 5 MB are accepted, EXIF is removed, and a repeated idempotency key creates no second report | T21 |
| NFR-07 | Test quality | Every hard limit has a passing and a failing fixture. All Must acceptance tests pass before release | T22 |
| NFR-08 | Recovery | Database and photos are restored from a backup, all photo links work, and the recovery time is recorded | T23 |
| NFR-09 | Personal data | Accounts and photos are stored on a server in Kazakhstan. The user gives consent before sign-up and can have the account deleted | T27 |
| NFR-10 | Licences | "© OpenStreetMap contributors" is visible on every map screen and present in every route response | T28 |

## 1.4 Prioritised backlog

The rows are in priority order. The order follows risk and dependencies: data and routing first, then the user workflow, then evaluation. O / M / P are optimistic, likely and pessimistic hours. The expected value is (O + 4M + P) / 6. The file `management/pa2/backlog.csv` is the source for the YouTrack tasks.

| ID | Task | Owner | Sprint | Priority | Requirements | O / M / P, h | Expected, h |
|---|---|---|---|---|---|---|---|
| PB-01 | Import a dated OSM extract of the pilot area and publish the missing-data report | Alua | 1 | Must | FR-13 | 3 / 5 / 9 | 5.3 |
| PB-02 | Check pilot polygon corners and choose audit corridors with a field form | Alua | 1 | Must | FR-13 | 3 / 4 / 7 | 4.3 |
| PB-03 | Run route API and PostGIS with pilot data and expose errors in OpenAPI | Alua | 1 | Must | FR-02, FR-05, FR-06 | 3 / 5 / 8 | 5.2 |
| PB-04 | Snap origin and destination to the nearest edge and split it | Iskander | 1 | Must | FR-02 | 4 / 6 / 10 | 6.3 |
| PB-05 | Produce text instructions from the route edges | Iskander | 1 | Must | FR-05, FR-07 | 3 / 5 / 8 | 5.2 |
| PB-06 | Check proposed profile limits with P01-P04 and the supervisor | Iskander | 1 | Must | FR-01, FR-03 | 2 / 3 / 5 | 3.2 |
| PB-07 | Flutter project with Android build and pilot map | Altynay | 1 | Must | FR-02, NFR-03, NFR-10 | 5 / 8 / 13 | 8.3 |
| PB-08 | Preset and route result screens with strict and exploratory and no-route states | Altynay | 1 | Must | FR-01, FR-04, FR-05, FR-06 | 5 / 7 / 11 | 7.3 |
| PB-09 | Sign-in and three roles | Iskander | 2 | Must | FR-09, NFR-05, NFR-09 | 3 / 5 / 9 | 5.3 |
| PB-10 | Refresh the route snapshot after a moderator decision | Iskander | 2 | Must | FR-11, FR-12 | 3 / 4 / 7 | 4.3 |
| PB-11 | Catalogue API for places and entrance attributes | Iskander | 2 | Must | FR-16, FR-17 | 3 / 5 / 8 | 5.2 |
| PB-12 | Report API with photo check and EXIF removal and idempotency | Alua | 2 | Must | FR-08, FR-18, NFR-06 | 5 / 7 / 12 | 7.5 |
| PB-13 | Moderation API and simple moderator page with audit log | Alua | 2 | Must | FR-10, FR-12 | 5 / 7 / 12 | 7.5 |
| PB-14 | Report form and list of own reports | Altynay | 2 | Must | FR-08, FR-18 | 4 / 6 / 10 | 6.3 |
| PB-15 | Foreground GPS guidance | Altynay | 2 | Must | FR-07 | 4 / 6 / 10 | 6.3 |
| PB-16 | Barrier card and catalogue list on the map | Altynay | 2 | Must | FR-14, FR-16, FR-17 | 3 / 4 / 7 | 4.3 |
| PB-17 | Field audit of chosen corridors and places | Alua | 3 | Must | FR-13, FR-17 | 6 / 9 / 14 | 9.3 |
| PB-18 | Independent recheck of an audit subset | Altynay | 3 | Must | FR-13 | 3 / 4 / 6 | 4.2 |
| PB-19 | Access control and upload tests in CI | Alua | 3 | Must | NFR-05, NFR-06, NFR-07 | 2 / 4 / 7 | 4.2 |
| PB-20 | Evaluation harness with baseline and origin-destination pairs | Iskander | 3 | Must | NFR-04 | 5 / 8 / 13 | 8.3 |
| PB-21 | Tune weights on tuning pairs and freeze profiles | Iskander | 3 | Must | FR-01, FR-04 | 2 / 3 / 5 | 3.2 |
| PB-22 | Large text and screen reader and touch target checks and fixes | Altynay | 3 | Must | NFR-02 | 3 / 5 / 9 | 5.3 |
| PB-23 | Run the core tasks on iOS | Altynay | 3 | Must | NFR-03 | 3 / 5 / 10 | 5.5 |
| PB-24 | Run the frozen evaluation and external comparison | Iskander | 4 | Must | NFR-04 | 5 / 7 / 11 | 7.3 |
| PB-25 | Load test on a declared 2-vCPU server and backup restore | Alua | 4 | Must | NFR-01, NFR-08 | 4 / 6 / 10 | 6.3 |
| PB-26 | Formative usability test with 5-8 volunteers | Altynay | 4 | Must | NFR-02 | 5 / 7 / 11 | 7.3 |
| PB-27 | Fix routing defects | Iskander | 4 | Must | NFR-07 | 3 / 5 / 9 | 5.3 |
| PB-28 | Fix backend defects | Alua | 4 | Must | NFR-07 | 3 / 5 / 9 | 5.3 |
| PB-29 | Fix mobile defects | Altynay | 4 | Must | NFR-07 | 3 / 5 / 9 | 5.3 |
| PB-30 | Deploy on a server in Kazakhstan with HTTPS | Alua | 5 | Must | NFR-05, NFR-09 | 4 / 6 / 11 | 6.5 |
| PB-31 | Release run of all acceptance tests on two platforms | Altynay | 5 | Must | NFR-03, NFR-07 | 4 / 6 / 10 | 6.3 |
| PB-32 | Verified external lift connectors | Iskander | 5 | Should | FR-15 | 3 / 5 / 9 | 5.3 |
| PB-33 | Model and evaluation chapters and defence | Iskander | 5 | Must | thesis | 14 / 18 / 26 | 18.7 |
| PB-34 | Data and architecture chapters and defence | Alua | 5 | Must | thesis | 14 / 18 / 26 | 18.7 |
| PB-35 | Interface chapter and defence | Altynay | 5 | Must | thesis | 14 / 18 / 26 | 18.7 |

**Definition of done.** The acceptance test passes, another team member has reviewed the pull request, the YouTrack task links to it, and the documentation is updated.

**Future ideas, not planned:** voice guidance, benches, handrail data, help button, automatically expiring injury profile.

## 1.5 Traceability from requirement to test

"PoC" means that automated tests already exist for the part named in brackets. "Planned" means that no test exists yet. No requirement is claimed as fully accepted at this stage, because acceptance needs the mobile app and pilot data.

| Requirement | Component | Data | Backlog | Test | State on 27 Dec 2026 |
|---|---|---|---|---|---|
| FR-01 | profiles.py, app | mobility_profile | PB-06, PB-08, PB-21 | T01 | PoC (limits and API) |
| FR-02 | api.py, graph.py, app | pilot_area, node | PB-03, PB-04, PB-07 | T02 | PoC (error codes, nearest node) |
| FR-03 | routing.py | edge | PB-06, PB-27 | T03 | PoC (fixtures) |
| FR-04 | routing.py, app | edge | PB-08, PB-21 | T04 | PoC (both modes) |
| FR-05 | api.py, app | graph_import | PB-03, PB-05, PB-08 | T05 | PoC (response fields) |
| FR-06 | api.py, app | edge | PB-03, PB-08 | T06 | PoC (both error codes) |
| FR-07 | app | none | PB-05, PB-15 | T07 | Planned |
| FR-08 | report service, app | barrier_report, photo | PB-12, PB-14 | T08 | Planned |
| FR-09 | access control | app_user | PB-09 | T09 | Planned |
| FR-10 | moderation | moderation_action | PB-13 | T10 | Planned |
| FR-11 | store.py, routing.py | active_closure | PB-10 | T11 | PoC (database to route) |
| FR-12 | store.py, moderation | active_closure | PB-10, PB-13 | T12 | PoC (status rules) |
| FR-13 | osm_import.py | graph_import, observation | PB-01, PB-02, PB-17, PB-18 | T13 | PoC (synthetic file) |
| FR-14 | app | barrier_report | PB-16 | T14 | Planned |
| FR-15 | routing.py | observation | PB-32 | T15 | Planned |
| FR-16 | catalogue service, app | place | PB-11, PB-16 | T24 | Planned |
| FR-17 | catalogue service, app | place, observation | PB-11, PB-16, PB-17 | T25 | Planned |
| FR-18 | report service, app | barrier_report | PB-12, PB-14 | T26 | Planned |
| NFR-01 | API process | none | PB-25 | T16 | First measurement, not on the target server |
| NFR-02 | app | none | PB-22, PB-26 | T17 | Planned |
| NFR-03 | app | none | PB-07, PB-23, PB-31 | T18 | Planned |
| NFR-04 | benchmark.py | graph_import | PB-20, PB-24 | T19 | PoC (same cost, seed) |
| NFR-05 | access control | app_user | PB-09, PB-19, PB-30 | T20 | Planned |
| NFR-06 | report service | photo, barrier_report | PB-12, PB-19 | T21 | PoC (duplicate key only) |
| NFR-07 | tests | all | PB-19, PB-27 to PB-29, PB-31 | T22 | PoC (all routing limits) |
| NFR-08 | database, photo volume | all | PB-25 | T23 | Planned |
| NFR-09 | hosting, access control | app_user, photo | PB-09, PB-30 | T27 | Planned |
| NFR-10 | api.py, app | none | PB-07 | T28 | PoC (API response) |
