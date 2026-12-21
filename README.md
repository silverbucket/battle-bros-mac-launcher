# Battle Brothers launcher for CrossOver on Mac

Experimental launcher for the Steam edition of Battle Brothers. It runs the game
with a private copy of CrossOver's Wine runtime. Your installed CrossOver app,
Steam installation, bottle settings and game files stay in place. The game
uses your usual Documents folder and saves.

## Run

1. Install Battle Brothers in Windows Steam through CrossOver. Start Steam in
   that bottle and sign in. Close any failed Battle Brothers launch.
2. Install Apple's Command Line Tools with `xcode-select --install` if needed.
3. Extract the source ZIP. Keep the launcher and bb.py together. In Terminal,
   type `cd `, drag the extracted folder into Terminal and press Return. Run

   ```sh
   /usr/bin/python3 bb.py --check
   /usr/bin/python3 bb.py
   ```

You can also double-click **Play Battle Brothers.command** if macOS permits.
Leave Terminal open while playing. Use the launcher each time. Steam's Play
button still starts the original runtime.

The first run downloads a pinned source file from GitHub, verifies its SHA-256,
extracts only the C library source, compiles it, and signs the two private
graphics files locally. The downloaded shell script is never run. Allow about
1 GB of free space on APFS. Later launches reuse the local build.
Use `--prepare` to build without launching. The offline `--check` verifies
the game path and driver fingerprint only.

The defaults are /Applications/CrossOver.app and the Steam bottle. For example,
to select a different bottle and a custom Steam library on C, run

```sh
/usr/bin/python3 bb.py --bottle "My Games" \
  --game "Games/steamapps/common/Battle Brothers/win32/BattleBrothers.exe"
```

Use `--app "$HOME/Applications/CrossOver.app"` for a per-user installation.
Only bottle-local C drive paths are supported.

## What has been tested

Apple M4 Pro, macOS 26.7.3, CrossOver 26.3, Steam game 1.5.2.3.
The stock runtime created an OpenGL 2.1 context for a 3.3 compatibility
request. The private runtime rendered the title screen and New Campaign
selector with text and artwork. Combat, long sessions, Steam Cloud sync,
achievements and other machines remain unverified. Back up important saves
before testing. This is an unofficial preview.

Only the tested stock winemac.so fingerprint is accepted. Even a different
build of 26.3 may fail the check. For an unsupported version, report the
printed driver hash, CrossOver version, Mac model and game version. Do not
replace the expected hash to bypass the check. A new build needs independent
validation of the instruction locations and a launch test.

If the game stalls, check the last entries in
`~/Documents/Battle Brothers/log.html`. A successful startup passes
“Finished setting video mode” and lists an Apple renderer. Avoid posting
personal paths or full logs publicly. For display issues, try a windowed
resolution in the game's video options.

## Removal and rebuilding

Quit the game. In Finder use Go → Go to Folder and enter
`~/Library/Application Support/Battle Brothers Launcher`. Move that folder
to the Trash to clear the private runtime. Run the launcher again to rebuild,
or delete the extracted launcher folder to uninstall. No registry rollback
or Steam file verification is required.

## How it works and credits

[MantasMikal's OpenGL workaround](https://gist.github.com/MantasMikal/6845c01c8f1365791879991204eacdc7)
provides the compatibility library and identified the driver changes. The
library adapts shaders, textures and legacy drawing calls to Apple's OpenGL
core profile. This launcher applies the changes to a local runtime copy and
loads the library relative to that driver. It starts the game directly in
the existing bottle with Steam app ID 365360. No bottle-wide overrides are
installed. [bbmacpatch](https://github.com/mackybeltran/bbmacpatch) documents
the original problem and explores a Mesa route.

Distribute only the launcher source. The upstream gist has no explicit license
in the reviewed script. Obtain permission before bundling its code or compiled
library. Never upload the generated runtime, game files, logs or saves.

Run the offline tests with `/usr/bin/python3 -m unittest -v`.
