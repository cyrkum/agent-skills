# fnox + age operating guide

This guide covers first-time vault setup and use of a secret ID. The secret ID is the fnox key name, normally an environment variable such as `GITHUB_TOKEN`. The included runner accepts ASCII letters, digits, and underscores, starting with a letter or underscore.

## Install or verify

Run `fnox --version` and `age-keygen --version`. If either is missing, run `sh /path/to/fnox-age/scripts/install.sh`. The script follows the [fnox recommended mise installation](https://fnox.jdx.dev/guide/installation): on macOS it uses Homebrew to install mise if needed; on Linux it downloads the [official mise installer](https://mise.jdx.dev/installing-mise.html), then uses `mise use -g fnox age`. It installs tools into your user environment. It does not create a key or vault. When mise is not activated in the shell, use `mise exec -- fnox ...` or the included Python runner. Its installer checks both tools using `mise exec`.

## Shell setup

For an authorized local setup, inspect the active shell and its existing startup file before editing it. Use `~/.zshrc` for Zsh or `~/.bashrc` for Bash. Preserve existing content and any working custom `FNOX_CONFIG_DIR` or mise activation; add only missing settings once. `FNOX_CONFIG_DIR` identifies the directory containing the default `age.txt`, not the private key itself. For the default vault identity, add the following to the appropriate rc file, using `zsh` or `bash` to match the shell:

```sh
export FNOX_CONFIG_DIR="$HOME/.config/fnox"
eval "$(/absolute/path/to/mise activate zsh)"
```

Use the actual absolute path returned by `command -v mise` so activation works before other PATH setup. Mise activation adds the selected fnox and age binary directories to `PATH` without pinning versions in the rc file. Do not write `FNOX_AGE_KEY` or private identity contents to an rc file. After editing, launch a fresh interactive shell and verify `FNOX_CONFIG_DIR`, `command -v fnox`, `command -v age-keygen`, and both version commands. Noninteractive scripts can continue using `mise exec --`.

## First vault setup

For an authorized install or setup request, first make fnox usable from any directory. The global config is `$FNOX_CONFIG_DIR/config.toml` (normally `~/.config/fnox/config.toml`); a project `fnox.toml` is loaded only in that project's directory tree. Inspect the global config and identity before writing. Never overwrite an existing config or generate a replacement identity for existing ciphertext. Follow the [global config rules](https://fnox.jdx.dev/guide/config-files) and [age provider guide](https://fnox.jdx.dev/providers/age).

1. Check whether `$FNOX_CONFIG_DIR/age.txt` exists without displaying its contents. If absent and no configured vault needs an existing identity, set `umask 077`, create `$FNOX_CONFIG_DIR` with mode `700`, and run `age-keygen -pq=false -o "$FNOX_CONFIG_DIR/age.txt"` without shell tracing or capturing private-key output. Confirm the identity file has mode `600`. If it already exists, reuse it; do not replace it or change its contents. Keep a secure backup of the private file outside the repository. The tested fnox 1.51.0 and age 1.4.0 combination failed to parse a default post quantum identity, so this guide uses a classic age key for first setup.
2. Derive the **public** recipient with `age-keygen -y "$FNOX_CONFIG_DIR/age.txt"`. For an absent global config, create `$FNOX_CONFIG_DIR/config.toml` with the following structure, replacing `age1...` with the derived public recipient. Use a restricted temporary file and an exclusive atomic write so an existing config cannot be overwritten. If a global config exists, inspect and preserve its providers and secrets; reconcile compatible settings without replacing ciphertext or recipients. Stop if its age identity cannot be recovered or its configuration cannot be safely reconciled. Never place the private identity in a config file.

   ```toml
   default_provider = "age"

   [providers.age]
   type = "age"
   recipients = ["age1..."]
   ```

3. From a directory outside any project, run `fnox config-files` and confirm it lists `$FNOX_CONFIG_DIR/config.toml`. Run `fnox check --all` and `fnox provider test age`, then inspect the global config to confirm `default_provider = "age"`, `type = "age"`, and only public recipients. An empty vault warns that no secrets are defined; that warning is expected. The provider test checks age without storing a secret. The private identity stays in `$FNOX_CONFIG_DIR/age.txt`, outside version control.
4. Create a project `fnox.toml` only when the task explicitly requests a project vault. Check for an existing project config first and preserve it. Project configs override global settings when fnox runs in their directory tree. Gitignore `fnox.local.toml` and `.fnox.local.toml` if personal overrides are used.
5. Only when the task authorizes storing a value, use a hidden prompt such as `fnox set GITHUB_TOKEN --global --provider age` for a machine-wide secret, or omit `--global` for a requested project secret. Verify the age provider first: a missing default provider can cause plaintext storage. Do not place a plaintext value directly into a config file or a command argument.

For a second machine, generate a separate identity there, add its public recipient to the provider's `recipients`, and reencrypt existing secrets using the [age provider procedure](https://fnox.jdx.dev/providers/age). Do not replace the original recipient until existing authorized machines are accounted for. Classic `age1...` and post quantum `age1pq1...` recipients cannot share one ciphertext; follow the provider's migration instructions before mixing key types.

## Agent workflow from a secret ID

1. Use the project directory supplied by the mission. Run `fnox config-files` there to see which config fnox will load. If no config or the wrong config appears, locate the correct project or ask for it. fnox searches the current directory, its parents, and global config; nearer files can override secrets ([config file rules](https://fnox.jdx.dev/guide/config-files)).
2. Choose the profile only if the mission names one. Check `fnox list --sources` for the ID, without values. If the identity is unavailable, ask the user to make the existing key available. fnox normally reads `~/.config/fnox/age.txt`; its [age provider page](https://fnox.jdx.dev/providers/age) documents other locations and lookup order.
3. Execute the task command with only the named secret. In the project directory:

   ```sh
   python3 /path/to/fnox-age/scripts/use_secret.py --secret-id GITHUB_TOKEN -- gh auth status
   ```

   For a named profile:

   ```sh
   python3 /path/to/fnox-age/scripts/use_secret.py --secret-id GITHUB_TOKEN --profile production -- ./deploy.sh
   ```

   The runner validates the ID, installs missing tools, and invokes `fnox exec --only GITHUB_TOKEN --if-missing error -- ...`. `--only` limits resolved secrets; `--if-missing error` makes a missing value fail. It returns the child command's exit status. The value is available to the child under its fnox ID, and is never loaded into the runner. The child command must actually support that environment variable.
4. If the consumer expects another variable name, use a short child script that copies the value within the child process. Keep that script's output free of the value. If the consumer requires a file, use fnox's `as_file` feature and pass the resulting path to the consumer; see [running commands](https://fnox.jdx.dev/guide/running-commands.html).
5. Report whether the command succeeded. If a secret is missing, the identity cannot decrypt, or the consumer would expose it, stop and describe the condition without showing any secret value.

`fnox get ID` prints plaintext to stdout. Avoid it in agent tool calls, command substitution, logs, prompts, or chat. `fnox exec --redact` can filter accidental plaintext in piped output, but [redaction has limitations](https://fnox.jdx.dev/cli/exec.html); the consumer should not print secrets at all. Never run `env`, `set`, or debug tracing inside a secret-bearing child process.

## Troubleshooting

| Symptom | Check |
| --- | --- |
| `fnox` or `age-keygen` not found after install | Run `mise exec -- fnox --version` and `mise exec -- age-keygen --version`. Activate mise for interactive use, or use the runner. |
| No configuration file outside a project | Create or repair `$FNOX_CONFIG_DIR/config.toml` using first vault setup, then verify from an unrelated directory. A project `fnox.toml` does not make fnox globally ready. |
| Secret ID not found | Confirm project directory with `fnox config-files`; inspect names with `fnox list --sources`; check the requested profile. |
| Decryption fails | Confirm that the existing identity matches one of the public recipients. Keep the private key outside the repository. |
| Child sees no variable | Confirm the secret's `env` setting permits `fnox exec`; `env = false` intentionally prevents injection. |
| Command printed a value | Stop sharing that output, remove it from logs where possible, and rotate the exposed credential through the owning service. |

## Official references

- [fnox installation](https://fnox.jdx.dev/guide/installation)
- [fnox quick start](https://fnox.jdx.dev/guide/quick-start)
- [fnox age provider](https://fnox.jdx.dev/providers/age)
- [fnox exec reference](https://fnox.jdx.dev/cli/exec.html)
- [fnox get reference](https://fnox.jdx.dev/cli/get.html)
- [fnox config file rules](https://fnox.jdx.dev/guide/config-files)
- [mise installation](https://mise.jdx.dev/installing-mise.html)
