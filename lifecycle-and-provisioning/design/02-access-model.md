# Access Model

![Access Profiles mockup](../mockups/access-profiles-mockup.svg)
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

- **Entitlements** are the raw, discovered permissions in a source (an AD security group, an Epic security template, a SaaS app permission).
- **Access profiles** bundle entitlements *within a single source* into something that represents one coherent piece of access — e.g. "Epic — RN Clinical Access" bundles the Epic templates a registered nurse needs.
- **Roles** bundle access profiles *across sources* into something that represents a job function — e.g. a "Registered Nurse" role bundles the Epic clinical access profile, the AD nursing security-group access profile, and the scheduling-app access profile.

## Example role composition

| Role | Access profiles included |
|---|---|
| Registered Nurse | Epic — RN Clinical Access · AD — Nursing Staff Group · Scheduling App — Clinical Staff |
| IT Help Desk Analyst | AD — Help Desk Tier 1 Group · Ticketing App — Analyst · Remote Support Tool — Standard |

## Birthright vs. requestable

- **Birthright access profiles** are auto-assigned the moment an identity's `jobTitle`/`department` maps to them (no request needed) — this is what the Joiner workflow grants on day one.
- **Requestable access profiles** sit outside the birthright set and require an access request + approval (typically manager, sometimes a secondary app owner for sensitive entitlements like elevated Epic templates).

## Role assignment is derived, not static

A role assignment isn't a one-time grant — it's continuously re-evaluated against `department` and `jobTitle`. A Mover event (department/title change) causes ISC to recompute which roles an identity should hold and diff that against what they currently have, which is what the Mover workflow in `05-workflow-automation.md` acts on.

## Note on role mining

In a real implementation, the roles above wouldn't be designed from a blank page — they'd come out of role mining against actual entitlement usage data (grouping identities with near-identical access into a candidate role, then validating with the business owner). This design assumes that mining has already happened and uses illustrative, already-defined roles as the starting point.
