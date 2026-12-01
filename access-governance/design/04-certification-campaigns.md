# Certification Campaigns

## Campaign model

| Attribute | Value |
|---|---|
| Scope | All active identities and their current access profiles |
| Reviewer | Each identity's manager |
| Cadence | Quarterly (calendar-based), plus out-of-cycle campaigns triggered by a role-mining outlier or an SoD exception |
| Decision per line item | **Certify** (still needed) or **Revoke** |
| On revoke | Routes into the same deprovisioning steps the Leaver workflow uses (disable/remove access profile) — a certification revoke and an offboarding revoke end up doing the identical work, just triggered differently |
| Remediation tracking | A revoke decision isn't "done" until the downstream system confirms the access is actually gone; items still open after 5 business days escalate to IT Security |

## Worked example — John Peterson, scheduled quarterly campaign

Ninety days after John's department transfer (`../../lifecycle-and-provisioning/design/03-lifecycle-states-and-provisioning.md`),
his new manager (`manager.finance@ardentlab.local`) receives the Q1
campaign with one line item: `AD - Finance and Accounting`, granted via the
Mover workflow, no changes since. The manager certifies it — the Mover
workflow's output holds up under independent review, which is exactly what
a scheduled campaign is for: confirming that automated provisioning is
still correct, not just catching things that go wrong.

## Worked example — role-mining-triggered, out of cycle

The outlier `ERP App — Admin Console` entitlement flagged in
`01-role-catalog-and-mining.md` doesn't wait for the next quarterly cycle —
an unmodeled admin-level entitlement held by one person is routed into an
out-of-cycle, single-item campaign for that identity's manager to certify
or revoke immediately, rather than sitting unreviewed for up to a quarter.

## Why both triggers exist

A purely calendar-based campaign can leave a risky outlier unreviewed for
months; a purely event-driven campaign never catches access that was
correct when granted but has quietly become stale. Running both means
routine access gets a scheduled check and anomalies get an immediate one.

See [`../artifacts/certification-campaign-q1.json`](../artifacts/certification-campaign-q1.json)
for both cases modeled as campaign line items.
