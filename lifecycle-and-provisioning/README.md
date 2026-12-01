# Lifecycle & Provisioning — Identity Security Cloud

## Overview

This project designs a complete Joiner/Mover/Leaver (JML) lifecycle and provisioning model for SailPoint Identity Security Cloud (ISC): identity sources, the access model, lifecycle state transitions, deprovisioning edge cases, and workflow automation.

## Why this is a design-first project

At the time this was built, I had SailPoint Identity University training access but not a configurable ISC tenant. Unlike Okta, which gives individuals a free Developer org, ISC doesn't offer a self-serve sandbox — tenant access is either tied to a customer/partner organization, bundled with a paid instructor-led "hands-on lab" class, or earned through the SailPoint Ambassador program.

Rather than wait on tenant access, I designed this project the way I'd approach a real ISC implementation before ever touching the tenant: mapping the identity sources, access model, lifecycle rules, and workflows the build would come from. This mirrors how implementations are actually scoped in practice — design and data mapping happen before configuration. I'm pursuing hands-on tenant access (Ambassador program) to implement and validate this design directly.

## Scope

- Identity sources & identity profiles
- Access model (entitlements, access profiles, roles)
- Lifecycle states & provisioning rules (Joiner / Mover / Leaver)
- Deprovisioning edge cases
- Workflow automation

## Cast

Worked examples throughout this lab use the same fictional identities as the [OKTA-IAM-Portfolio](https://github.com/aaronagyapong/OKTA-IAM-Portfolio) labs, so the JML scenarios below read as the same people moving through a different platform rather than a new unrelated cast:

| Identity | Employee ID | Department | Role |
|---|---|---|---|
| Jason Stewart | E-10492 | IT | Joiner example — IT Administrators & Developers |
| John Peterson | E-20156 | Engineering → Finance and Accounting | Mover example — department transfer |
| Michael Fowler | E-30788 | Administrators and User | Leaver example — scoped admin, offboarding |

## Contents

- [`architecture.md`](./architecture.md) — component architecture and process diagrams
- [`design/`](./design) — detailed design docs per component
- [`artifacts/`](./artifacts) — illustrative configuration artifacts (identity profile, access profile, lifecycle states, workflow definition)
- Simulated UI mockups live at the repo root (see below)
- [`../jml-automation-lab/`](../jml-automation-lab) — runnable version of the three JML workflows below, against a local mock of the ISC API (`./run_lab.sh`, no tenant needed)

> **Note:** files under `artifacts/` are representative configuration designs written to match ISC's object model, for planning and review purposes — they are not exports from a live tenant.

## Simulated screens

These are mockups built to visualize the design above — **not screenshots of a live ISC tenant** (see "Why this is a design-first project"). Each one is labeled "Simulated UI" directly in the image for anyone viewing it out of context.

**Identity Profile**
![Identity Profile mockup](../identity-profile-mockup.svg)

**Access Profiles**
![Access Profiles mockup](../access-profiles-mockup.svg)

**Lifecycle States**
![Lifecycle States mockup](../lifecycle-states-mockup.svg)

**Workflow Canvas (Joiner)**
![Workflow builder mockup](../workflow-builder-mockup.svg)
