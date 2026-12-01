# Identity Sources & Identity Profiles

![Identity Profile mockup](../../identity-profile-mockup.svg)
*Simulated UI — illustrative mockup, not a live tenant screenshot.*

## Sources

| Source | Type | Role |
|---|---|---|
| HRMS | Authoritative | System of record for identity attributes and employment status |
| Active Directory | Non-authoritative | Target for provisioning; also a correlation target for existing accounts |
| Downstream SaaS app | Non-authoritative | Target for SCIM-based provisioning (ERP / ticketing-style app) |

Only the HRMS is authoritative — it is the sole source allowed to create and update identity attributes. All other sources are aggregated for account correlation and provisioning, not identity truth.

## Identity profile: attribute mapping

The identity profile maps raw HRMS source fields to normalized identity attributes used everywhere else in ISC (access model evaluation, lifecycle state rules, workflow conditions):

| Identity attribute | Source field | Notes |
|---|---|---|
| employeeId | `EmployeeID` | Correlation key |
| firstName / lastName | `FirstName` / `LastName` | |
| email | `WorkEmail` | |
| department | `Department` | Drives Mover re-evaluation |
| jobTitle | `JobTitle` | Drives birthright role assignment |
| managerEmployeeId | `ManagerID` | Used for approval routing |
| employeeType | `EmployeeType` | Employee / Contractor / Non-employee |
| hireDate / terminationDate | `HireDate` / `TerminationDate` | Drive Prehire → Active and Active → Terminated transitions |
| employmentStatus | `EmploymentStatus` | Drives the lifecycle state attribute directly |

**Example mapped identity** (same cast as the [Okta](https://github.com/aaronagyapong/OKTA-IAM-Portfolio) and [Entra](https://github.com/aaronagyapong/Entra-ID-Portfolio) labs — see the lab [README](../README.md#cast)):

| employeeId | firstName | lastName | department | jobTitle |
|---|---|---|---|---|
| E-10492 | Jason | Stewart | IT | IT Engineer |

## Correlation

Accounts discovered in non-authoritative sources (AD, the SaaS app) are correlated back to an identity using `employeeId` where the target system stores it (e.g. an AD `employeeID` attribute), falling back to normalized email match where it doesn't. Accounts that fail to correlate are flagged as **uncorrelated/orphaned** (see `04-deprovisioning-edge-cases.md`) rather than silently linked on a weaker match.

## Attribute transforms

A few identity attributes are derived rather than copied directly:

- `displayName` — concatenation transform of first/last name
- `samAccountName` — first initial + last name, with a numeric suffix rule for collisions
- `lifecycleState` — not a transform on a single field; it's evaluated by the lifecycle state engine from `employmentStatus` + `hireDate` + `terminationDate` together (see `03-lifecycle-states-and-provisioning.md`)
