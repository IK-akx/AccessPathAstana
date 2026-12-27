### ADR-04. Server with personal data in Kazakhstan

**Status:** proposed, needs the supervisor's opinion, 27 December 2026.

**Context.** Reports need an account, and photos can show people. Law No. 94-V requires databases with personal data to be kept in Kazakhstan [N1].

| Option | For | Against |
|---|---|---|
| A. Foreign cloud with a free plan | No cost, fast start | Conflicts with the storage rule if real users sign up |
| **B. One virtual server in Kazakhstan (chosen for the pilot)** | Fits the rule. One Docker Compose file for all parts | Monthly cost. We must do updates and backups ourselves |
| C. No accounts at all | No personal data in accounts | Reports cannot be limited or shown to their author (FR-18) |

**Decision.** Option B from sprint 5. Until then the system runs on local computers with test accounts only. The account stores only an e-mail address, a password hash and a role.

**Consequences.** Hosting cost is a financial risk (R-10). Consent and deletion become requirement NFR-09.
