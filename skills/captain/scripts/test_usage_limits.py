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
    return {"id": window_id, "label": "Weekly", "remainingPercent": remaining, "resetsAt": reset}


def account(*windows, checked="2027-01-01T11:55:00Z", environment=ENVIRONMENT):
    return {
        "id": f"{environment}:{ACCOUNT}",
        "driver": "codex",
        "email": "private@example.invalid",
        "limits": {"checkedAt": checked, "windows": list(windows)},
    }


class UsageLimitsTest(unittest.TestCase):
    def read(self, *accounts):
        with patch("usage_limits.subprocess.run") as run:
            run.return_value.stdout = json.dumps({"cached": True, "accounts": list(accounts)})
            result = usage_limits.read_limits(ENVIRONMENT, [ACCOUNT], NOW)
            self.assertEqual(run.call_args.args[0], ["t3", "usage", "limits"])
            self.assertTrue(run.call_args.kwargs["check"])
        self.assertNotIn("private@example.invalid", json.dumps(result))
        return result[ACCOUNT]

    def test_multiple_exhausted_windows_reset_at_the_last_reset(self):
        result = self.read(account(window(), window("individual", reset="2027-01-02T10:00:00Z")))
        self.assertEqual(result["state"], "limited")
        self.assertEqual(result["resetsAt"], "2027-01-02T10:00:00+00:00")
        self.assertEqual(len(result["windows"]), 2)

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
