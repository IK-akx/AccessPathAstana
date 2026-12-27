### ADR-01. Own routing module with the graph in memory

**Status:** proposed, supported by the proof of concept, 27 December 2026.

**Context.** The project must compare Dijkstra and A* on the same graph (O4) and must explain why an edge was excluded (FR-05, FR-06). The pilot area is small.

| Option | For | Against |
|---|---|---|
| **A. Python module, graph in memory (chosen)** | Full control over limits, unknown data and explanations. Easy to test. The same code is used in the evaluation | We must prove correctness and speed ourselves. Python uses one core per process |
| B. pgRouting in PostGIS | Ready Dijkstra and A* close to the data | Rules move into SQL. Harder to count excluded edges and to test without a database |
| C. openrouteservice | Mature wheelchair profile with slope and kerb limits [R12] | A separate Java service. We found no strict mode for unknown data in its options page. Our algorithm comparison would lose its meaning |

**Decision.** Option A, with A* as the default and Dijkstra as a check.

**Evidence.** On a synthetic grid with 49,728 directed edges, A* gave the same cost as Dijkstra in all 40 requests and expanded 1,570 vertices against 5,586 (median).

**Consequences.** After each import or confirmed report a new snapshot must be loaded. If p95 on the real server is over 1.5 s, we first add a second worker process and only then reconsider option B.
