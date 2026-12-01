"""
Thin HTTP wrapper around the mock ISC API (mock/mock_sailpoint.py).

Each Joiner/Mover/Leaver script below talks to the mock exactly the way
it would talk to a real ISC tenant's REST API: plain HTTP calls, no
shortcuts into the mock's internal state. Point SAILPOINT_BASE_URL at a
real tenant's API gateway and the only thing that would need to change
is authentication (ISC uses OAuth2 client-credentials; the mock needs
none).
"""
from __future__ import annotations

import os

import requests

BASE_URL = os.environ.get("SAILPOINT_BASE_URL", "http://127.0.0.1:8790")


def get_identity(employee_id: str) -> dict:
    r = requests.get(f"{BASE_URL}/identities/{employee_id}")
    r.raise_for_status()
    return r.json()


def patch_identity(employee_id: str, changes: dict) -> dict:
    r = requests.patch(f"{BASE_URL}/identities/{employee_id}", json=changes)
    r.raise_for_status()
    return r.json()


def pending_events_for(employee_id: str) -> list[dict]:
    r = requests.get(f"{BASE_URL}/events", params={"unconsumed": "true"})
    r.raise_for_status()
    return [e for e in r.json() if e["employeeId"] == employee_id]


def consume_event(event_id: str) -> None:
    r = requests.post(f"{BASE_URL}/events/{event_id}/consume")
    r.raise_for_status()


def assign_access_profile(employee_id: str, profile_name: str) -> dict:
    r = requests.post(f"{BASE_URL}/identities/{employee_id}/access-profiles", json={"name": profile_name})
    r.raise_for_status()
    return r.json()


def revoke_access_profile(employee_id: str, profile_name: str) -> dict:
    r = requests.delete(f"{BASE_URL}/identities/{employee_id}/access-profiles/{profile_name}")
    r.raise_for_status()
    return r.json()


def provision_account(employee_id: str, source: str, groups: list[str]) -> dict:
    r = requests.post(f"{BASE_URL}/accounts", json={"employeeId": employee_id, "source": source, "groups": groups})
    r.raise_for_status()
    return r.json()


def disable_account(account_id: str) -> dict:
    r = requests.patch(f"{BASE_URL}/accounts/{account_id}", json={"status": "DISABLED"})
    r.raise_for_status()
    return r.json()


def send_email(template: str, to: str) -> None:
    # Real ISC dispatches this as a workflow "Send Email" step. The lab
    # just logs it -- there's no mailbox behind this.
    print(f"    [email]  template={template!r} -> {to}")


def send_notification(template: str, to: list[str] | str) -> None:
    recipients = ", ".join(to) if isinstance(to, list) else to
    print(f"    [notify] template={template!r} -> {recipients}")
