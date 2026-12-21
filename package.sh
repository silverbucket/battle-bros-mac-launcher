#!/bin/bash
# Embed the Python entry point so players can move the launcher anywhere.
set -eu
cd "$(dirname "$0")"
file="Play Battle Brothers.command"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
{
    sed '/^exec /,$d' "$file"
    echo "exec /usr/bin/python3 -I - \"\$@\" <<'PYTHON_SOURCE'"
    cat bb.py
    echo PYTHON_SOURCE
} > "$tmp/$file"
chmod 755 "$tmp/$file"
/usr/bin/zip -jq "$tmp/launcher.zip" "$tmp/$file"
mv "$tmp/launcher.zip" Battle-Brothers-Launcher.zip
