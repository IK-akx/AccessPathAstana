# 2. Risk register

## 2.1 How risks are scored

Probability (P) is an initial estimate for the remaining six weeks. Impact (I) is a scale from 1 (small delay) to 5 (a mandatory result is lost). The cost has two parts: extra hours × 2,500 KZT and extra cash. The team does not pay itself, so the hourly rate is a notional value that lets us compare delay with money. The rate and the cash amounts are planning assumptions. Real quotes are needed before any purchase.

Risks are reviewed at the start of each sprint. The owner watches the warning sign and starts the response.

## 2.2 Register with qualitative score

| ID | Type | Risk | P | I | P × I | Owner |
|---|---|---|---|---|---|---|
| R-01 | Data | Pilot OSM data lack kerb slope and width values so strict mode returns no route | 70% | 5 | 3.50 | Alua |
| R-08 | Field | Snow and ice hide kerbs so January measurements are impossible or unsafe | 60% | 4 | 2.40 | Alua |
| R-02 | Schedule | Mobile app takes longer than planned because Dart is new to the team | 50% | 4 | 2.00 | Altynay |
| R-04 | Quality | Profile limits are wrong for real users | 40% | 4 | 1.60 | Iskander |
| R-07 | Technical | No iOS device or Mac is available for the build | 40% | 4 | 1.60 | Altynay |
| R-03 | Schedule | Sprints fall on New Year holidays and exam period | 50% | 3 | 1.50 | Iskander |
| R-06 | Quality | A wrong or stale confirmed report sends a user to a blocked path | 25% | 5 | 1.25 | Alua |
| R-14 | People | Fewer than five volunteers join the usability test | 40% | 3 | 1.20 | Altynay |
| R-13 | Team | A member is ill or unavailable for a week | 30% | 4 | 1.20 | Iskander |
| R-09 | Legal | Personal data are stored outside Kazakhstan or kept without consent | 20% | 4 | 0.80 | Alua |
| R-11 | Financial | Tile provider limits free use or asks for payment | 25% | 3 | 0.75 | Altynay |
| R-10 | Financial | Hosting costs exceed the plan because of a longer pilot or larger server | 30% | 2 | 0.60 | Alua |
| R-15 | Security | Credentials or photos with personal data leak through the repository | 10% | 5 | 0.50 | Alua |
| R-05 | Technical | Route calculation is too slow on the 2-vCPU server | 15% | 3 | 0.45 | Iskander |
| R-12 | Financial | Tenge weakens and services priced in dollars cost more | 40% | 1 | 0.40 | Iskander |

A score of 2.0 or more is high, 1.0 to 1.99 is medium and below 1.0 is low. Three risks are high: missing data (R-01), winter field work (R-08) and the mobile app (R-02).

## 2.3 Cost impact and response

| ID | Cost if it happens, KZT | P × cost, KZT | Response | Warning sign |
|---|---|---|---|---|
| R-01 | 75,000 | 52,500 | Reduce: audit a few corridors first and report no-route rate openly | Missing-data report shows over 50% unknown on chosen corridors |
| R-08 | 50,000 | 30,000 | Avoid and reduce: measure cleared crossings only; mark the rest unknown; work in pairs | More than 30% of planned features not measurable |
| R-02 | 75,000 | 37,500 | Reduce: Android first and iOS after; fall back to list instead of map for the catalogue | Android build with map not ready by 3 January |
| R-04 | 37,500 | 15,000 | Reduce: users can edit limits; check values with P01-P04 before freezing | Two or more interviewees reject a default |
| R-07 | 85,000 | 34,000 | Transfer: borrow a Mac from the university or rent a cloud Mac for a few days | No confirmed device by 10 January |
| R-03 | 50,000 | 25,000 | Accept with buffer: keep at least 15% of hours free and move Should work out first | Less than 70% of sprint tasks closed |
| R-06 | 30,000 | 7,500 | Reduce: moderator review; stale closures stay closed; show dates and unknown share | A recheck contradicts a confirmed report |
| R-14 | 30,000 | 12,000 | Reduce: start inviting in sprint 2 through interviewees; report the real number | Fewer than three confirmed by 11 January |
| R-13 | 50,000 | 15,000 | Reduce: reviewed pull requests and written run steps so another member can continue | No update for two working days |
| R-09 | 55,000 | 11,000 | Avoid: collect only e-mail; host in Kazakhstan; delete on request | Hosting contract names a foreign data centre |
| R-11 | 45,000 | 11,250 | Reduce: tile address is a setting; keep a second provider; no bulk download | Provider warning or HTTP 403 or 429 |
| R-10 | 45,000 | 13,500 | Reduce: fixed monthly tariff; one server; stop it after the defence | Monthly bill 20% over plan |
| R-15 | 30,000 | 3,000 | Avoid: .env is ignored; photos stay outside git; review every pull request | Secret found in a commit |
| R-05 | 45,000 | 6,750 | Reduce: A* by default; measure early; add a worker process if needed | p95 over 1.5 s in the first server test |
| R-12 | 15,000 | 6,000 | Accept: prefer tenge tariffs and keep a cash reserve | Rate changes by more than 10% |

The financial risks are R-10, R-11 and R-12. Cash is also part of R-05, R-07, R-08, R-09 and R-14.

## 2.4 What the numbers mean for the plan

- The sum of P × cost is **280,000 KZT**. It consists of 84.6 expected extra hours and **68,500 KZT** of expected cash.
- The plan has 243 hours of work and 360 hours of capacity, so 117 hours are free. This covers the 85 expected extra hours.
- We propose a cash reserve of **70,000 KZT**. It is not approved yet. Without it, the team uses a borrowed Mac and a free tile provider, and this has to be agreed before sprint 3.
- The risks are treated as independent in this sum. In reality R-01 and R-08 are linked, because snow makes it harder to fill data gaps. If both happen, the audit area is reduced to one corridor.

**Change after the proof of concept.** R-05 (slow routing) has probability 15%, because the first measurement was well below the limit (Section 5.4). R-01 has the highest score, because the proof of concept shows that strict mode stops working as soon as one required attribute is missing.
