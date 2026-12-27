# 4. Standards and applicability

This is a mapping, not an audit, and we do not claim conformity. Clause numbers and titles were checked in the public previews of both standards [S1, S2], not in the full paid text.

## 4.1 ISO/IEC/IEEE 29148:2018, requirements

| Clause | Topic | How it is used here |
|---|---|---|
| 5.2.5 | Characteristics of individual requirements | Each requirement describes one capability and has a measurable criterion. FR-18 was split from FR-08 for this reason |
| 5.2.6 | Characteristics of a set of requirements | The set was checked against the MVP. This check found the missing catalogue requirements |
| 5.2.7 | Requirement language | "Shall" is used for functions. Words such as "fast" and "convenient" are replaced by numbers |
| 5.2.8 | Requirements attributes | ID, priority, source and test in Section 1.2; owner through the backlog |
| 6.3 | Stakeholder needs | Sources P01–P04 and the supervisor's comment |
| 6.6 | Requirements management | IDs are never reused. Changes since PA1 are listed in Section 1.1 |
| 8.5, 9.6 | SRS outline and content | Section 1 is a shortened form of the example outline |

## 4.2 ISO/IEC/IEEE 42010:2022, architecture description

| Clause | Topic | How it is used here |
|---|---|---|
| 6.2, 6.4 | Stakeholders and concerns | See the table below |
| 6.6, 6.7 | Viewpoints and views | C4 levels 1 to 3, data view, behaviour views |
| 6.9 | Correspondences | The traceability table links requirements, components and data |
| 6.10 | Decisions and rationale | ADR-01 to ADR-04 |

| Stakeholder | Concern | View that answers it | Requirements |
|---|---|---|---|
| Pedestrian | Can I trust this route? | Figure 5, ADR-02 | FR-03 to FR-06 |
| Contributor | What happens to my report and data? | Figure 6, ADR-04 | FR-08, FR-18, NFR-09 |
| Moderator | Who decided what, and why? | Figures 4 and 6 | FR-10 to FR-12 |
| Data maintainer | Does a new import destroy field work? | Figure 4, ADR-03 | FR-13 |
| Development team | What can be built and tested separately? | Figures 2 and 3 | NFR-04, NFR-07 |
| Supervisor | Is the scope realistic and the data reliable? | Figure 2, Section 6 | all Must items |

## 4.3 National requirements of Kazakhstan

This list was prepared from public sources. **It has not yet been agreed with the supervisor.** The review is task PB-06.

| Document | Why it matters | Effect on the project | State |
|---|---|---|---|
| Law No. 94-V of 21 May 2013 on personal data, amended in 2026 [N1, N2] | Accounts, e-mail, photos | Consent, minimum data, storage in Kazakhstan: NFR-05, NFR-09, ADR-04 | Applies if real users sign up. Read through legal overviews, the original text still has to be checked |
| Digital Code, in force since 12 July 2026 [N3] | Right to ask for deletion of personal data | Account deletion in NFR-09 | Same as above |
| SP RK 3.06-101-2012, access for people with limited mobility [N4] | National design values for paths and ramps | Reference for kerb, slope and width limits | The full text needs a login, so no numbers are quoted. Get it through the university |
| Social Code and Construction Code [N5] | Owners must make public places accessible | Background for the catalogue. AccessPath does not certify places | Information only |

**Finding.** The Ministry of Labour and Social Protection already has an accessibility map of public places with four states, including "no information" [N6]. We did not list it in PA1. It rates places, not walking routes, so the gap defined in PA1 remains. It can be a comparison source for our catalogue if its terms of use allow this.
