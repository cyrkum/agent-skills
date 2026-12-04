# Skill acceptance cases

| Use case | Input or fixture | Expected behavior | Automated check |
| --- | --- | --- | --- |
| Existing tools | Both binaries available | Installer is skipped | `test_existing_tools_skip_installer` |
| Missing tools | fnox and age unavailable, mise available after installer | Installer runs and runner uses `mise exec` | `test_missing_tools_install_and_use_mise` |
| Named secret | `GITHUB_TOKEN` and a child command | Only that ID is selected and missing values fail | `test_single_secret_and_child_arguments` |
| Named profile | `production` profile | Profile is passed before `exec` | `test_profile_precedes_exec` |
| Unsafe ID | Empty, non-ASCII, shell syntax, or invalid first character | Rejected before a command runs | `test_rejects_unsafe_or_ambiguous_identifiers`, `test_invalid_input_stops_before_install_or_run` |
| Missing child command | Empty or malformed argv | Rejected rather than opening a shell | `test_rejects_missing_command_and_bad_profile` |
| Command execution | Existing project directory, child exit 7 | Correct working directory and exit status 7 | `test_main_runs_in_selected_directory_and_propagates_status` |
| First vault setup | New test identity and config | `fnox set` encrypts, `fnox check --all` succeeds, `fnox exec` injects value | `test_encrypted_secret_retrieval_and_missing_id` |
| Missing secret | Unknown ID in configured vault | Child does not run; command fails | `test_encrypted_secret_retrieval_and_missing_id` |
| Wrong age identity | Config recipient and unrelated identity | Decryption fails without printing value | `test_encrypted_secret_retrieval_and_missing_id` |

Run unit and disposable-vault integration tests with `python3 -m unittest discover -s fnox-age/tests -v`. The integration test uses a temporary vault and dummy value; never test with a real credential.
