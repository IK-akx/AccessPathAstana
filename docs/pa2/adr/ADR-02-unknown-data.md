### ADR-02. Unknown data are a separate state, not a default value

**Status:** proposed, supported by the proof of concept, 27 December 2026.

**Context.** Many kerb, slope and width values are probably missing in OSM. Interviewees P02 and P04 asked to see unknown conditions. The supervisor asked us to put data reliability first.

| Option | For | Against |
|---|---|---|
| A. Assume that missing means accessible | Almost always finds a route | Can send a wheelchair user to a high kerb. Hides the problem |
| B. Assume that missing means blocked | Safe | Often no route, and the user does not learn why |
| **C. Three states and two modes (chosen)** | Strict mode is safe. Exploratory mode is a conscious choice with warnings | More code and more text on the screen |

**Decision.** Option C. "Not applicable" is also separated from "unknown": an ordinary sidewalk without kerb tags does not need a kerb value, but a crossing does. A known violation is never allowed, even in exploratory mode.

**Consequences.** Strict mode may often return DATA_INSUFFICIENT until the field audit fills the gaps. We accept this and report the no-route rate next to other results. A sidewalk with a kerb that nobody tagged can still look fine, so the field audit must also look for untagged kerbs.
