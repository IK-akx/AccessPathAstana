# 5. Proof of concept

## 5.1 Why this part

The riskiest part is **safe routing with incomplete data**. If it fails, a user may be sent to steps or a high kerb, and no other function matters. It combines the highest risk (R-01) with the main technical question (R-05).

The proof of concept answers three questions:

1. Do routes stay inside the limits when data are missing?
2. Do Dijkstra and A* give the same cost under these rules?
3. Is Python fast enough for 50,000 directed edges?

## 5.2 What was built

A thin path through the whole backend works:

OSM file → import → PostGIS → snapshot in memory → A* → HTTP API → simple map page.

`docker compose up` in the `backend` folder starts it with a **synthetic** test network. The map page is a developer tool, not the mobile app.

The proposed limits below are configuration values for testing. For comparison, openrouteservice uses 6% slope and 0.06 m kerb as wheelchair defaults [R12]. We start with a stricter kerb limit because interviewee P04 reported being stopped by a high kerb.

| Preset | Steps | Kerb, max | Slope, max | Width, min | Must be known in strict mode |
|---|---|---|---|---|---|
| Wheelchair | no | 0.03 m | 6% | 0.9 m | steps, kerb, slope, width, surface |
| Stroller | no | 0.06 m | 10% | 0.7 m | steps, kerb, surface |
| Crutches | yes, with a penalty | 0.15 m | 10% | 0.7 m | steps, slope, surface |
| Older pedestrian | yes, with a penalty | 0.15 m | 10% | 0.6 m | steps, surface |

## 5.3 Demonstration

The test network has four ways between the same two points: a direct one with steps, one with a raised kerb, one with missing data and a long one that is fully described.

| Request (wheelchair) | Result | Distance | Unknown share |
|---|---|---|---|
| Distance only, no limits | goes over the steps | 230 m | not used |
| Strict | long, fully described way | 576 m | 0% |
| Exploratory | way with missing data, with warnings | 292 m | 100% |
| Strict, after a closure on the long way | no route: DATA_INSUFFICIENT | none | none |

![Figure 7. Strict mode: the longer way without unknown data](../../diagrams/pa2/poc_strict.png)

![Figure 8. After a closure: no suitable route, and the limits are not relaxed](../../diagrams/pa2/poc_closed.png)

## 5.4 Tests and first measurements

All **91 automated test cases** pass (pytest, Python 3.13, PostgreSQL 16.4, PostGIS 3.4). Five of them need the test database and are skipped if it is not started.

| Test ID | What is checked now | What is still missing |
|---|---|---|
| T01, T02 | presets, edited limits, error codes for bad points | mobile screens, snapping to an edge |
| T03, T22 | each limit at its border and just beyond it, for four presets | real pilot data |
| T04, T05, T06 | both modes, unknown share, two reasons for "no route" | text on the screen |
| T11, T12 | pending, confirmed, stale, resolved and rejected reports from the database to the route | API for moderators |
| T13 | wrong and missing tags, rejected ways, sign of the slope | real OSM extract, field audit |
| T19 | 50 random graphs × 4 presets × 2 modes: Dijkstra, A* and a separate Bellman-Ford check give the same cost | evaluation pairs |
| T21 | duplicate report key | photo checks |

First performance measurement (synthetic grid with 12,544 nodes and 49,728 directed edges, seed 42, computer with 4 CPU cores):

| Measure | Dijkstra | A* | Limit |
|---|---|---|---|
| Expanded vertices, median | 5,586 | 1,570 | none |
| One search, median / p95 | 37.8 / 93.0 ms | 12.5 / 48.9 ms | none |
| HTTP, 10 clients, 200 requests, median / p95 | 565 / 1,106 ms | 358 / 702 ms | p95 ≤ 2,000 ms |

**Limits of this result.** The graph is synthetic and the computer is not the 2-vCPU test server. The client and the server ran on the same machine. The numbers show that the approach is feasible, not that NFR-01 is accepted.

## 5.5 What we learned

- **One kerb is not enough.** The first version of the import marked a crossing as known when only one of its two kerbs was described. We changed the model, and now the crossing stays unknown until both sides are recorded.
- **The penalty for unknown data is too weak.** With the first weights, exploratory mode prefers a 292 m way with 100% unknown data to a 576 m way that is fully known. The weights must be tuned (PB-21).
- **Two kinds of "no route" are needed.** "The way is blocked" and "we do not know" require different actions from the user and from the team.
- **Known gaps:** points are attached to the nearest node, not to the nearest edge; a "raised" kerb without a height is assumed to be 0.15 m; the report API, sign-in, catalogue and mobile app are not built.

## 5.6 Not done yet: real pilot data

The import has only been run on the synthetic file and on small test files. We tried to download the pilot area from the public Overpass server on 27 December 2026, but the connection was closed each time. Therefore this report makes no claim about how complete OSM data are in Astana. The real import and its missing-data report are the first task of sprint 1 (PB-01), because they decide which corridors need a field audit.
