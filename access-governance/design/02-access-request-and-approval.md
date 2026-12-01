# Access Request & Approval

## Catalog

Requestable items are the subset of the access-profile catalog flagged
`requestable: true` in
[`../../lifecycle-and-provisioning/artifacts/access-profiles.json`](../../lifecycle-and-provisioning/artifacts/access-profiles.json) —
today that's just the scoped `Help Desk Administrator (scoped: Finance and
Accounting)` role. Birthright profiles (the AD department groups) aren't in
the catalog at all; they're assigned automatically by the Joiner workflow,
not requested.

## Approval chain

| Risk tier | Chain | SLA |
|---|---|---|
| Standard (non-admin requestable access) | Manager only | 3 business days, then auto-escalate to the manager's manager |
| Privileged / admin-scoped (e.g. `Help Desk Administrator`) | Manager → App/role owner (IT Security) — sequential, both required | 3 business days per step |

A request that times out at any step escalates rather than auto-denying —
silence shouldn't read as "no."

## Worked example — Jason Stewart requests a stretch assignment

Jason Stewart (E-10492, IT Engineer) requests `Help Desk Administrator
(scoped: Finance and Accounting)` to cover a teammate's leave, with an
end date instead of standing access.

1. **Submit** — Jason selects the role from the catalog, enters a business
   justification ("covering scoped Help Desk Administrator duties while
   [teammate] is on leave") and a requested end date.
2. **Manager approval** — his manager (`manager.it@ardentlab.local`)
   approves based on the justification.
3. **Role-owner approval** — IT Security, the role's owner, approves second
   since it's an admin-scoped role, not a standard one.
4. **SoD check** — before provisioning, the request is evaluated against
   the policy in `03-separation-of-duties-policy.md`. Jason holds no
   Finance and Accounting access, so the check passes clean.
5. **Provision** — access is granted with the requested end date attached,
   so it expires automatically rather than depending on someone
   remembering to revoke it.
6. **Audit** — the full chain (requestor, justification, both approvals,
   SoD result, expiration) is logged as one record.

See [`../artifacts/access-request-flow.json`](../artifacts/access-request-flow.json)
for this request modeled end to end.

## Why a time-boxed grant instead of standing access

A stretch assignment with a fixed end date avoids the most common source of
certification-campaign noise: temporary coverage that quietly becomes
permanent because nobody revoked it. Time-boxing the grant means it expires
whether or not a reviewer remembers to catch it later.
