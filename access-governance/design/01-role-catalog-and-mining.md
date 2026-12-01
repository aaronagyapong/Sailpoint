# Role Catalog & Role Mining

## Role catalog recap

The three business roles modeled in
[`../../lifecycle-and-provisioning/design/02-access-model.md`](../../lifecycle-and-provisioning/design/02-access-model.md)
are the catalog this project builds on:

| Role | Bundles | Birthright or requestable |
|---|---|---|
| IT Engineer | AD - IT Administrators & Developers · Workflow Automation Tool — Standard | Birthright (by department) |
| Finance & Accounting Analyst | AD - Finance and Accounting · ERP App — Analyst | Birthright (by department) |
| IAM Administrator (scoped) | AD - Administrators and User · Help Desk Administrator (scoped) | Birthright (department) + a requestable admin add-on |

## Role mining

Role mining compares the raw entitlements identities actually hold against
the roles already modeled, looking for two things: bundles common enough to
deserve a role (reducing one-off entitlement assignment) and entitlements
that sit outside every modeled role (reducing undocumented access).

**Mining pass — Finance and Accounting department:**

| Finding | Detail |
|---|---|
| Confirmed bundle | 100% of identities holding `AD - Finance and Accounting` also hold `ERP App — Analyst` — the existing **Finance & Accounting Analyst** role already captures this correctly; no new role needed |
| Flagged outlier | One identity holds a raw `ERP App — Admin Console` entitlement that isn't part of any modeled role |

**Worked example:** John Peterson (E-20156) is the department's role-mining baseline — his post-transfer access (`AD - Finance and Accounting` + `ERP App — Analyst`, see
[`../../lifecycle-and-provisioning/design/03-lifecycle-states-and-provisioning.md`](../../lifecycle-and-provisioning/design/03-lifecycle-states-and-provisioning.md))
is exactly the bundle the mining pass confirms — the Mover workflow granted him precisely what the role model says a Finance and Accounting identity should hold, nothing more.

The flagged outlier is deliberately **not** auto-rolled into a role: an
admin-console entitlement held by one person is more likely a mis-provisioned
one-off than an emerging pattern. It's routed to the next certification
campaign (see `04-certification-campaigns.md`) for a human decision rather
than silently modeled or silently left alone — the same instinct behind
Michael Fowler's scoped `Help Desk Administrator` role in the access model:
a deliberately narrow, explicitly-modeled exception reads very differently
from an unexplained outlier nobody has looked at.

## Why this isn't just "add more roles"

A role catalog that grows every time mining finds a one-off entitlement
turns into one role per person, which defeats the point of roles. The rule
here: a bundle gets promoted to a role only when it recurs across multiple
identities in the same department; a single holder of an unusual
entitlement gets reviewed, not modeled.
