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

## Contents

- [`architecture.md`](./architecture.md) — component architecture and process diagrams
- [`design/`](./design) — detailed design docs per component
- [`artifacts/`](./artifacts) — illustrative configuration artifacts (identity profile, access profile, lifecycle states, workflow definition)
- [`mockups/`](./mockups) — simulated UI screens visualizing the design (see below)

> **Note:** files under `artifacts/` are representative configuration designs written to match ISC's object model, for planning and review purposes — they are not exports from a live tenant.

## Simulated screens

These are mockups built to visualize the design above — **not screenshots of a live ISC tenant** (see "Why this is a design-first project"). Each one is labeled "Simulated UI" directly in the image for anyone viewing it out of context.

| Identity Profile | Access Profiles |
|---|---|
| ![Identity Profile mockup](./mockups/identity-profile-mockup.svg) | ![Access Profiles mockup](./mockups/access-profiles-mockup.svg) |

| Lifecycle States | Workflow Canvas (Joiner) |
|---|---|
| ![Lifecycle States mockup](./mockups/lifecycle-states-mockup.svg) | ![Workflow builder mockup](./mockups/workflow-builder-mockup.svg) |
