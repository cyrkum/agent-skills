import importlib.util
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch


SCRIPT = Path(__file__).resolve().parents[1] / "scripts/use_secret.py"
spec = importlib.util.spec_from_file_location("use_secret", SCRIPT)
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)


class CommandTests(unittest.TestCase):
    def test_single_secret_and_child_arguments(self):
        self.assertEqual(
            module.build_command("GITHUB_TOKEN", ["gh", "auth", "status"]),
            ["fnox", "exec", "--only", "GITHUB_TOKEN", "--if-missing", "error", "--", "gh", "auth", "status"],
        )

    def test_profile_precedes_exec(self):
        self.assertEqual(
            module.build_command("API_KEY", ["./deploy.sh"], "production-us"),
            ["fnox", "-P", "production-us", "exec", "--only", "API_KEY", "--if-missing", "error", "--", "./deploy.sh"],
        )

    def test_rejects_unsafe_or_ambiguous_identifiers(self):
        for value in ("", "A-B", "1TOKEN", "A;echo", "ÁPI", "A B", None):
            with self.subTest(value=value), self.assertRaises(ValueError):
                module.build_command(value, ["true"])

    def test_rejects_missing_command_and_bad_profile(self):
        for child in ([], (), [""], "echo", ["echo", None]):
            with self.subTest(child=child), self.assertRaises(ValueError):
                module.build_command("TOKEN", child)
        with self.assertRaises(ValueError):
            module.build_command("TOKEN", ["true"], "prod;echo")

    @patch.object(module.shutil, "which")
    @patch.object(module.subprocess, "run")
    def test_existing_tools_skip_installer(self, run, which):
        which.side_effect = lambda name: f"/bin/{name}"
        self.assertEqual(module.ensure_tools(), [])
        run.assert_not_called()

    @patch.object(module.shutil, "which")
    @patch.object(module.subprocess, "run")
    def test_missing_tools_install_and_use_mise(self, run, which):
        which.side_effect = lambda name: "/bin/mise" if name == "mise" else None
        self.assertEqual(module.ensure_tools(), ["mise", "exec", "--"])
        run.assert_called_once()
        self.assertEqual(run.call_args.args[0][0], "sh")

    @patch.object(module, "ensure_tools", return_value=[])
    @patch.object(module.subprocess, "run")
    def test_main_runs_in_selected_directory_and_propagates_status(self, run, ensure):
        run.return_value.returncode = 7
        with tempfile.TemporaryDirectory() as directory:
            code = module.main(["--secret-id", "TOKEN", "--cwd", directory, "--", "./consume", "arg with space"])
            self.assertEqual(code, 7)
            self.assertEqual(run.call_args.kwargs["cwd"], Path(directory))
            self.assertEqual(run.call_args.args[0][-2:], ["./consume", "arg with space"])

    @patch.object(module, "ensure_tools")
    def test_invalid_input_stops_before_install_or_run(self, ensure):
        self.assertEqual(module.main(["--secret-id", "BAD;ID", "--", "true"]), 2)
        ensure.assert_not_called()


if __name__ == "__main__":
    unittest.main()
