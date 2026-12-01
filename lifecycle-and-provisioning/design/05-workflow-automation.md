# Workflow Automation

![Workflow builder mockup](../../workflow-builder-mockup.svg)
*Simulated UI — illustrative mockup, not a live tenant screenshot.*

Three workflows cover the Joiner/Mover/Leaver cases designed above. All three are triggered off identity-attribute changes rather than run on a fixed schedule, so provisioning reacts the same day the underlying HR change lands instead of on the next batch run.

## Workflow 1 — Joiner (Prehire → Active)

**Trigger:** Identity Attribute Changed — `lifecycleState` → `Active`, previous value `Prehire`

**Worked example:** Jason Stewart (E-10492) hired into IT.

**Steps:**
1. Resolve birthright access profiles from current `jobTitle` / `department` → resolves to AD "IT Administrators & Developers" for Jason
2. Provision AD account + birthright groups
3. SCIM-create account + entitlements in the downstream SaaS app
4. Send welcome email to the new hire with an access summary
5. Notify manager that provisioning is complete

## Workflow 2 — Mover (attribute change while Active)

**Trigger:** Identity Attribute Changed — `department` or `jobTitle`, current `lifecycleState` = `Active`

**Worked example:** John Peterson (E-20156) transfers from Engineering to Finance and Accounting.

**Steps:**
1. Recompute target role set from new `jobTitle` / `department` → target set becomes AD "Finance and Accounting" + ERP App — Analyst
2. Diff target set against current access → current AD "Engineering-Apps" membership is flagged for removal
3. Provision additions immediately
4. For removals that touch a sensitive/requestable access profile, route a confirmation to the new manager before revoking (covers cases where the access is still legitimately needed post-move)
5. Revoke remaining removals
6. Log the full diff for audit

## Workflow 3 — Leaver (→ Terminated)

**Trigger:** Identity Attribute Changed — `lifecycleState` → `Terminated`

**Worked example:** Michael Fowler (E-30788) leaves Administrators and User.

**Steps:**
1. Disable AD and SaaS app accounts immediately
2. Remove non-retained access profiles → including the scoped Help Desk Administrator role over Finance and Accounting
3. Schedule account deletion after the 30-day retention window (skipped for termination-for-cause — see `04-deprovisioning-edge-cases.md`)
4. Notify manager and IT security
5. Log termination event for the audit trail / access certification history

## Error handling

Each workflow step that calls out to a target system (AD, SCIM) is wrapped with a retry (bounded, with backoff) and a dead-letter path: a step that fails after retries doesn't fail silently — it raises a flagged exception item for IT security to action manually, rather than leaving the identity in a half-provisioned or half-deprovisioned state with no record of it.
