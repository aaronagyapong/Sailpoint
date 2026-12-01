# Lifecycle States & Provisioning Rules

![Lifecycle States mockup](../../lifecycle-states-mockup.svg)
*Simulated UI — illustrative mockup, not a live tenant screenshot.*

## States

| State | Meaning | Account effect |
|---|---|---|
| Prehire | Hired but start date not yet reached | No accounts provisioned yet |
| Active | Currently employed and working | Accounts enabled, birthright access assigned |
| Leave of Absence (LOA) | Temporarily not working, still employed | Accounts disabled, access retained (not removed) |
| Terminated | Employment ended | Accounts disabled immediately, deleted after retention window |
| Rehire-pending | Previously terminated identity being reactivated | Historical identity reactivated rather than a new one created |

State is computed from `employmentStatus`, `hireDate`, and `terminationDate` together — not read directly off a single HR field — so a bad or late HR update (e.g. a termination date in the past with status still "Active") can be caught by a validation rule rather than silently trusted.

## Provisioning rules by transition

| Transition | Trigger | Provisioning action | Worked example |
|---|---|---|---|
| Joiner: Prehire → Active | `hireDate` reached | Enable/create accounts, assign birthright access profiles, run Joiner workflow | **Jason Stewart** (E-10492) hired into IT — gets AD "IT Administrators & Developers" the day `hireDate` is reached |
| Mover: Active → Active (attribute change) | `department` or `jobTitle` changed | Re-evaluate role assignment, diff against current access, provision additions, schedule removals | **John Peterson** (E-20156) transfers Engineering → Finance and Accounting — gains the Finance and Accounting access profile, loses Engineering-Apps |
| Leaver (temporary): Active → LOA | `employmentStatus` = LOA | Disable accounts, do **not** remove access profiles | Identity on leave keeps its access profile assignments disabled, not revoked, pending return |
| Return: LOA → Active | `employmentStatus` = Active again | Re-enable accounts, re-validate access is still appropriate | — |
| Leaver (permanent): Active/LOA → Terminated | `terminationDate` reached | Disable accounts immediately, remove non-retained access, schedule deletion | **Michael Fowler** (E-30788) leaves Administrators and User — scoped Help Desk Administrator rights are revoked immediately, account deleted after 30 days |
| Rehire: Terminated → Active | New `hireDate` on same `employeeId` | Reactivate historical identity, re-run Joiner logic against *current* job/department (not the old one) | If Jason Stewart were rehired into Finance and Accounting instead of IT, provisioning follows the *new* department, not his original IT access |

## Why Mover is the trickiest rule

A Joiner only ever adds access, and a standard Leaver only ever removes it — but a Mover has to do both at once, correctly, in the right order (grant new access before or alongside removing old access, not after a gap that breaks the person's ability to do their job). The Mover workflow is written to compute the full target-state access set first, then diff it against current access, rather than processing "remove old role" and "add new role" as two independent, uncoordinated events.
