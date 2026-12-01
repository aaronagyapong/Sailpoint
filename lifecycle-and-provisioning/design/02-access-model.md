# Access Model

![Access Profiles mockup](../../access-profiles-mockup.svg)
*Simulated UI — illustrative mockup, not a live tenant screenshot.*

## Layering

```
Entitlement  →  Access Profile  →  Role
(raw system       (bundle of            (bundle of access
 permission)       entitlements          profiles across
                   for one source)       systems, aligned
                                          to a business
                                          function)
```

- **Entitlements** are the raw, discovered permissions in a source (an AD security group, a SaaS app permission).
- **Access profiles** bundle entitlements *within a single source* into something that represents one coherent piece of access — e.g. "AD — IT Administrators & Developers" bundles the AD group membership an IT engineer needs.
- **Roles** bundle access profiles *across sources* into something that represents a job function — e.g. an "IT Engineer" role bundles the AD access profile below with whatever ticketing/remote-support app access the job also needs.

## Example role composition

Reusing the same groups as the [Okta Group Access Management lab](https://github.com/aaronagyapong/OKTA-IAM-Portfolio/blob/main/Group%20Access%20Management%20-Okta.md), so the same business-aligned groups show up as ISC access profiles here instead of Okta groups:

| Role | Example identity | Access profiles included |
|---|---|---|
| IT Engineer | Jason Stewart (E-10492, department: IT) | AD — IT Administrators & Developers · Workflow Automation Tool — Standard |
| Finance & Accounting Analyst | John Peterson (E-20156, department: Finance and Accounting) | AD — Finance and Accounting · ERP App — Analyst |
| IAM Administrator (scoped) | Michael Fowler (E-30788, department: Administrators and User) | AD — Administrators and User · Help Desk Administrator (scoped to Finance and Accounting) |

## Birthright vs. requestable

- **Birthright access profiles** are auto-assigned the moment an identity's `jobTitle`/`department` maps to them (no request needed) — this is what the Joiner workflow grants on day one.
- **Requestable access profiles** sit outside the birthright set and require an access request + approval (typically manager, sometimes a secondary app owner for sensitive entitlements — e.g. Michael Fowler's scoped Help Desk Administrator rights over Finance and Accounting are requestable, not birthright, mirroring how that same admin-role delegation was deliberately scoped rather than org-wide in the Okta lab).

## Role assignment is derived, not static

A role assignment isn't a one-time grant — it's continuously re-evaluated against `department` and `jobTitle`. A Mover event (department/title change) causes ISC to recompute which roles an identity should hold and diff that against what they currently have, which is what the Mover workflow in `05-workflow-automation.md` acts on.

## Note on role mining

In a real implementation, the roles above wouldn't be designed from a blank page — they'd come out of role mining against actual entitlement usage data (grouping identities with near-identical access into a candidate role, then validating with the business owner). This design assumes that mining has already happened and uses illustrative, already-defined roles as the starting point.
