"""Build and launch a private CrossOver runtime for Battle Brothers."""
import argparse
import hashlib
import os
from pathlib import Path
import plistlib
import subprocess
import sys
import tempfile

SUPPORT = Path.home() / "Library/Application Support"
CACHE = SUPPORT / "Battle Brothers Launcher"
RUNTIME = Path("Contents/SharedSupport/CrossOver")
UNIX = Path("lib/wine/x86_64-unix")
GAME = Path("Program Files (x86)/Steam/steamapps/common/Battle Brothers/win32/BattleBrothers.exe")
DRIVER_SHA = "a46e1c63a5096210626d64ef6c62ddea7632f95dbcf437b1a3bf006d43dcf532"
# MantasMikal's compatibility facade. Never execute the downloaded shell script.
SOURCE = ("https://gist.githubusercontent.com/MantasMikal/6845c01c8f1365791879991204eacdc7/"
          "raw/1d3225fbb40c11b2b616b5a6ce7e5f5780a0c5d3/patch-battle-brothers-macos.sh")
SOURCE_SHA = "39d5bf11454606c66464db20e8867b8462375b30766afc1f2447df451b02ecca"
FRAMEWORK = b"/System/Library/Frameworks/OpenGL.framework/OpenGL"
FACADE = b"@loader_path/bbgl.dylib"


def verify(data, expected, name):
    actual = hashlib.sha256(data).hexdigest()
    if actual != expected:
        raise ValueError(f"Unrecognized {name} (SHA-256 {actual}). Stopping without patching.")


def patch(data):
    verify(data, DRIVER_SHA, "CrossOver driver")
    # Use a core context, include its pixel format attribute, allow dlopen
    # to load a new library, and resolve that library beside the private driver.
    edits = [
        ("41bc010000004531ff", "41bc030000004531ff"),
        ("4183fc03722789c8", "4183fc03909089c8"),
        ("be15000000e8", "be05000000e8"),
    ]
    pairs = [(bytes.fromhex(a), bytes.fromhex(b)) for a, b in edits]
    pairs.append((FRAMEWORK, FACADE.ljust(len(FRAMEWORK), b"\0")))
    for old, new in pairs:
        if data.count(old) != 1 or len(old) != len(new):
            raise ValueError("Unexpected driver layout")
        data = data.replace(old, new)
    return data


def facade():
    script = subprocess.check_output([
        "/usr/bin/curl", "-fsSL", "--proto", "=https", "--max-time", "60", SOURCE
    ])
    verify(script, SOURCE_SHA, "OpenGL source")
    return script.split(b"<<'RGTC_GL_SOURCE_EOF'\n", 1)[1].split(b"\nRGTC_GL_SOURCE_EOF\n", 1)[0]


def prepare(root, target):
    if target.exists():
        for name in ("winemac.so", "bbgl.dylib"):
            subprocess.run(["/usr/bin/codesign", "--verify", target / UNIX / name], check=True)
        return
    print("Preparing a private copy of CrossOver for Battle Brothers…", flush=True)
    CACHE.mkdir(mode=0o700, parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=CACHE) as tmp:
        stage = Path(tmp) / "runtime"
        source = Path(tmp) / "gl.c"
        source.write_bytes(facade())
        subprocess.run(["/bin/cp", "-cR", root, stage], check=True)
        driver = stage / UNIX / "winemac.so"
        library = driver.with_name("bbgl.dylib")
        if driver.resolve() != stage.resolve() / UNIX / driver.name or os.path.lexists(library):
            raise ValueError("Unexpected private runtime layout")
        subprocess.run([
            "/usr/bin/clang", "-arch", "x86_64", "-dynamiclib", "-O2",
            "-Wl,-reexport_framework,OpenGL", "-install_name", FACADE.decode(),
            source, "-o", library
        ], check=True)
        driver.write_bytes(patch(driver.read_bytes()))
        for path in (driver, library):
            subprocess.run(["/usr/bin/codesign", "-fs", "-", path], check=True)
            subprocess.run(["/usr/bin/codesign", "--verify", path], check=True)
        stage.rename(target)


def find_bottle(game):
    bottles = SUPPORT / "CrossOver/Bottles"
    matches = sorted(b.name for b in bottles.glob("*") if (b / "drive_c" / game).is_file())
    if not matches:
        raise ValueError("Install Battle Brothers in Steam through CrossOver, then try again.")
    if "Steam" in matches:
        return "Steam"
    if len(matches) > 1:
        raise ValueError("Choose a bottle with --bottle. Found " + ", ".join(matches))
    return matches[0]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true", help="check the installation offline")
    mode.add_argument("--prepare", action="store_true", help="build without starting the game")
    parser.add_argument("--app", type=Path)
    parser.add_argument("--bottle")
    parser.add_argument("--game", type=Path, default=GAME, help="path relative to drive_c")
    args = parser.parse_args()
    if args.game.is_absolute() or ".." in args.game.parts or args.game.name.lower() != "battlebrothers.exe":
        parser.error("Use the path to BattleBrothers.exe relative to drive_c")
    if args.app is None:
        apps = [Path("/Applications/CrossOver.app"), Path.home() / "Applications/CrossOver.app"]
        args.app = next((app for app in apps if app.is_dir()), None)
        if args.app is None:
            raise ValueError("Could not find CrossOver in Applications.")
    if args.bottle is None:
        args.bottle = find_bottle(args.game)
    if not args.bottle or Path(args.bottle).name != args.bottle or args.bottle == "..":
        parser.error("Use a bottle name")
    game = SUPPORT / "CrossOver/Bottles" / args.bottle / "drive_c" / args.game
    if not game.is_file():
        raise ValueError(f"Game missing at {game}. Check --bottle and --game.")
    root = args.app.resolve() / RUNTIME
    info = (args.app / "Contents/Info.plist").read_bytes()
    print("CrossOver", plistlib.loads(info)["CFBundleShortVersionString"], "•", args.bottle)
    verify((root / UNIX / "winemac.so").read_bytes(), DRIVER_SHA, "CrossOver driver")
    print("Found Battle Brothers and a supported driver.", flush=True)
    if args.check:
        return
    key = hashlib.sha256(info + DRIVER_SHA.encode() + SOURCE_SHA.encode()).hexdigest()[:16]
    target = CACHE / ("runtime-v1-" + key)
    prepare(root, target)
    print("Ready to play." if args.prepare else "Starting Battle Brothers…", flush=True)
    if not args.prepare:
        command = [target / "bin/wine", "--bottle", args.bottle, "--no-update",
                   "--env", "SteamAppId=365360", "C:\\" + str(args.game).replace("/", "\\")]
        return subprocess.call(command, cwd=game.parent)


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, subprocess.CalledProcessError) as error:
        sys.exit(f"Battle Brothers launcher failed. {error}")
