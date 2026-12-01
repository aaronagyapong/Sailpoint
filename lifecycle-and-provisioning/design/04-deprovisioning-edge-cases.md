# Deprovisioning Edge Cases

Straightforward terminations are easy to get right. These are the cases that actually break naive implementations.

## 1. Termination for cause vs. standard termination

- **Standard termination:** disable accounts immediately on the termination date, delete after a 30-day retention window (covers final payroll/benefits processing that may still need account references). This is Michael Fowler's (E-30788) path when he leaves Administrators and User.
- **Termination for cause:** disable *and* revoke sessions/tokens immediately, skip the retention window where policy allows, notify IT security directly rather than through the standard Leaver notification. This needs its own HR flag — it cannot be inferred from `terminationDate` alone. Given Michael Fowler holds scoped admin rights, his termination path is exactly the case where that flag matters most — a standard 30-day-delayed deletion would leave an ex-admin's scoped Help Desk Administrator role technically revoked but the account itself still sitting active-adjacent for a month.

## 2. Leave of absence exceeding the policy window

LOA disables accounts but intentionally preserves access profile assignments, on the assumption the person returns. If LOA extends past a policy threshold (e.g. 180 days) without a return date, the identity should be escalated to HR for a status decision rather than silently converted to Terminated — an unannounced access-removal for someone still technically employed is its own risk.

## 3. Rehire

Two failure modes to avoid:
- **Treating a rehire as a brand-new identity** — loses certification/audit history and risks re-creating duplicate accounts the old ones were never cleaned up from.
- **Reactivating the old identity but re-granting the old access** — the rehire should run through the *current* Joiner logic against their new job/department, not a replay of what they had before.

Example: if John Peterson (E-20156) left Finance and Accounting and was rehired a year later into Engineering, the correct behavior reactivates his original identity record (preserving his E-20156 history) but provisions Engineering access from scratch — not a restoration of his old Finance and Accounting group membership.

## 4. Orphaned / uncorrelated accounts

Accounts that exist in a target system (AD, Epic, the SaaS app) but don't correlate to any identity. These aren't rare — they come from manual account creation outside the IAM process, failed correlation due to a data mismatch, or an identity being purged while its accounts weren't fully cleaned up. These are tracked as a standing exception report rather than silently ignored, since an orphaned account with standing access is exactly the kind of thing an access review is supposed to catch and usually doesn't.

## 5. Contractor → employee conversion

A change in `employeeType` (not just department/title) needs its own re-evaluation path, since contractor and employee birthright access sets are typically different populations entirely, not a subset/superset of each other.

## 6. Manager change mid-process

If a Mover or Leaver workflow is mid-flight (e.g. waiting on manager approval for a requestable access profile) when the employee's manager changes, the pending approval should re-route to the new manager rather than either stall indefinitely or get approved by someone who is no longer accountable for that person's access.
