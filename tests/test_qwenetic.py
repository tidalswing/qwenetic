import contextlib
import io
import unittest
from unittest.mock import patch

import qwenetic as q


def call(name="inspect_sample", args=None):
    return {"tool_calls": [{"function": {"name": name, "arguments": {} if args is None else args}}]}


class QweneticTest(unittest.TestCase):
    def test_offline_budget_evidence(self):
        text = q.sample()
        self.assertIn("Project__c.Budget__c", text)
        self.assertIn("description missing or blank", text)
        self.assertIn("help text", text)
        self.assertIn("force-app/main/default/objects", text)
        self.assertNotIn(str(q.ROOT), text)

    @patch("qwenetic.sample", return_value="test evidence")
    @patch("qwenetic.sf_version", return_value="@salesforce/cli/2.0.0")
    def test_allowed_call(self, cli, report):
        self.assertEqual(q.dispatch(call())["evidence"], "test evidence")
        cli.assert_called_once_with()
        report.assert_called_once_with()

    @patch("qwenetic.sf_version")
    def test_wrong_calls_fail_before_cli(self, cli):
        for message in ({}, {"tool_calls": "invalid"}, {"tool_calls": [None]},
                        call("deploy"), call(args={"target_org": "prod"}),
                        call(args={"command": "sf project deploy start"}),
                        {"tool_calls": call()["tool_calls"] * 2}):
            with self.subTest(message=message), self.assertRaises(ValueError):
                q.dispatch(message)
        cli.assert_not_called()

    @patch("qwenetic.sys.platform", "darwin")
    @patch("qwenetic.subprocess.run")
    @patch("qwenetic.shutil.which", return_value="/test/bin/sf")
    def test_cli_is_fixed_and_credential_free(self, which, run):
        run.return_value.stdout = "@salesforce/cli/2.161.16 darwin-arm64"
        self.assertEqual(q.sf_version(), "@salesforce/cli/2.161.16")
        args, kwargs = run.call_args
        self.assertEqual(args[0], ["/test/bin/sf", "--version"])
        self.assertEqual(kwargs["cwd"], kwargs["env"]["HOME"])
        self.assertNotEqual(kwargs["env"]["HOME"], str(q.Path.home()))
        self.assertNotIn("SF_ACCESS_TOKEN", kwargs["env"])
        self.assertFalse(kwargs.get("shell", False))

    @patch("qwenetic.sys.platform", "darwin")
    @patch("qwenetic.shutil.which", return_value=None)
    def test_no_cli_still_allows_sample(self, which):
        result = q.dispatch(call())
        self.assertEqual(result["sf_cli"], "Salesforce CLI not installed")
        self.assertIn("Budget__c", result["evidence"])


    @patch("qwenetic.sys.platform", "darwin")
    @patch("qwenetic.shutil.which", return_value="/test/bin/sf")
    @patch("qwenetic.subprocess.run")
    def test_unhealthy_cli_is_optional(self, run, which):
        for error in (OSError(), q.subprocess.TimeoutExpired(["sf"],20),
                      q.subprocess.CalledProcessError(1,["sf"])):
            with self.subTest(error=error):
                run.side_effect=error
                self.assertEqual(q.sf_version(), "Salesforce CLI version check unavailable")
        run.side_effect=None
        run.return_value.stdout="not a Salesforce CLI version"
        self.assertEqual(q.sf_version(), "Salesforce CLI version check unavailable")

    @patch("qwenetic.sys.platform", "win32")
    @patch("qwenetic.shutil.which")
    def test_cli_not_attempted_outside_mac(self, which):
        self.assertIn("not enabled", q.sf_version())
        which.assert_not_called()


    @patch("qwenetic.sys.argv", ["qwenetic.py", "--model", "qwen3.6:latest"])
    @patch("qwenetic.ollama", side_effect=OSError("Ollama unavailable"))
    def test_first_model_failure_still_outputs_evidence(self, ollama):
        out=io.StringIO()
        with contextlib.redirect_stdout(out), self.assertRaises(OSError):
            q.main()
        self.assertIn("Project__c.Budget__c",out.getvalue())
        self.assertIn("description missing or blank",out.getvalue())


if __name__ == "__main__":
    unittest.main()
