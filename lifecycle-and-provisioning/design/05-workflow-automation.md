# Workflow Automation

![Workflow builder mockup](../mockups/workflow-builder-mockup.svg)
*Simulated UI — illustrative mockup, not a live tenant screenshot.*

Three workflows cover the Joiner/Mover/Leaver cases designed above. All three are triggered off identity-attribute changes rather than run on a fixed schedule, so provisioning reacts the same day the underlying HR change lands instead of on the next batch run.

## Workflow 1 — Joiner (Prehire → Active)

**Trigger:** Identity Attribute Changed — `lifecycleState` → `Active`, previous value `Prehire`

**Steps:**
1. Resolve birthright access profiles from current `jobTitle` / `department`
2. Provision AD account + birthright groups
3. Provision Epic account + birthright security templates (if role requires clinical access)
4. SCIM-create account + entitlements in the downstream SaaS app
5. Send welcome email to the new hire with an access summary
6. Notify manager that provisioning is complete

## Workflow 2 — Mover (attribute change while Active)

**Trigger:** Identity Attribute Changed — `department` or `jobTitle`, current `lifecycleState` = `Active`

**Steps:**
1. Recompute target role set from new `jobTitle` / `department`
2. Diff target set against current access
3. Provision additions immediately
4. For removals that touch a sensitive/requestable access profile, route a confirmation to the new manager before revoking (covers cases where the access is still legitimately needed post-move)
5. Revoke remaining removals
6. Log the full diff for audit

## Workflow 3 — Leaver (→ Terminated)

**Trigger:** Identity Attribute Changed — `lifecycleState` → `Terminated`

**Steps:**
1. Disable AD, Epic, and SaaS app accounts immediately
2. Remove non-retained access profiles
3. Schedule account deletion after the 30-day retention window (skipped for termination-for-cause — see `04-deprovisioning-edge-cases.md`)
4. Notify manager and IT security
5. Log termination event for the audit trail / access certification history

## Error handling

Each workflow step that calls out to a target system (AD, Epic, SCIM) is wrapped with a retry (bounded, with backoff) and a dead-letter path: a step that fails after retries doesn't fail silently — it raises a flagged exception item for IT security to action manually, rather than leaving the identity in a half-provisioned or half-deprovisioned state with no record of it.
