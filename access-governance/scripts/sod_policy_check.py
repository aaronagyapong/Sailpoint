#!/usr/bin/env python3
"""
Standalone evaluator for SoD policy FIN-ADMIN-001 -- see
../design/03-separation-of-duties-policy.md and ../artifacts/sod-policy.json.

No server needed; this is pure policy logic over a set of access profile
names, the same check a real request-time or certification-time hook would
run against an identity's current + proposed access.

    python3 sod_policy_check.py --demo
    python3 sod_policy_check.py "AD - Finance and Accounting" "Help Desk Administrator (scoped: Finance and Accounting)"
"""
from __future__ import annotations

import sys

POLICY_ID = "FIN-ADMIN-001"
CONFLICTING_PAIR = (
    "AD - Finance and Accounting",
    "Help Desk Administrator (scoped: Finance and Accounting)",
)


def check(access_profiles: set[str]) -> dict:
    violated = set(CONFLICTING_PAIR).issubset(access_profiles)
    return {
        "policy": POLICY_ID,
        "result": "blocked" if violated else "pass",
        "reason": (
            f"holds both {CONFLICTING_PAIR[0]!r} and {CONFLICTING_PAIR[1]!r}"
            if violated
            else "conflicting combination not present"
        ),
    }


DEMO_CAST = [
    {
        "identity": "Jason Stewart (E-10492)",
        "accessProfiles": {"AD - IT Administrators & Developers"},
    },
    {
        "identity": "John Peterson (E-20156) + hypothetical admin-role grant",
        "accessProfiles": {
            "AD - Finance and Accounting",
            "Help Desk Administrator (scoped: Finance and Accounting)",
        },
    },
    {
        "identity": "Michael Fowler (E-30788)",
        "accessProfiles": {
            "AD - Administrators and User",
            "Help Desk Administrator (scoped: Finance and Accounting)",
        },
    },
]


def main() -> None:
    args = sys.argv[1:]
    if args and args[0] == "--demo":
        for case in DEMO_CAST:
            result = check(case["accessProfiles"])
            status = "BLOCKED" if result["result"] == "blocked" else "pass   "
            print(f"[{status}] {case['identity']}")
            print(f"          access: {sorted(case['accessProfiles'])}")
            print(f"          -> {result['reason']}\n")
        return

    if not args:
        print(__doc__)
        sys.exit(1)

    result = check(set(args))
    print(f"[{result['result'].upper()}] policy {result['policy']}: {result['reason']}")


if __name__ == "__main__":
    main()
