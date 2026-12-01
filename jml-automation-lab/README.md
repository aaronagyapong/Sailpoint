# SailPoint ISC JML Automation Lab

Runnable Joiner/Mover/Leaver automation against a local mock of the
SailPoint Identity Security Cloud (ISC) API, built on the design in
[`../lifecycle-and-provisioning/`](../lifecycle-and-provisioning/). Where
that project is the architecture and access-model write-up, this one is
the executable version of the same three workflows:

| Workflow | Trigger | Worked example | Script |
|---|---|---|---|
| Joiner | `IdentityAttributeChanged`: `lifecycleState` Prehire → Active | Jason Stewart (E-10492), hired into IT | `scripts/joiner_automation.py` |
| Mover | `IdentityAttributeChanged`: `department` changes while Active | John Peterson (E-20156), Engineering → Finance and Accounting | `scripts/mover_automation.py` |
| Leaver | `IdentityAttributeChanged`: `lifecycleState` → Terminated | Michael Fowler (E-30788), including revocation of his scoped Help Desk Administrator role | `scripts/leaver_automation.py` |

Same cast as the rest of this repo, and the same three identities used in
the [OKTA-IAM-Portfolio](https://github.com/aaronagyapong/OKTA-IAM-Portfolio)
lifecycle lab — the JML scenario reads as the same people moving through a
different platform.

## Why a mock instead of a live tenant

SailPoint's ISC Workflows engine is a proprietary, cloud-hosted runtime —
there's no self-serve way to spin up a personal tenant and no local
emulator ISC ships for it (see the repo's main
[README](../README.md) and the
[lifecycle-and-provisioning README](../lifecycle-and-provisioning/README.md)
for the full explanation of why this whole repo is design-first). What
`mock/mock_sailpoint.py` reproduces is the *shape* of the problem: an
authoritative-source attribute change raises an `IdentityAttributeChanged`
event, and a workflow reacts to it by reconciling access — not ISC's actual
workflow runtime, UI, or API surface in full. Every script talks to the
mock over plain HTTP, the same way it would talk to a real tenant; point
`SAILPOINT_BASE_URL` at one and the client code doesn't change (only
auth would need adding — the mock requires none, ISC uses OAuth2
client-credentials).

## Requirements
* Python 3.9+
* `pip install -r requirements.txt` (Flask + requests)

## Run it: one command, zero SailPoint tenant needed

```bash
pip install -r requirements.txt
./run_lab.sh
```

That starts the mock API, runs all three workflows against it in order,
prints exactly what each step did, and tears the mock server down when
finished. Sample output:

```
################## 1/3  Joiner  -- Jason Stewart (E-10492) ##################
[trigger] IdentityAttributeChanged fired: Prehire -> Active
1/5  Resolve birthright access profile for department='IT' -> 'AD - IT Administrators & Developers'
2/5  Provision Active Directory account + birthright group
3/5  SCIM-create account in the downstream SaaS app
4/5  Send welcome email with access summary
5/5  Notify manager provisioning is complete
Done. Jason Stewart now holds: ['AD - IT Administrators & Developers']

################## 2/3  Mover   -- John Peterson (E-20156) ##################
[trigger] IdentityAttributeChanged fired: Engineering -> Finance and Accounting
2/6  Diff against current access -> additions=['AD - Finance and Accounting'], removals=['AD - Engineering-Apps']
...
Done. John Peterson now holds: ['AD - Finance and Accounting']

################## 3/3  Leaver  -- Michael Fowler (E-30788) #################
[trigger] IdentityAttributeChanged fired: Active -> Terminated
2/5  Remove non-retained access profiles
     -> revoked 'AD - Administrators and User'
     -> revoked 'Help Desk Administrator (scoped: Finance and Accounting)'
Done. Michael Fowler now holds: []
```

## Or drive it by hand, in separate terminals

```bash
# terminal 1
python3 mock/mock_sailpoint.py --port 8790

# terminal 2
export SAILPOINT_BASE_URL=http://127.0.0.1:8790
cd scripts
python3 joiner_automation.py
python3 mover_automation.py
python3 leaver_automation.py

# termination-for-cause variant (skips the 30-day retention delay)
python3 leaver_automation.py --for-cause
```

Inspect the full state at any point with `curl http://127.0.0.1:8790/_lab/dump`,
or reset it with `curl -X POST http://127.0.0.1:8790/_lab/reset`.

## What each script actually proves

* **Joiner** — resolves a birthright access profile from `department`,
  provisions an AD account, SCIM-creates the downstream app account, and
  fires the welcome email / manager notification, all off a single
  `lifecycleState` change.
* **Mover** — diffs current access against the access a new `department`
  implies, provisions additions immediately, and routes the removal of a
  sensitive access profile through a confirmation step before revoking it
  — the access a Mover should *keep* isn't always obvious from the HR
  change alone.
* **Leaver** — disables every account tied to the identity, revokes every
  access profile including a scoped admin role, and supports the
  termination-for-cause path that skips the standard 30-day retention
  window.

Every script's steps and worked-example data match the corresponding
`workflow-*.json` artifact in
[`../lifecycle-and-provisioning/artifacts/`](../lifecycle-and-provisioning/artifacts/)
line for line — the JSON is the design, this is the design made to run.
