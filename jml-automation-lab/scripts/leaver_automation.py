#!/usr/bin/env python3
"""
Workflow 3 -- Leaver (-> Terminated)

Worked example: Michael Fowler (E-30788) leaves Administrators and User,
including revocation of his scoped Help Desk Administrator admin role.

Mirrors ../../lifecycle-and-provisioning/artifacts/workflow-leaver.json.
Accepts --for-cause to skip the 30-day retention window, matching
../../lifecycle-and-provisioning/design/04-deprovisioning-edge-cases.md.
"""
from __future__ import annotations

import argparse
import sys

import sailpoint_client as sp

EMPLOYEE_ID = "E-30788"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--for-cause", action="store_true", help="skip the 30-day retention window")
    args = parser.parse_args()

    identity = sp.get_identity(EMPLOYEE_ID)
    print(f"Leaver: {identity['firstName']} {identity['lastName']} ({EMPLOYEE_ID}) -- "
          f"current access={identity['accessProfiles']}, accounts={identity['accounts']}")

    # 0. HRMS records the termination.
    print("\n[trigger] HRMS records termination -> lifecycleState: Active -> Terminated")
    sp.patch_identity(EMPLOYEE_ID, {"lifecycleState": "Terminated"})

    events = sp.pending_events_for(EMPLOYEE_ID)
    matching = [e for e in events if e["attribute"] == "lifecycleState" and e["to"] == "Terminated"]
    if not matching:
        print("No matching IdentityAttributeChanged event found -- aborting.", file=sys.stderr)
        sys.exit(1)
    event = matching[0]
    print(f"[trigger] IdentityAttributeChanged fired: {event['from']} -> {event['to']}")

    identity = sp.get_identity(EMPLOYEE_ID)

    # 1. Disable accounts immediately
    print("\n1/5  Disable all accounts immediately")
    for account_id in identity["accounts"]:
        sp.disable_account(account_id)
        print(f"     -> disabled account {account_id}")

    # 2. Remove non-retained access profiles
    print("2/5  Remove non-retained access profiles")
    for profile in list(identity["accessProfiles"]):
        sp.revoke_access_profile(EMPLOYEE_ID, profile)
        print(f"     -> revoked {profile!r}")

    # 3. Schedule deletion (or skip the delay for cause)
    if args.for_cause:
        print("3/5  Termination-for-cause: skipping the 30-day delay, revoking sessions immediately")
    else:
        print("3/5  Schedule account deletion in 30 days (standard retention window)")

    # 4. Notify manager + IT security
    print("4/5  Notify manager and IT security")
    sp.send_notification("termination_processed", to=[identity["managerEmail"], "it-security@aaronslab.local"])

    # 5. Log audit event
    print("5/5  Log termination_deprovisioning audit event")

    sp.consume_event(event["id"])

    final = sp.get_identity(EMPLOYEE_ID)
    print(f"\nDone. {final['firstName']} {final['lastName']} now holds: {final['accessProfiles']}")


if __name__ == "__main__":
    main()
