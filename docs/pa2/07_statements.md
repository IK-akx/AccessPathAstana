# 7. AI Use Statement, prior work and references

## 7.1 AI Use Statement

| Tool | Purpose | Affected work |
|---|---|---|
| Claude | Drafting this report from the Charter, PA1 and the October package | Text and tables of Sections 1–7 |
| Claude | Writing the proof of concept and its tests, running them and the benchmark | All files in `backend/` |
| Claude | Drawing diagrams from text descriptions | `diagrams/pa2/` |
| Claude | First proposal of estimates, risk probabilities, costs and profile limits | Sections 1.4, 2, 5.2 and 6.2 |
| Claude | Search for standards and national documents | Section 4 |

AI is not cited as a source. The tool received only the anonymised interview summaries, no raw notes and no passwords. The key prompts are in `docs/ai-log.md`.

All three team members have read this report and the code, checked the estimates of their own tasks and can explain them.

## 7.2 Prior work and work done in this course

| Before the course (tag pre-defense-1) | New in PA2 |
|---|---|
| Short statements FR-01 to FR-15 and NFR-01 to NFR-08, test IDs T01–T23 | Measurable criteria for all, five new requirements, tests T24–T28, traceability to backlog |
| Context, use case and component diagrams, list of entities, API outline | C4 levels 1–3, full database schema, route sequence, report states, four ADRs |
| Risk list, development milestones by period | Probability, cost and expected value for 15 risks, 35 estimated tasks, five sprints |
| No code | Working backend path with 91 automated test cases |

**Individual contributions to PA2**

All three members took part in planning, discussion and review of PA2. The four user interviews (P01–P04, 17–22 October 2026) were conducted by the team before the course. PA2 uses their findings as a source of requirements.

| Member | Contribution |
|---|---|
| Iskander Kustayev | Responsible for requirements and routing. Reviewed the SRS and traceability, routing module, profile limits, ADR-01, ADR-02, benchmark results and evaluation protocol. Checked own backlog estimates. Published the PA2 package (PR IK-akx/AccessPathAstana#18). |
| Alua Sagyndyk | Responsible for backend and geodata. Reviewed the database schema, OSM import, route API, Docker setup, container and data diagrams, ADR-03 and ADR-04. Checked own backlog estimates and data, field and hosting risks. |
| Altynay Bolatova | Responsible for mobile application and UX. Reviewed the user-facing requirements (presets, guidance, report form, catalogue, accessibility), route and report diagrams and the demo scenarios. Checked own backlog estimates and mobile and usability risks. |

## 7.3 External code, data and licences

| Resource | Version | Licence |
|---|---|---|
| FastAPI | 0.169.0 | MIT |
| Uvicorn | 0.58.0 | BSD-3-Clause |
| psycopg | 3.3.11 | LGPL-3.0 |
| pytest / HTTPX (tests only) | 9.2.0 / 0.29.0 | MIT / BSD-3-Clause |
| PostgreSQL / PostGIS | 16 / 3.4 | PostgreSQL License / GPL-2.0-or-later |
| Mermaid (diagrams only) | 11 | MIT |
| OpenStreetMap data | not used yet | ODbL |

No passwords are stored in the repository. The test network `demo.osm` is synthetic and made for this project.

## 7.4 References

Numbers R1–R25 are the same as in the PA1 report. Those used here:

[R1] Majic, I., Gegenleithner, T., & Scholz, J. (2026). OpenStreetMap Suitability Analysis for Wheelchair Routing. AGILE GIScience Series, 7, 12. <https://doi.org/10.5194/agile-giss-7-12-2026>

[R3] Darvishy, A., Hutter, H.-P., & Mosimann, R. (2022). Towards personalized accessible routing for people with mobility impairments. Computers Helping People with Special Needs, 215–220. <https://doi.org/10.1007/978-3-031-08648-9_25>

[R5] Labbé, D., et al. (2023). Multiple-Stakeholder Perspectives on Accessibility Data and the Use of Socio-Technical Tools to Improve Sidewalk Accessibility. Disabilities, 3, 621–638. <https://doi.org/10.3390/disabilities3040040>

[R7] Li, C., et al. (2025). Accessibility for Whom? Perceptions of Mobility Barriers Across Disability Groups and Implications for Designing Personalized Maps. Proceedings of CHI 2025. <https://doi.org/10.1145/3706598.3713421>

[R8] Saha, M., et al. (2019). Project Sidewalk: A Web-based Crowdsourcing Tool for Collecting Sidewalk Accessibility Data at Scale. Proceedings of CHI 2019, Paper 62. <https://doi.org/10.1145/3290605.3300292>

[R12] openrouteservice. Routing options. <https://giscience.github.io/openrouteservice/api-reference/endpoints/directions/routing-options>

[R14] OpenStreetMap contributors. Key kerb. <https://wiki.openstreetmap.org/wiki/Key:kerb>

New in PA2, checked on 27 December 2026:

[S1] ISO/IEC/IEEE 29148:2018. Requirements engineering (public preview). <https://cdn.standards.iteh.ai/samples/72089/62bb2ea1ef8b4f33a80d984f826267c1/ISO-IEC-IEEE-29148-2018.pdf>

[S2] ISO/IEC/IEEE 42010:2022. Architecture description (public preview). <https://cdn.standards.iteh.ai/samples/74393/fc7b7f103d8446a4b87a3261e31370d3/ISO-IEC-IEEE-42010-2022.pdf>

[N1] UpperSetup. Personal data and localisation in Kazakhstan in 2026 (overview of Law No. 94-V). <https://uppersetup.com/ru/blog/personal-data-and-localisation-in-kazakhstan-in-2026-law-no>

[N2] EY Kazakhstan. (2026). Personal Data Protection Rules Updated. <https://www.ey.com/en_kz/technical/tax-alerts/2026/07/personal-data-protection-rules-updated-kazakhstan-2026>

[N3] Gov.kz. (2026). The Digital Code has come into force (in Russian). <https://www.gov.kz/memleket/entities/maidd/press/news/details/1257769?lang=ru>

[N4] SP RK 3.06-101-2012. Design of buildings and structures accessible to people with limited mobility. <https://prg.kz/document/?doc_id=39387280>

[N5] Gov.kz. (2026). Changes in the law on accessibility of public places (in Russian). <https://www.gov.kz/memleket/entities/enbek-zko/press/news/details/1235179?lang=ru>

[N6] Gov.kz. (2026). Accessibility of social infrastructure and the Accessibility Map (in Russian). <https://www.gov.kz/memleket/entities/enbek-sko/press/news/details/1247481?lang=ru>
