#!/usr/bin/env python3
"""Read cached T3 subscription limits for named local provider instances."""
import argparse
import json
import subprocess
from datetime import datetime, time, timedelta, timezone

# T3 v0.1.18 omits model scope from some windows. Only these known
# account-wide window IDs can block a start across all models on the account.
ACCOUNT_WINDOWS = {
    "claudeAgent": ("five_hour", "seven_day"),
    "codex": ("primary", "secondary"),
}
SPEND_WINDOWS = {"claudeAgent": "monthly_spend", "codex": "individual"}
MAX_AGE = timedelta(minutes=15)


def timestamp(value):
    if isinstance(value, str):
        try:
            result = datetime.fromisoformat(value.replace("Z", "+00:00"))
        except ValueError:
            return None
        if result.tzinfo is not None:
            return result
    return None


def account_limits(account, now):
    result = {"state": "unknown", "checkedAt": None, "resetsAt": None, "windows": []}
    limits = account.get("limits")
    if not isinstance(limits, dict):
        return result

    checked = timestamp(limits.get("checkedAt"))
    if checked is None:
        return result
    result["checkedAt"] = checked.isoformat()
    raw_windows = limits.get("windows")
    if not isinstance(raw_windows, list):
        return result
    windows = [window for window in raw_windows if isinstance(window, dict)]

    driver = account.get("driver")
    account_windows = ()
    if isinstance(driver, str) and driver in ACCOUNT_WINDOWS:
        account_windows = ACCOUNT_WINDOWS[driver]
        # T3 uses the spend window only in the absence of subscription windows.
        if not any(window.get("id") in account_windows for window in windows):
            account_windows = (SPEND_WINDOWS[driver],)

    fresh = timedelta(0) <= now - checked <= MAX_AGE
    applicable = []
    for window in windows:
        window_id = window.get("id")
        if not isinstance(window_id, str):
            continue
        remaining = window.get("remainingPercent")
        used = window.get("usedPercent")
        remaining_known = type(remaining) in (int, float) and 0 <= remaining <= 100
        used_known = type(used) in (int, float) and 0 <= used <= 100
        raw_reset = window.get("resetsAt")
        reset = timestamp(raw_reset)
        reset_current = raw_reset is None or (reset is not None and reset > now)
        scopes = (window.get("modelIds"), window.get("providerIds"))
        scope_known = all(
            scope is None or (
                isinstance(scope, list) and all(isinstance(item, str) for item in scope)
            )
            for scope in scopes
        )
        overage = window.get("overageAllowed")
        overage_known = overage is None or type(overage) is bool
        current = fresh and remaining_known and used_known and reset_current and scope_known and overage_known
        account_wide = window_id in account_windows and all(scope is None for scope in scopes)
        if window_id in account_windows and (account_wide or not scope_known) and overage is not True:
            applicable.append((current, used, reset))
        if remaining_known:
            result["windows"].append({
                "id": window_id,
                "label": window.get("label") if isinstance(window.get("label"), str) else window_id,
                "remainingPercent": remaining,
                "resetsAt": reset.isoformat() if reset is not None else None,
                "current": current,
                "accountWide": account_wide,
            })

    # The displayed remaining percentage can round down to zero before exhaustion.
    exhausted = [reset for current, used, reset in applicable if current and used == 100]
    if exhausted:
        result["state"] = "limited"
        latest_reset = max((reset for reset in exhausted if reset is not None), default=None)
        if latest_reset is not None:
            # An unknown reset holds in the ledger through the local day of the check.
            next_day = checked.astimezone().date() + timedelta(days=1)
            unknown_end = datetime.combine(next_day, time.min).astimezone()
            if None not in exhausted or latest_reset >= unknown_end:
                result["resetsAt"] = latest_reset.isoformat()
    elif applicable and all(current for current, _, _ in applicable):
        result["state"] = "available"
    return result


def read_limits(environment, instances, now=None):
    try:
        completed = subprocess.run(
            ["t3", "usage", "limits"], capture_output=True, text=True, timeout=8, check=True
        )
        payload = json.loads(completed.stdout)
        accounts = payload.get("accounts") if isinstance(payload, dict) else None
    except (OSError, ValueError, subprocess.SubprocessError):
        accounts = None

    if now is None:
        now = datetime.now(timezone.utc)

    result = {}
    for instance in instances:
        expected_id = f"{environment}:{instance}"
        matches = [
            account for account in (accounts if isinstance(accounts, list) else [])
            if isinstance(account, dict) and account.get("id") == expected_id
        ]
        result[instance] = account_limits(matches[0] if len(matches) == 1 else {}, now)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("environment", help="local T3 environment ID")
    parser.add_argument("instances", nargs="+", help="allowed provider instance IDs on this host")
    args = parser.parse_args()
    print(json.dumps(read_limits(args.environment, args.instances)))


if __name__ == "__main__":
    main()
