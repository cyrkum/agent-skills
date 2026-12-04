#!/usr/bin/env python3
"""Run a task command with exactly one selected fnox secret."""

import argparse
from pathlib import Path
import shutil
import subprocess
import sys


def _valid_name(value):
    return (
        isinstance(value, str)
        and bool(value)
        and value[0] in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_"
        and all(ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789" for ch in value)
    )


def _valid_profile(value):
    return (
        isinstance(value, str)
        and bool(value)
        and value[0] in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789_"
        and all(ch in "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz_0123456789-" for ch in value)
    )


def build_command(secret_id, child_argv, profile=None):
    """Build an argv vector; no secret value enters Python or the outer shell."""
    if not _valid_name(secret_id):
        raise ValueError("secret ID must match ASCII [A-Za-z_][A-Za-z0-9_]*")
    if not isinstance(child_argv, (list, tuple)) or not child_argv or any(
        not isinstance(arg, str) or not arg for arg in child_argv
    ):
        raise ValueError("child command must contain nonempty string arguments")
    if profile is not None and not _valid_profile(profile):
        raise ValueError("profile must contain ASCII letters, digits, underscores, or hyphens")
    command = ["fnox"]
    if profile is not None:
        command.extend(["-P", profile])
    command.extend(["exec", "--only", secret_id, "--if-missing", "error", "--"])
    command.extend(child_argv)
    return command


def ensure_tools():
    if shutil.which("fnox") and shutil.which("age-keygen"):
        return []
    installer = Path(__file__).with_name("install.sh")
    subprocess.run(["sh", str(installer)], check=True)
    if shutil.which("fnox") and shutil.which("age-keygen"):
        return []
    if shutil.which("mise"):
        return ["mise", "exec", "--"]
    local_mise = Path.home() / ".local/bin/mise"
    if local_mise.is_file():
        return [str(local_mise), "exec", "--"]
    raise RuntimeError("fnox or age-keygen is still unavailable; check mise installation")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--secret-id", required=True)
    parser.add_argument("--profile")
    parser.add_argument("--cwd", type=Path, default=Path.cwd())
    parser.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args(argv)
    child = args.command[1:] if args.command[:1] == ["--"] else args.command
    try:
        command = build_command(args.secret_id, child, args.profile)
        if not args.cwd.is_dir():
            raise ValueError("project directory does not exist")
        prefix = ensure_tools()
        return subprocess.run(prefix + command, cwd=args.cwd, check=False).returncode
    except (ValueError, RuntimeError, subprocess.CalledProcessError) as error:
        print(f"fnox-age: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
