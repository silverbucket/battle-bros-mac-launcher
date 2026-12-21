# Battle Bros Mac Launcher

Play the Steam edition of Battle Brothers on Apple Silicon with CrossOver.
This launcher fixes the OpenGL 3.3 startup error using a private copy of
CrossOver’s runtime. Your installed CrossOver app stays untouched.

**[Download the launcher for Mac](https://github.com/silverbucket/battle-bros-mac-launcher/releases/download/v0.1.0/Battle-Brothers-Launcher.zip)**

1. Open Steam in CrossOver and make sure Battle Brothers is installed.
2. Unzip the download and double-click **Play Battle Brothers.command**.
3. If Apple prompts you to install Command Line Tools, install them and double-click again.

Use the launcher each time you play. Leave Terminal open while the game runs.

**Preview** · Tested on an M4 Pro with CrossOver 26.3. Only the tested driver
build is supported. [Troubleshooting and removal](DETAILS.md)

## Credits

[MantasMikal](https://gist.github.com/MantasMikal/6845c01c8f1365791879991204eacdc7)
created the OpenGL compatibility library and worked out the CrossOver driver
changes that make the game run. This launcher automates setup and keeps those
changes local to Battle Brothers.

Thanks to [mackybeltran’s bbmacpatch](https://github.com/mackybeltran/bbmacpatch)
for documenting the startup error and exploring a Mesa solution.
