import hashlib
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import bb


class LauncherTests(unittest.TestCase):
    def test_unknown_driver(self):
        with self.assertRaisesRegex(ValueError, "Unrecognized"):
            bb.patch(b"other build")

    def test_driver_edits(self):
        data = bytes.fromhex("41bc010000004531ff 4183fc03722789c8 be15000000e8") + bb.FRAMEWORK
        with patch.object(bb, "DRIVER_SHA", hashlib.sha256(data).hexdigest()):
            result = bb.patch(data)
        self.assertEqual(len(result), len(data))
        self.assertEqual(result.rstrip(b"\0"), bytes.fromhex(
            "41bc030000004531ff 4183fc03909089c8 be05000000e8") + bb.FACADE)
        for malformed in (data + bb.FRAMEWORK, data[:-1]):
            with patch.object(bb, "DRIVER_SHA", hashlib.sha256(malformed).hexdigest()):
                with self.assertRaisesRegex(ValueError, "layout"):
                    bb.patch(malformed)

    @patch("subprocess.check_output", return_value=b"changed upstream")
    def test_changed_source(self, download):
        with self.assertRaisesRegex(ValueError, "OpenGL source"):
            bb.facade()

    def test_discovery(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(bb, "SUPPORT", Path(tmp)):
            with self.assertRaisesRegex(ValueError, "Install Battle Brothers"):
                bb.find_bottle(bb.GAME)
            for name in ["My Games", "Other", "Steam"]:
                game = Path(tmp) / "CrossOver/Bottles" / name / "drive_c" / bb.GAME
                game.parent.mkdir(parents=True)
                game.touch()
                if name == "Other":
                    with self.assertRaisesRegex(ValueError, "Choose a bottle"):
                        bb.find_bottle(bb.GAME)
                else:
                    self.assertEqual(bb.find_bottle(bb.GAME), name)

    def test_launch(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            game = root / "CrossOver/Bottles/My Steam/drive_c" / bb.GAME
            game.parent.mkdir(parents=True)
            game.touch()
            driver = root / bb.RUNTIME / bb.UNIX / "winemac.so"
            driver.parent.mkdir(parents=True)
            driver.write_bytes(b"fixture")
            (root / "Contents/Info.plist").write_bytes(bb.plistlib.dumps(
                {"CFBundleShortVersionString": "test"}))
            argv = ["bb.py", "--app", tmp, "--bottle", "My Steam"]
            with patch.object(bb, "SUPPORT", root), patch.object(bb, "DRIVER_SHA", hashlib.sha256(b"fixture").hexdigest()), \
                    patch("sys.argv", argv), patch("bb.prepare") as prepare, patch("subprocess.call") as run:
                bb.main()
                prepare.assert_called_once()
                self.assertEqual(run.call_args.kwargs["cwd"], game.parent)
                self.assertEqual(run.call_args.args[0][1:], [
                    "--bottle", "My Steam", "--no-update", "--env", "SteamAppId=365360",
                    "C:\\" + str(bb.GAME).replace("/", "\\")])
                self.assertEqual(driver.read_bytes(), b"fixture")
