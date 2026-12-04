---
name: fnox-age
description: Set up a fnox age vault and identity, or use a named secret from one without exposing its value. Use for fnox age installation, first-time setup, or a task with a secret ID.
---

# fnox + age

Read [the operating guide](references/usage.md) for first-time setup, project selection, troubleshooting, and examples.

1. In the task's project directory, check `fnox --version` and `age-keygen --version`. If either is unavailable, run `scripts/install.sh` and verify both commands afterward. Use `mise exec --` when mise is not activated in the shell.
2. For an authorized local setup, inspect the active shell's startup file (`~/.zshrc` or `~/.bashrc`). Follow [shell setup](references/usage.md#shell-setup): set `FNOX_CONFIG_DIR` to the intended fnox configuration directory and activate mise so `fnox` and `age-keygen` are on `PATH`. Preserve existing entries, avoid duplicates or conflicting settings, and verify in a fresh interactive shell. Never put a private identity in an rc file.
3. For an authorized install or first-time setup, follow [first vault setup](references/usage.md#first-vault-setup): inspect the identity and `$FNOX_CONFIG_DIR/config.toml`, create an identity only if none exists, and ensure the global config has an age provider with that identity's public recipient and `default_provider = "age"`. Preserve existing configs and identities; never replace an identity for existing ciphertext. Create a project `fnox.toml` only when the task requests project-scoped configuration. Verify `fnox config-files`, `fnox check --all`, and `fnox provider test age` from a directory outside any project; setup is incomplete if the global config is missing or any check fails.
4. Treat the secret ID as a fnox key name. Use `fnox exec --only ID --if-missing error -- COMMAND ...` to give only that secret to the intended child process. The included `scripts/use_secret.py` validates the ID, optionally selects a profile, installs missing tools, and invokes this command without a shell. From the project directory: `python3 /path/to/fnox-age/scripts/use_secret.py --secret-id GITHUB_TOKEN -- ./task-command`.
5. Prefer an application's environment variable support. If it needs a different variable name, use a child script to map the fnox variable inside that child process. Do not print, log, interpolate into an outer shell command, or send the value to the model. `fnox get ID` prints the value and should be used only when a task explicitly needs raw bytes and there is a safe, private destination.
6. Report the command's outcome, never the secret. Stop if the ID is unknown, decryption fails, or the consuming program cannot receive the secret safely.

Do not store or retrieve a secret unless the task authorizes it. A matching identity and the appropriate `fnox.toml` are required for retrieval.
