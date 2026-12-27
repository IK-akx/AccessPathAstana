### ADR-03. Confirmed reports are a layer over the graph

**Status:** proposed, supported by the proof of concept, 27 December 2026.

**Context.** A confirmed barrier must change new routes (FR-11). It must survive a new OSM import, and the decision must be reversible (FR-12).

| Option | For | Against |
|---|---|---|
| A. Change the edge row in the database | Simple to read | The original value is lost. A new import removes the closure |
| B. Check reports during each search | Always current | Every request depends on the database. One request may mix old and new data |
| **C. Closures as a layer in the snapshot (chosen)** | Imported data stay unchanged. One request uses one version. The snapshot ID shows which data were used | A short delay between the decision and the new snapshot |

**Decision.** Option C. The database view `active_closure` lists edges closed by confirmed or stale impassable reports, and the snapshot reads this view.

**Consequences.** Loading a snapshot after each decision is enough for a pilot with few reports. A closure is matched by a stable edge ID, so closures without a match must be shown to the maintainer.
