# AccessPath Astana

Working title for a diploma project at Astana IT University. Supervisor: Islam Omirzak.

## Problem and users
We plan mobility-aware outdoor pedestrian routes for wheelchair users, people with child strollers, crutch users and older pedestrians. The prototype will explain known barriers and missing data rather than treating all walking paths as equally suitable.

## Expected outcome and scope
An Astana pilot bounded by Turar Ryskulov Street, Orynbor Street, Kabanbay Batyr Avenue and Mangilik El Avenue. The street boundaries are agreed; the GeoJSON polygon and network coverage still need verification. Four configurable profiles, Dijkstra/A*, moderated barrier reports, map and basic foreground guidance are planned. Indoor routing, citywide coverage and automatic live condition monitoring are outside scope.

## Team
- Iskander Kustayev: graph, algorithms and evaluation.
- Alua Sagyndyk: backend, geodata and deployment.
- Altynay Bolatova: mobile app, UX and cross-platform testing.
- All: user research, analysis, integration and thesis.

## Current status
27 December 2026, PA2: requirements, architecture, risk register and plan are in `docs/pa2/`. A backend proof of concept finds routes on a synthetic network (`backend/`). The mobile app, report API, catalogue and field dataset do not exist yet. The October package is kept under the tag `pre-defense-1`.

## Proposed technologies
Flutter and flutter_map; Python/FastAPI with an internal routing package; PostgreSQL/PostGIS; REST/OpenAPI; Docker Compose. See docs/05_technology_comparison.md for alternatives.

## Documentation
- [PA2: requirements](docs/pa2/01_srs.md), [risks](docs/pa2/02_risk_register.md), [architecture](docs/pa2/03_architecture.md), [standards](docs/pa2/04_standards.md), [proof of concept](docs/pa2/05_proof_of_concept.md), [plan](docs/pa2/06_plan.md)
- [Decision records](docs/pa2/adr), [backlog](management/pa2/backlog.csv), [risk data](management/pa2/risks.csv)
- [AI log](docs/ai-log.md)
- [Complete report](Diploma_report(1).pdf)
- [Proposal](docs/01_project_proposal.md)
- [Requirements](docs/06_requirements_specification.md)
- [Architecture](docs/07_architecture_and_diagrams.md)
- [Evaluation](docs/09_verification_and_evaluation_plan.md)
- [References](docs/references.md)
- [Requirement traceability](management/traceability.md)
- [User interviews and decisions](management/user_interviews.md)
- Diagrams: editable SVG and Mermaid/PlantUML with PNG exports in diagrams/.
- Prototype: editable PDF and PNG sheets in prototype/.
- Tasks: management/youtrack_tasks.csv. Proposed IDs must be mapped to actual YouTrack IDs.

## Project links
GitHub/GitLab URL: https://github.com/IK-akx/AccessPathAstana

YouTrack URL: https://accesspath-astana.youtrack.cloud/projects/AP

Supervisor review record: management/supervisor_review.md.

## Viewing and running
Open report.md in a Markdown viewer; open PNG/SVG files to inspect diagrams and mockups. To run and test the backend, see [backend/README.md](backend/README.md).

## Contribution workflow
Create a task with owner, outcome, criteria and deadline. Work in an ID-named branch and link commits/PRs. Another team member reviews before merge into main. Record real progressive changes under individual accounts. Do not backdate work or invent review history. Tag the exact first submission pre-defense-1 when ready and keep submitted tags fixed.
