#!/bin/bash
if ! /usr/bin/xcode-select -p >/dev/null 2>&1; then
    echo "Install Apple’s Command Line Tools, then open the launcher again."
    /usr/bin/xcode-select --install
    exit 1
fi
cd "$(dirname "$0")" || exit 1
exec /usr/bin/python3 -I bb.py "$@"
