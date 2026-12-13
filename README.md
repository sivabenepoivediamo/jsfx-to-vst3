# JSFX to VST3

Every `.jsfx` file in this repository (any folder) is built into its own VST3, named after the file.

## Use
Push a `.jsfx` file, or run "Build VST3s" from the Actions tab. When the run finishes, the plugins are committed to:

    dist/Windows/<name>.vst3
    dist/macOS/<name>.vst3
    dist/Linux/<name>.vst3

Run `git pull` (or use Code > Download ZIP) to get them. Local build: `python build.py`, output in `dist/`.

## Limits
- Scripts must be self-contained: no `import` or `filename:` lines. Files need the `.jsfx` extension.
- Scripts with audio inputs build as effects. Others build as instruments (route MIDI output to a synth track).
- Each script adds several minutes to the build.
- Removing or renaming a script leaves its old plugin in `dist/`; delete it by hand.

## Install
Copy the whole `.vst3` folder to `C:\Program Files\Common Files\VST3\` (Windows),
`~/Library/Audio/Plug-Ins/VST3/` (macOS, then run `xattr -dr com.apple.quarantine` on it) or `~/.vst3/` (Linux).

## Licences
Built from ysfx (Apache-2.0) and JUCE (AGPLv3 or commercial). Check these before distributing the plugins.
