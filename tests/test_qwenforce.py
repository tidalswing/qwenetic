import unittest
from unittest.mock import patch

import qwenforce as q


def call(name="inspect_sample", args=None):
    return {"tool_calls": [{"function": {"name": name, "arguments": {} if args is None else args}}]}


class QwenForceTest(unittest.TestCase):
    def test_offline_budget_evidence(self):
        text = q.sample()
        self.assertIn("Project__c.Budget__c", text)
        self.assertIn("description missing or blank", text)
        self.assertIn("help text", text)
        self.assertIn("force-app/main/default/objects", text)
        self.assertNotIn(str(q.ROOT), text)

    @patch("qwenforce.sample", return_value="test evidence")
    @patch("qwenforce.sf_version", return_value="@salesforce/cli/2.0.0")
    def test_allowed_call(self, cli, report):
        self.assertEqual(q.dispatch(call())["evidence"], "test evidence")
        cli.assert_called_once_with()
        report.assert_called_once_with()

    @patch("qwenforce.sf_version")
    def test_wrong_calls_fail_before_cli(self, cli):
        for message in ({}, {"tool_calls": "invalid"}, {"tool_calls": [None]},
                        call("deploy"), call(args={"target_org": "prod"}),
                        call(args={"command": "sf project deploy start"}),
                        {"tool_calls": call()["tool_calls"] * 2}):
            with self.subTest(message=message), self.assertRaises(ValueError):
                q.dispatch(message)
        cli.assert_not_called()

    @patch("qwenforce.subprocess.run")
    @patch("qwenforce.shutil.which", return_value="/test/bin/sf")
    def test_cli_is_fixed_and_credential_free(self, which, run):
        run.return_value.stdout = "@salesforce/cli/2.161.16 darwin-arm64"
        self.assertEqual(q.sf_version(), "@salesforce/cli/2.161.16")
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["/test/bin/sf", "--version"])
        self.assertEqual(kwargs["cwd"], kwargs["env"]["HOME"])
        self.assertNotEqual(kwargs["env"]["HOME"], str(q.Path.home()))
        self.assertNotIn("SF_ACCESS_TOKEN", kwargs["env"])
        self.assertFalse(kwargs.get("shell", False))

    @patch("qwenforce.shutil.which", return_value=None)
    def test_no_cli_still_allows_sample(self, which):
        result = q.dispatch(call())
        self.assertEqual(result["sf_cli"], "Salesforce CLI not installed")
        self.assertIn("Budget__c", result["evidence"])


if __name__ == "__main__":
    unittest.main()
