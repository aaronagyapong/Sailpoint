#!/usr/bin/env python3
"""
Workflow 1 -- Joiner (Prehire -> Active)

Worked example: Jason Stewart (E-10492), hired into IT.

Mirrors ../../lifecycle-and-provisioning/artifacts/workflow-joiner.json step
for step. In a real tenant this runs as an ISC Workflow, triggered off an
"Identity Attribute Changed" event when the authoritative source (HRMS)
moves Jason's lifecycleState from Prehire to Active. Here, the HRMS write is
simulated with a PATCH to the mock, which raises that same event.
"""
from __future__ import annotations

import sys

import sailpoint_client as sp

EMPLOYEE_ID = "E-10492"

DEPARTMENT_BIRTHRIGHT = {
    "IT": "AD - IT Administrators & Developers",
    "Finance and Accounting": "AD - Finance and Accounting",
    "Administrators and User": "AD - Administrators and User",
}


def main() -> None:
    identity = sp.get_identity(EMPLOYEE_ID)
    print(f"Joiner: {identity['firstName']} {identity['lastName']} ({EMPLOYEE_ID}) -- "
          f"lifecycleState={identity['lifecycleState']!r}")

    # 0. HRMS moves the identity from Prehire to Active -- this is the
    #    authoritative-source change that raises the trigger event.
    print("\n[trigger] HRMS marks start date reached -> lifecycleState: Prehire -> Active")
    sp.patch_identity(EMPLOYEE_ID, {"lifecycleState": "Active"})

    events = sp.pending_events_for(EMPLOYEE_ID)
    matching = [e for e in events if e["attribute"] == "lifecycleState" and e["to"] == "Active"]
    if not matching:
        print("No matching IdentityAttributeChanged event found -- aborting.", file=sys.stderr)
        sys.exit(1)
    event = matching[0]
    print(f"[trigger] IdentityAttributeChanged fired: {event['from']} -> {event['to']}")

    # 1. Resolve birthright access profiles from jobTitle / department
    identity = sp.get_identity(EMPLOYEE_ID)
    profile = DEPARTMENT_BIRTHRIGHT.get(identity["department"])
    print(f"\n1/5  Resolve birthright access profile for department={identity['department']!r} "
          f"-> {profile!r}")
    sp.assign_access_profile(EMPLOYEE_ID, profile)

    # 2. Provision AD account + birthright groups
    print("2/5  Provision Active Directory account + birthright group")
    ad_account = sp.provision_account(EMPLOYEE_ID, source="ActiveDirectory", groups=[identity["department"]])
    print(f"     -> account {ad_account['id']} created in ActiveDirectory, groups={ad_account['groups']}")

    # 3. SCIM-create account + entitlements in the downstream SaaS app
    print("3/5  SCIM-create account in the downstream SaaS app")
    saas_account = sp.provision_account(EMPLOYEE_ID, source="DownstreamSaaSApp", groups=[profile])
    print(f"     -> account {saas_account['id']} created in DownstreamSaaSApp")

    # 4. Welcome email
    print("4/5  Send welcome email with access summary")
    sp.send_email("welcome_and_access_summary", to=f"{identity['firstName'].lower()}.{identity['lastName'].lower()}@aaronslab.local")

    # 5. Notify manager
    print("5/5  Notify manager provisioning is complete")
    sp.send_notification("provisioning_complete", to=identity["managerEmail"])

    sp.consume_event(event["id"])

    final = sp.get_identity(EMPLOYEE_ID)
    print(f"\nDone. {final['firstName']} {final['lastName']} now holds: {final['accessProfiles']}")


if __name__ == "__main__":
    main()
