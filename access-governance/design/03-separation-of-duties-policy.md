# Separation of Duties (SoD) Policy

## The conflict

Holding standing **operational** access to Finance and Accounting systems
at the same time as **administrative control** over who else gets access
into those same systems is a classic SoD conflict — the same person could
both manipulate financial data and manage the admin boundary that's
supposed to keep that access in check.

**Policy rule — `FIN-ADMIN-001`:**

> An identity must not simultaneously hold `AD - Finance and Accounting`
> **and** `Help Desk Administrator (scoped: Finance and Accounting)`.

## How it's enforced

Two layers, not one:

1. **Preventive** — every access request and every Mover role
   re-evaluation (see `../../lifecycle-and-provisioning/design/05-workflow-automation.md`,
   Workflow 2) runs against the active policy set before provisioning. A
   request that would create the conflicting combination is blocked
   pending a documented risk-acceptance sign-off from IT Security, rather
   than silently granted.
2. **Detective** — certification campaigns (`04-certification-campaigns.md`)
   re-check every identity's current access against the same policy set on
   a schedule, in case access drifted into conflict by some path the
   preventive check didn't see (e.g. a direct AD group change made outside
   SailPoint).

## Worked examples

**Clean — Jason Stewart.** His stretch-assignment request in
`02-access-request-and-approval.md` passes the check: he holds no Finance
and Accounting access, so adding the scoped admin role creates no conflict.

**Blocked (hypothetical) — John Peterson.** Since his Mover transition, John
holds `AD - Finance and Accounting` (see
`../../lifecycle-and-provisioning/design/03-lifecycle-states-and-provisioning.md`).
If he were ever to request or be assigned `Help Desk Administrator (scoped:
Finance and Accounting)`, policy `FIN-ADMIN-001` would flag the combination
and hold it for IT Security + a risk-acceptance sign-off before it could be
provisioned — exactly the case this policy exists to catch, since John is
also the one person in this portfolio whose standing Finance access makes
the combination a genuine conflict rather than a theoretical one.

**Already compliant — Michael Fowler.** Michael holds the scoped
`Help Desk Administrator` role but not `AD - Finance and Accounting`
(see `../../lifecycle-and-provisioning/design/02-access-model.md`) — the
scoping that keeps his admin role from reaching outside Finance and
Accounting is also what keeps him clear of this policy.

See [`../artifacts/sod-policy.json`](../artifacts/sod-policy.json) for the
rule definition and the John Peterson violation scenario modeled as a
blocked request.
