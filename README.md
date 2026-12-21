# Battle Bros Mac Launcher

Play the Steam edition of Battle Brothers on Apple Silicon with CrossOver.
This launcher fixes the OpenGL 3.3 startup error using a separate copy of
CrossOver’s runtime. Your installed CrossOver app stays untouched.

**[Download the launcher for Mac](https://github.com/silverbucket/battle-bros-mac-launcher/releases/download/v0.1.0/Battle-Brothers-Launcher.zip)**

1. Open Steam in CrossOver and make sure Battle Brothers is installed.
2. Unzip the download and double-click **Play Battle Brothers.command**.
3. If Apple prompts you to install Command Line Tools, install them and double-click again.

Use the launcher each time you play. Leave Terminal open while the game runs.

**Preview** · Tested on an M4 Pro with CrossOver 26.3. Only the tested driver
build is supported. [Troubleshooting and removal](DETAILS.md)

## Credits and what this launcher adds

**MantasMikal created the graphics fix.** This launcher uses that fix in a
separate copy of CrossOver’s runtime so other games keep using the original.

| Project | Contribution | How it works for players |
| --- | --- | --- |
| [mackybeltran’s bbmacpatch](https://github.com/mackybeltran/bbmacpatch) | Reproduced the OpenGL 3.3 error and explored Mesa and Zink as a way to use the Mac’s GPU. | The project documents experiments and reports no confirmed GPU setup yet. |
| [MantasMikal’s OpenGL patch](https://gist.github.com/MantasMikal/6845c01c8f1365791879991204eacdc7) | Wrote the OpenGL compatibility library and identified the CrossOver driver changes the game needs. | Run the script to patch the installed CrossOver driver, then launch through Steam as usual. |
| **Battle Bros Mac Launcher** | Finds the game and its bottle, verifies the driver and library source, and applies MantasMikal’s fix to a separate runtime. | Double-click the launcher each time you play. To uninstall, delete the launcher and its runtime folder. No CrossOver files need restoring. |
