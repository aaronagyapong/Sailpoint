#!/usr/bin/env python3
"""
A tiny, local stand-in for the pieces of SailPoint Identity Security Cloud
(ISC) this lab touches: identities, their lifecycle state, the access-profile
catalog, and the downstream accounts a Joiner/Mover/Leaver workflow would
provision or revoke.

It is NOT a faithful ISC clone, and it does not reproduce ISC's actual
workflow engine -- that's a proprietary, cloud-hosted runtime with no
self-serve sandbox (see the repo's main README for why this lab exists
instead of a live-tenant screen recording). What it reproduces is the shape
of the problem: an authoritative-source attribute change should raise an
event, and a workflow should react to that event by reconciling access.

Start it, point SAILPOINT_BASE_URL at it, and go:

    python3 mock_sailpoint.py                 # listens on 127.0.0.1:8790
    python3 mock_sailpoint.py --port 9000      # custom port
    python3 mock_sailpoint.py --seed           # seed the three cast identities

Reset all state at any time:  POST /_lab/reset
"""
from __future__ import annotations

import argparse
import itertools
import uuid
from datetime import datetime, timezone

from flask import Flask, jsonify, request

app = Flask(__name__)

STATE: dict = {
    "identities": {},   # keyed by employeeId
    "accounts": {},     # keyed by generated account id
    "accessProfiles": {},
    "events": [],       # IdentityAttributeChanged events, consumed or not
    "audit": [],
}
_id_counter = itertools.count(1)


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_id(prefix: str) -> str:
    return f"{prefix}-{next(_id_counter):06d}{uuid.uuid4().hex[:4]}"


def audit(event_type: str, detail: dict) -> None:
    STATE["audit"].append({"time": now(), "eventType": event_type, "detail": detail})


ACCESS_PROFILE_CATALOG = {
    "AD - IT Administrators & Developers": {
        "source": "Active Directory",
        "requestable": False,
        "owner": "IT Identity Team",
    },
    "AD - Finance and Accounting": {
        "source": "Active Directory",
        "requestable": False,
        "owner": "Finance App Owner",
    },
    "AD - Administrators and User": {
        "source": "Active Directory",
        "requestable": False,
        "owner": "IT Identity Team",
    },
    "Help Desk Administrator (scoped: Finance and Accounting)": {
        "source": "ISC (admin role)",
        "requestable": True,
        "owner": "IT Security",
    },
}

# department -> birthright access profile, mirrors design/02-access-model.md
DEPARTMENT_BIRTHRIGHT = {
    "IT": "AD - IT Administrators & Developers",
    "Finance and Accounting": "AD - Finance and Accounting",
    "Administrators and User": "AD - Administrators and User",
}

CAST_SEED = [
    {
        "employeeId": "E-10492",
        "firstName": "Jason",
        "lastName": "Stewart",
        "department": "IT",
        "jobTitle": "IT Engineer",
        "lifecycleState": "Prehire",
        "managerEmail": "manager.it@ardentlab.local",
    },
    {
        "employeeId": "E-20156",
        "firstName": "John",
        "lastName": "Peterson",
        "department": "Engineering",
        "jobTitle": "Financial Systems Analyst",
        "lifecycleState": "Active",
        "managerEmail": "manager.finance@ardentlab.local",
    },
    {
        "employeeId": "E-30788",
        "firstName": "Michael",
        "lastName": "Fowler",
        "department": "Administrators and User",
        "jobTitle": "IAM Administrator (scoped)",
        "lifecycleState": "Active",
        "managerEmail": "manager.iam@ardentlab.local",
    },
]


def seed() -> None:
    STATE["identities"].clear()
    STATE["accounts"].clear()
    STATE["events"].clear()
    STATE["audit"].clear()
    STATE["accessProfiles"] = {name: dict(v) for name, v in ACCESS_PROFILE_CATALOG.items()}

    for row in CAST_SEED:
        identity = dict(row)
        identity["accessProfiles"] = []
        identity["accounts"] = []
        STATE["identities"][identity["employeeId"]] = identity

    # Michael already holds his scoped admin role and his birthright AD
    # group prior to the lab starting, so the Leaver scenario has something
    # real to revoke.
    michael = STATE["identities"]["E-30788"]
    michael["accessProfiles"] = [
        "AD - Administrators and User",
        "Help Desk Administrator (scoped: Finance and Accounting)",
    ]
    acct = new_id("acct")
    STATE["accounts"][acct] = {
        "id": acct,
        "employeeId": "E-30788",
        "source": "ActiveDirectory",
        "status": "ACTIVE",
        "groups": ["Administrators and User"],
    }
    michael["accounts"].append(acct)

    # John starts with his old Engineering access already provisioned, so
    # the Mover scenario has something to diff against.
    john = STATE["identities"]["E-20156"]
    john["accessProfiles"] = ["AD - Engineering-Apps"]
    acct = new_id("acct")
    STATE["accounts"][acct] = {
        "id": acct,
        "employeeId": "E-20156",
        "source": "ActiveDirectory",
        "status": "ACTIVE",
        "groups": ["Engineering-Apps"],
    }
    john["accounts"].append(acct)

    audit("lab_seeded", {"identities": list(STATE["identities"].keys())})


