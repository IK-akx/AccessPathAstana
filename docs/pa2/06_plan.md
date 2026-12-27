# 6. Project plan and evaluation protocol

## 6.1 Sprints and milestones

Dates assume that week 4 ends on the PA2 deadline, 27 December 2026. They must be checked against the course calendar.

| Sprint | Dates | Goal | Milestone and proof |
|---|---|---|---|
| 1 (week 5) | 28 Dec – 3 Jan | A real pilot route on an Android phone | **MTR.** Demo of strict, exploratory and no-route results; missing-data report for the pilot area |
| 2 (week 6) | 4 – 10 Jan | Report, moderation, guidance, catalogue | **PA3.** A confirmed report changes the next route |
| 3 (week 7) | 11 – 17 Jan | Field audit, frozen profiles, accessibility and iOS | Audited subset with a second check; profile version 1.0 |
| 4 (week 8) | 18 – 24 Jan | Evaluation, load and usability tests | **PA4.** Raw results and scripts in the repository |
| 5 (weeks 9–10) | 25 Jan – 7 Feb | Deployment, thesis, defence | **ETR.** Release tag, all Must tests, thesis |

Sprint planning is on Monday and the review with a demo is on Sunday. If a sprint goal is at risk by Thursday, the team removes Should work first, then reduces the number of catalogue places and audited corridors. The hard-limit rules and tests are never reduced.

**Critical path:** pilot data (PB-01) → route API with pilot data (PB-03) → mobile route screen (PB-08) → report changes route (PB-10, PB-13) → audit and frozen profiles (PB-17, PB-21) → evaluation (PB-24) → thesis.

## 6.2 Effort and capacity

The estimates use the three-point method from Section 1.4. Capacity is assumed to be 20 hours per person per week. The percentages show how much of this capacity is planned.

| Member | Sprint 1 | Sprint 2 | Sprint 3 | Sprint 4 | Sprint 5 | Total |
|---|---|---|---|---|---|---|
| Iskander | 14.7 (73%) | 14.8 (74%) | 11.5 (57%) | 12.7 (63%) | 24.0 (60%) | 77.7 |
| Alua | 14.8 (74%) | 15.0 (75%) | 13.5 (68%) | 11.7 (58%) | 25.2 (63%) | 80.2 |
| Altynay | 15.7 (78%) | 17.0 (85%) | 15.0 (75%) | 12.7 (63%) | 25.0 (62%) | 85.3 |

The total is **243 hours** of 360 available (68%). The standard deviation is 6.5 hours if tasks are independent, which is optimistic. The remaining 117 hours cover the expected risk effort of 85 hours (Section 2.4). The tightest place is Altynay's sprint 2 at 85%.

## 6.3 Responsibilities

| Member | Responsible for | Reviews |
|---|---|---|
| Iskander Kustayev | Routing, profiles, evaluation. In sprint 2 also sign-in and catalogue API | Backend of Alua |
| Alua Sagyndyk | Map data, database, reports, moderation, deployment | Mobile app of Altynay |
| Altynay Bolatova | Mobile app, accessibility, usability and device tests | Routing of Iskander |

**Change from the Charter.** Sign-in and the catalogue API move from Alua to Iskander, because otherwise Alua's second sprint would exceed 100% of capacity.

## 6.4 Evaluation protocol

The protocol is fixed before the experiments. Any later change is recorded with a date and a reason.

**Question.** Does routing with explicit limits reduce known violations compared with the shortest route, and what does it cost in distance, unavailable routes and computing time?

| Element | Fixed decision |
|---|---|
| Data | One dated OSM import, audited corridors and confirmed reports, frozen as one snapshot ID |
| Pairs | 20–30 origin–destination pairs for evaluation and at least 10 others for tuning. They are chosen before results are seen and include crossings, alternatives and areas with missing data |
| Profiles | Four presets, version 1.0, frozen after tuning in sprint 3 |
| Baseline 1 | Shortest route by distance on the same graph |
| Baseline 2 | Dijkstra against A* on the same graph, profile and pairs |
| Description only | Google Maps and 2GIS for the same pairs on the same day |
| Timing | 5 warm-up runs, then 30 runs for each request in random order; seed, commit and hardware are recorded |
| Second check | Another team member rechecks an audit subset without seeing the suggested route |

| Metric | Definition | Target or hypothesis |
|---|---|---|
| Known violations | Edges in returned routes that break a known limit | 0 for all presets, mandatory |
| Violation rate of the baseline | Share of shortest routes with at least one known violation | Hypothesis: higher than AccessPath |
| Detour ratio | Route length ÷ shortest route length, median and range | Reported, no target |
| Unknown-length share | Length with a missing required attribute ÷ route length | 0 in strict mode; reported in exploratory mode |
| No-route rate | Requests without a route ÷ all requests, by reason | Reported next to the detour ratio |
| Cost equality | Difference between Dijkstra and A* | ≤ 1e-6 × max(1, cost) |
| Speed | Median and p95 of the API and expanded vertices | p95 ≤ 2 s |
| Task success | Core tasks finished without help by 5–8 volunteers | ≥ 80%, reported as counts |

**Rules.** Requests without a route stay in every total. Negative results are reported. With 20–30 pairs we use counts, medians and ranges and make no claims about the whole city.
