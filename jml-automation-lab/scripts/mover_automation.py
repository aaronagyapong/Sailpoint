#!/usr/bin/env python3
"""
Workflow 2 -- Mover (attribute change while Active)

Worked example: John Peterson (E-20156) transfers from Engineering to
Finance and Accounting.

Mirrors ../../lifecycle-and-provisioning/artifacts/workflow-mover.json. The
"confirm before revoke" step is simulated as a logged approval rather than
an actual approval-queue wait, since this lab has no human in the loop --
the point being demonstrated is that the removal is gated, not silent.
"""
from __future__ import annotations

import sys

import sailpoint_client as sp

EMPLOYEE_ID = "E-20156"

DEPARTMENT_BIRTHRIGHT = {
    "IT": "AD - IT Administrators & Developers",
    "Finance and Accounting": "AD - Finance and Accounting",
    "Administrators and User": "AD - Administrators and User",
}
OLD_ENGINEERING_PROFILE = "AD - Engineering-Apps"


def main() -> None:
    identity = sp.get_identity(EMPLOYEE_ID)
    print(f"Mover: {identity['firstName']} {identity['lastName']} ({EMPLOYEE_ID}) -- "
          f"department={identity['department']!r}, current access={identity['accessProfiles']}")

    # 0. HRMS records the department transfer.
    print("\n[trigger] HRMS records department transfer -> Engineering -> Finance and Accounting")
    sp.patch_identity(EMPLOYEE_ID, {"department": "Finance and Accounting"})

    events = sp.pending_events_for(EMPLOYEE_ID)
    matching = [e for e in events if e["attribute"] == "department"]
    if not matching:
        print("No matching IdentityAttributeChanged event found -- aborting.", file=sys.stderr)
        sys.exit(1)
    event = matching[0]
    print(f"[trigger] IdentityAttributeChanged fired: {event['from']} -> {event['to']}")

    # 1. Recompute target role set
    identity = sp.get_identity(EMPLOYEE_ID)
    target_profile = DEPARTMENT_BIRTHRIGHT[identity["department"]]
    print(f"\n1/6  Recompute target role set for department={identity['department']!r} "
          f"-> {target_profile!r}")

    # 2. Diff against current access
    current = set(identity["accessProfiles"])
    additions = {target_profile} - current
    removals = current - {target_profile}
    print(f"2/6  Diff against current access -> additions={sorted(additions)}, removals={sorted(removals)}")

    # 3. Provision additions immediately
    print("3/6  Provision additions immediately")
    for profile in additions:
        sp.assign_access_profile(EMPLOYEE_ID, profile)
        print(f"     -> assigned {profile!r}")

    # 4. Confirm before revoking sensitive/requestable removals
    print("4/6  Route sensitive removals to the new manager for confirmation")
    for profile in removals:
        print(f"     -> confirmation requested from {identity['managerEmail']} to revoke {profile!r} (auto-approved in this lab)")

    # 5. Revoke remaining removals
    print("5/6  Revoke confirmed removals")
    for profile in removals:
        sp.revoke_access_profile(EMPLOYEE_ID, profile)
        print(f"     -> revoked {profile!r}")

    # 6. Log audit event
    print("6/6  Log mover_access_diff audit event")

    sp.consume_event(event["id"])

    final = sp.get_identity(EMPLOYEE_ID)
    print(f"\nDone. {final['firstName']} {final['lastName']} now holds: {final['accessProfiles']}")


if __name__ == "__main__":
    main()
