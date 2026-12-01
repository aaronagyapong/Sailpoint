# SailPoint IAM Portfolio

Projects demonstrating practical knowledge of SailPoint Identity Security Cloud (ISC) — identity lifecycle management, access governance, and provisioning automation.

## Projects

- [`lifecycle-and-provisioning/`](./lifecycle-and-provisioning) — Joiner/Mover/Leaver lifecycle and provisioning design for Identity Security Cloud: identity sources, access model, lifecycle states, deprovisioning edge cases, and workflow automation.
- [`jml-automation-lab/`](./jml-automation-lab) — runnable version of the same three JML workflows against a local mock of the ISC API: `./run_lab.sh` provisions a joiner, re-evaluates a mover's access, and deprovisions a leaver end to end, no tenant needed.
- [`access-governance/`](./access-governance) — the governance layer on top: role catalog validation, access request & approval chains, a Separation of Duties policy, and certification campaigns, including a runnable SoD policy-check script.

More projects will be added as hands-on tenant access becomes available (currently pursuing SailPoint Ambassador / live-training tenant access).

## Simulated screens

Mockups visualizing the lifecycle & provisioning design — not screenshots of a live tenant (see the project's README for why).

**Identity Profile**
![Identity Profile mockup](./identity-profile-mockup.svg)

**Access Profiles**
![Access Profiles mockup](./access-profiles-mockup.svg)

**Lifecycle States**
![Lifecycle States mockup](./lifecycle-states-mockup.svg)

**Workflow Canvas (Joiner)**
![Workflow builder mockup](./workflow-builder-mockup.svg)
