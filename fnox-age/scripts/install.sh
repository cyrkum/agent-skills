#!/bin/sh
set -eu

if command -v fnox >/dev/null 2>&1 && command -v age-keygen >/dev/null 2>&1; then
    exit 0
fi

if ! command -v mise >/dev/null 2>&1; then
    case "$(uname -s)" in
        Darwin)
            if ! command -v brew >/dev/null 2>&1; then
                echo 'Install Homebrew from https://brew.sh, then rerun this installer.' >&2
                exit 1
            fi
            brew install mise
            ;;
        Linux)
            if ! command -v curl >/dev/null 2>&1; then
                echo 'curl is required to install mise on Linux.' >&2
                exit 1
            fi
            installer="$(mktemp)"
            trap 'rm -f "$installer"' EXIT HUP INT TERM
            curl -fsSL https://mise.run -o "$installer"
            sh "$installer"
            export PATH="$HOME/.local/bin:$PATH"
            ;;
        *)
            echo 'Automatic setup supports macOS and Linux.' >&2
            exit 1
            ;;
    esac
fi

mise use -g fnox age
mise exec -- fnox --version >/dev/null
mise exec -- age-keygen --version >/dev/null
echo 'fnox and age are installed. Configure a vault and age identity before retrieving secrets.'
