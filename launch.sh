#!/bin/bash
cd "$HOME" || exit 1
/usr/bin/python3 -I "$(dirname "$0")/bb.py" "$@" || {
    /usr/bin/osascript -e 'display alert "Battle Brothers could not start" message "See ~/Library/Logs/BBLauncher.log for details."'
    exit 1
}
