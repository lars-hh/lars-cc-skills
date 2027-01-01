#!/usr/bin/env python3
"""Read cached T3 subscription limits for named local provider instances."""
import argparse
import json
import subprocess
from datetime import datetime, timedelta, timezone

# T3 v0.1.18 omits model scope from some windows. Only these known
# account-wide window IDs can block a start across all models on the account.
ACCOUNT_WINDOWS = {
    "claudeAgent": {"five_hour", "seven_day"},
    "codex": {"primary", "secondary", "individual"},
}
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

    driver = account.get("driver")
    account_windows = ACCOUNT_WINDOWS.get(driver, ()) if isinstance(driver, str) else ()
    fresh = timedelta(0) <= now - checked <= MAX_AGE
    applicable = []
    for window in raw_windows:
        if not isinstance(window, dict):
            continue
        remaining = window.get("remainingPercent")
        window_id = window.get("id")
        if type(remaining) not in (int, float) or not 0 <= remaining <= 100:
            continue
        if not isinstance(window_id, str):
            continue
        raw_reset = window.get("resetsAt")
        reset = timestamp(raw_reset)
        current = fresh and (raw_reset is None or (reset is not None and reset > now))
        account_wide = window_id in account_windows and not window.get("modelIds")
        result["windows"].append({
            "id": window_id,
            "label": window.get("label") if isinstance(window.get("label"), str) else window_id,
            "remainingPercent": remaining,
            "resetsAt": reset.isoformat() if reset is not None else None,
            "current": current,
            "accountWide": account_wide,
        })
        if account_wide:
            applicable.append((current, remaining, reset))

    exhausted = [reset for current, remaining, reset in applicable if current and remaining == 0]
    if exhausted:
        result["state"] = "limited"
        if all(reset is not None for reset in exhausted):
            result["resetsAt"] = max(exhausted).isoformat()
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
