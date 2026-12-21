#!/bin/bash
set -eu
cd "$(dirname "$0")"
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
app="$tmp/BBLauncher.app"
/usr/bin/osacompile -o "$app" BBLauncher.applescript
/usr/bin/plutil -replace CFBundleIdentifier -string net.silverbucket.bblauncher "$app/Contents/Info.plist"
/usr/bin/plutil -replace CFBundleShortVersionString -string 0.2.0 "$app/Contents/Info.plist"
/usr/bin/plutil -replace CFBundleVersion -string 2 "$app/Contents/Info.plist"
cp bb.py launch.sh "$app/Contents/Resources/"
/usr/bin/codesign --force --sign - "$app"
/usr/bin/codesign --verify --strict "$app"
/usr/bin/ditto -c -k --keepParent "$app" "$tmp/BBLauncher.zip"
mv "$tmp/BBLauncher.zip" BBLauncher.zip
