import json
import subprocess
import unittest
from datetime import datetime, timezone
from unittest.mock import patch

import usage_limits


NOW = datetime(2027, 1, 1, 12, tzinfo=timezone.utc)
ENVIRONMENT = "test-host"
ACCOUNT = "test-account"


def window(window_id="primary", remaining=0, reset="2027-01-01T14:00:00Z"):
    return {
        "id": window_id,
        "label": "Weekly",
        "remainingPercent": remaining,
        "usedPercent": 100 - remaining,
        "resetsAt": reset,
    }


def account(*windows, checked="2027-01-01T11:55:00Z", environment=ENVIRONMENT, driver="codex"):
    return {
        "id": f"{environment}:{ACCOUNT}",
        "driver": driver,
        "email": "private@example.invalid",
        "limits": {"checkedAt": checked, "windows": list(windows)},
    }


class UsageLimitsTest(unittest.TestCase):
    def read(self, *accounts, now=NOW):
        with patch("usage_limits.subprocess.run") as run:
            run.return_value.stdout = json.dumps({"cached": True, "accounts": list(accounts)})
            result = usage_limits.read_limits(ENVIRONMENT, [ACCOUNT], now)
            self.assertEqual(run.call_args.args[0], ["t3", "usage", "limits"])
            self.assertTrue(run.call_args.kwargs["check"])
        self.assertNotIn("private@example.invalid", json.dumps(result))
        return result[ACCOUNT]

    def test_multiple_exhausted_windows_reset_at_the_last_reset(self):
        result = self.read(account(window(), window("secondary", reset="2027-01-02T10:00:00Z")))
        self.assertEqual(result["state"], "limited")
        self.assertEqual(result["resetsAt"], "2027-01-02T10:00:00+00:00")
        self.assertEqual(len(result["windows"]), 2)

    def test_codex_credit_window_is_only_enforced_without_subscription_windows(self):
        credit_window = window("individual")
        for window_id in ("primary", "secondary"):
            with self.subTest(window_id=window_id):
                result = self.read(account(window(window_id, remaining=9), credit_window))
                self.assertEqual(result["state"], "available")
                self.assertFalse(result["windows"][1]["accountWide"])
        self.assertEqual(self.read(account(credit_window))["state"], "limited")

    def test_rounded_zero_is_not_exhaustion(self):
        weekly = {**window("seven_day"), "usedPercent": 99.6}
        result = self.read(account(weekly, driver="claudeAgent"))
        self.assertEqual(result["windows"][0]["remainingPercent"], 0)
        self.assertEqual(result["state"], "available")

    def test_malformed_account_window_is_unknown(self):
        weekly = {**window("seven_day"), "usedPercent": None}
        session = window("five_hour", remaining=40)
        self.assertEqual(self.read(account(session, weekly, driver="claudeAgent"))["state"], "unknown")

    def test_overage_window_cannot_block_a_start(self):
        result = self.read(account(window(remaining=9), {**window("secondary"), "overageAllowed": True}))
        self.assertEqual(result["state"], "available")

    def test_claude_monthly_window_is_only_enforced_without_subscription_windows(self):
        monthly = window("monthly_spend", reset=None)
        for window_id in ("five_hour", "seven_day"):
            with self.subTest(window_id=window_id):
                result = self.read(account(window(window_id, remaining=40), monthly, driver="claudeAgent"))
                self.assertEqual(result["state"], "available")
                self.assertFalse(result["windows"][1]["accountWide"])
        self.assertEqual(self.read(account(monthly, driver="claudeAgent"))["state"], "limited")

    def test_explicit_scope_cannot_block_the_whole_account(self):
        for scope in ({"providerIds": ["provider-x"]}, {"modelIds": []}):
            with self.subTest(scope=scope):
                result = self.read(account({**window(), **scope}))
                self.assertEqual(result["state"], "unknown")
                self.assertFalse(result["windows"][0]["accountWide"])

    def test_malformed_scope_or_overage_makes_an_account_window_unknown(self):
        for metadata in ({"providerIds": {}}, {"modelIds": [5]}, {"overageAllowed": "false"}):
            with self.subTest(metadata=metadata):
                primary = {**window(), **metadata}
                self.assertEqual(self.read(account(primary, window("secondary", remaining=40)))["state"], "unknown")

    def test_mixed_resets_keep_whichever_block_lasts_later(self):
        checked = datetime(2027, 1, 1, 11, 55).astimezone()
        now = datetime(2027, 1, 1, 12).astimezone()
        session_reset = datetime(2027, 1, 1, 18).astimezone()
        weekly_reset = datetime(2027, 1, 2, 10).astimezone()
        for reset, expected in ((session_reset, None), (weekly_reset, weekly_reset.isoformat())):
            with self.subTest(reset=reset):
                result = self.read(
                    account(window(reset=None), window("secondary", reset=reset.isoformat()),
                            checked=checked.isoformat()),
                    now=now,
                )
                self.assertEqual(result["state"], "limited")
                self.assertEqual(result["resetsAt"], expected)

    def test_unknown_reset_from_yesterday_cannot_restore_an_expired_block(self):
        checked = datetime(2027, 1, 1, 23, 59, 30).astimezone()
        now = datetime(2027, 1, 2, 0, 1).astimezone()
        weekly_reset = datetime(2027, 1, 2, 10).astimezone().isoformat()
        unknown = window(reset=None)
        result = self.read(account(unknown, checked=checked.isoformat()), now=now)
        self.assertEqual(result["state"], "unknown")
        mixed = account(unknown, window("secondary", reset=weekly_reset), checked=checked.isoformat())
        result = self.read(mixed, now=now)
        self.assertEqual(result["state"], "limited")
        self.assertEqual(result["resetsAt"], weekly_reset)

    def test_limit_with_no_reset_is_known_but_wait_time_is_unknown(self):
        self.assertIsNone(self.read(account(window(reset=None)))["resetsAt"])
        self.assertEqual(self.read(account(window(reset=None)))["state"], "limited")

    def test_missing_stale_passed_reset_and_other_host_are_unknown(self):
        cases = [
            (),
            (account(),),
            (account(window(), checked="2027-01-01T11:32:00Z"),),
            (account(window(reset="2027-01-01T11:59:00Z")),),
            (account(window(), environment="other-host"),),
            (account(window()), account(window())),
        ]
        for accounts in cases:
            with self.subTest(accounts=accounts):
                self.assertEqual(self.read(*accounts)["state"], "unknown")

    def test_a_model_specific_window_does_not_block_the_whole_account(self):
        result = self.read(account(window(remaining=42), {**window("model"), "modelIds": ["model-x"]}))
        self.assertEqual(result["state"], "available")
        self.assertEqual(result["windows"][1]["remainingPercent"], 0)

    def test_unrecognized_window_alone_cannot_mark_account_available_or_limited(self):
        result = self.read(account(window("unknown")))
        self.assertEqual(result["state"], "unknown")
        self.assertEqual(result["windows"][0]["remainingPercent"], 0)

    def test_cli_failure_is_unknown(self):
        for error in (FileNotFoundError(), subprocess.TimeoutExpired("t3", 8)):
            with self.subTest(error=error), patch("usage_limits.subprocess.run", side_effect=error):
                self.assertEqual(
                    usage_limits.read_limits(ENVIRONMENT, [ACCOUNT], NOW)[ACCOUNT]["state"],
                    "unknown",
                )


if __name__ == "__main__":
    unittest.main()
