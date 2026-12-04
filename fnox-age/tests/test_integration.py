import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


SKILL = Path(__file__).resolve().parents[1]


@unittest.skipUnless(shutil.which("mise"), "mise is required for disposable vault integration")
class DisposableVaultTests(unittest.TestCase):
    def test_encrypted_secret_retrieval_and_missing_id(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            config = root / "config"
            config.mkdir()
            key = config / "age.txt"
            env = os.environ.copy()
            env["FNOX_CONFIG_DIR"] = str(config)
            env.pop("FNOX_AGE_KEY", None)
            env.pop("FNOX_AGE_KEY_FILE", None)

            def tool(*args, input=None):
                return subprocess.run(
                    ["mise", "exec", "--", *args],
                    cwd=root, env=env, input=input, text=True,
                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True,
                )

            tool("age-keygen", "-pq=false", "-o", str(key))
            recipient = tool("age-keygen", "-y", str(key)).stdout.strip()
            (root / "fnox.toml").write_text(
                'default_provider = "age"\n[providers.age]\ntype = "age"\n'
                f'recipients = ["{recipient}"]\n', encoding="utf-8"
            )
            tool("fnox", "set", "TEST_TOKEN", "--provider", "age", input="dummy-test-value\n")
            config_text = (root / "fnox.toml").read_text(encoding="utf-8")
            self.assertNotIn("dummy-test-value", config_text)
            tool("fnox", "check", "--all")

            runner = SKILL / "scripts/use_secret.py"
            check = "import os,sys; sys.exit(0 if os.getenv('TEST_TOKEN') == 'dummy-test-value' else 8)"
            result = subprocess.run(
                [sys.executable, str(runner), "--secret-id", "TEST_TOKEN", "--cwd", str(root), "--", sys.executable, "-c", check],
                env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertNotIn("dummy-test-value", result.stdout + result.stderr)

            missing = subprocess.run(
                [sys.executable, str(runner), "--secret-id", "UNKNOWN_TOKEN", "--cwd", str(root), "--", sys.executable, "-c", "raise RuntimeError('child ran')"],
                env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertNotEqual(missing.returncode, 0)
            self.assertNotIn("child ran", missing.stdout + missing.stderr)

            wrong_key = root / "wrong-age.txt"
            tool("age-keygen", "-pq=false", "-o", str(wrong_key))
            env["FNOX_AGE_KEY_FILE"] = str(wrong_key)
            wrong = subprocess.run(
                [sys.executable, str(runner), "--secret-id", "TEST_TOKEN", "--cwd", str(root), "--", sys.executable, "-c", "raise RuntimeError('child ran')"],
                env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
            )
            self.assertNotEqual(wrong.returncode, 0)
            self.assertNotIn("child ran", wrong.stdout + wrong.stderr)


if __name__ == "__main__":
    unittest.main()