def raise_attribute_changed(employee_id: str, attribute: str, old, new) -> None:
    event = {
        "id": new_id("evt"),
        "type": "IdentityAttributeChanged",
        "employeeId": employee_id,
        "attribute": attribute,
        "from": old,
        "to": new,
        "time": now(),
        "consumed": False,
    }
    STATE["events"].append(event)


@app.get("/identities")
def list_identities():
    return jsonify(list(STATE["identities"].values()))


@app.get("/identities/<employee_id>")
def get_identity(employee_id):
    identity = STATE["identities"].get(employee_id)
    if not identity:
        return jsonify({"error": "not found"}), 404
    return jsonify(identity)


@app.patch("/identities/<employee_id>")
def patch_identity(employee_id):
    identity = STATE["identities"].get(employee_id)
    if not identity:
        return jsonify({"error": "not found"}), 404

    changes = request.get_json(force=True) or {}
    for attribute, new_value in changes.items():
        if attribute not in identity:
            continue
        old_value = identity[attribute]
        if old_value != new_value:
            identity[attribute] = new_value
            raise_attribute_changed(employee_id, attribute, old_value, new_value)

    return jsonify(identity)


@app.get("/events")
def list_events():
    only_unconsumed = request.args.get("unconsumed") == "true"
    events = STATE["events"]
    if only_unconsumed:
        events = [e for e in events if not e["consumed"]]
    return jsonify(events)


@app.post("/events/<event_id>/consume")
def consume_event(event_id):
    for e in STATE["events"]:
        if e["id"] == event_id:
            e["consumed"] = True
            return jsonify(e)
    return jsonify({"error": "not found"}), 404


@app.get("/access-profiles")
def list_access_profiles():
    return jsonify(STATE["accessProfiles"])


@app.post("/identities/<employee_id>/access-profiles")
def assign_access_profile(employee_id):
    identity = STATE["identities"].get(employee_id)
    if not identity:
        return jsonify({"error": "not found"}), 404
    profile_name = (request.get_json(force=True) or {}).get("name")
    if profile_name not in STATE["accessProfiles"]:
        return jsonify({"error": f"unknown access profile {profile_name!r}"}), 400
    if profile_name not in identity["accessProfiles"]:
        identity["accessProfiles"].append(profile_name)
        audit("access_profile_assigned", {"employeeId": employee_id, "profile": profile_name})
    return jsonify(identity)


@app.delete("/identities/<employee_id>/access-profiles/<path:profile_name>")
def revoke_access_profile(employee_id, profile_name):
    identity = STATE["identities"].get(employee_id)
    if not identity:
        return jsonify({"error": "not found"}), 404
    if profile_name in identity["accessProfiles"]:
        identity["accessProfiles"].remove(profile_name)
        audit("access_profile_revoked", {"employeeId": employee_id, "profile": profile_name})
    return jsonify(identity)


@app.post("/accounts")
def provision_account():
    body = request.get_json(force=True) or {}
    employee_id = body.get("employeeId")
    identity = STATE["identities"].get(employee_id)
    if not identity:
        return jsonify({"error": "not found"}), 404

    acct_id = new_id("acct")
    account = {
        "id": acct_id,
        "employeeId": employee_id,
        "source": body.get("source", "ActiveDirectory"),
        "status": "ACTIVE",
        "groups": body.get("groups", []),
    }
    STATE["accounts"][acct_id] = account
    identity["accounts"].append(acct_id)
    audit("account_provisioned", {"employeeId": employee_id, "source": account["source"], "groups": account["groups"]})
    return jsonify(account), 201


@app.patch("/accounts/<account_id>")
def patch_account(account_id):
    account = STATE["accounts"].get(account_id)
    if not account:
        return jsonify({"error": "not found"}), 404
    changes = request.get_json(force=True) or {}
    account.update(changes)
    audit("account_updated", {"accountId": account_id, "changes": changes})
    return jsonify(account)


@app.get("/_lab/dump")
def dump():
    return jsonify(STATE)


@app.post("/_lab/reset")
def reset():
    seed()
    return jsonify({"status": "reset"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, default=8790)
    parser.add_argument("--seed", action="store_true", default=True, help="seed the three cast identities (default on)")
    args = parser.parse_args()

    seed()
    app.run(host="127.0.0.1", port=args.port)
