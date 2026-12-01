# Access Governance & Certification — Identity Security Cloud

## Overview

This project covers the governance layer that sits on top of the
[`lifecycle-and-provisioning/`](../lifecycle-and-provisioning) project:
how a role catalog gets validated over time, how someone requests access
they don't already have, how a conflicting combination of access gets
caught before (and after) it's granted, and how access gets periodically
re-reviewed once it's in place.

Like the rest of this repo, it's design-first — see the main
[README](../README.md) for why there's no live ISC tenant behind it. The
topic areas (role mining, access request/approval, Separation of Duties
policy, certification campaigns) are standard SailPoint ISC governance
concepts; the content, worked examples, and artifacts here are original,
written from scratch for this portfolio.

## Scope

- [`design/01-role-catalog-and-mining.md`](./design/01-role-catalog-and-mining.md) — validating the existing role catalog against actual access patterns
- [`design/02-access-request-and-approval.md`](./design/02-access-request-and-approval.md) — requestable catalog, approval chains, time-boxed grants
- [`design/03-separation-of-duties-policy.md`](./design/03-separation-of-duties-policy.md) — the `FIN-ADMIN-001` SoD policy and how it's enforced
- [`design/04-certification-campaigns.md`](./design/04-certification-campaigns.md) — scheduled and triggered access reviews
- [`artifacts/`](./artifacts) — the above modeled as JSON (request flow, policy, campaign)
- [`scripts/sod_policy_check.py`](./scripts/sod_policy_check.py) — a runnable, dependency-free evaluator for the SoD policy (`python3 scripts/sod_policy_check.py --demo`)

## Cast

Same identities as the rest of this repo and the
[OKTA-IAM-Portfolio](https://github.com/aaronagyapong/OKTA-IAM-Portfolio) labs:

| Identity | Employee ID | Role in this project |
|---|---|---|
| Jason Stewart | E-10492 | Requests a time-boxed admin role — clean SoD check |
| John Peterson | E-20156 | Role-mining baseline; certifies his post-transfer access; the SoD policy's one real-conflict case |
| Michael Fowler | E-30788 | Already holds the scoped admin role — compliant because he doesn't also hold Finance access |

## Try it

```bash
python3 scripts/sod_policy_check.py --demo
```

```
[pass   ] Jason Stewart (E-10492)
          access: ['AD - IT Administrators & Developers']
          -> conflicting combination not present

[BLOCKED] John Peterson (E-20156) + hypothetical admin-role grant
          access: ['AD - Finance and Accounting', 'Help Desk Administrator (scoped: Finance and Accounting)']
          -> holds both 'AD - Finance and Accounting' and 'Help Desk Administrator (scoped: Finance and Accounting)'

[pass   ] Michael Fowler (E-30788)
          access: ['AD - Administrators and User', 'Help Desk Administrator (scoped: Finance and Accounting)']
          -> conflicting combination not present
```

## Simulated screens

**Access Request & Approval**
![Access Request approval mockup](./access-request-approval-mockup.svg)

**Certification Campaign**
![Certification campaign mockup](./certification-campaign-mockup.svg)

*Simulated UI — illustrative mockups, not live tenant screenshots.*
