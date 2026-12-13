# JSFX to VST3

Every `.jsfx` file in this repository (any folder) is built into its own VST3, named after the file.

## Use
Push a `.jsfx` file, or run "Build VST3s" from the Actions tab. When the run finishes, the plugins are attached to a GitHub Release (see the Releases page of the repo):

    JSFX-VST3-Windows.zip
    JSFX-VST3-macOS.zip
    JSFX-VST3-Linux.zip

Each zip holds one `<name>.vst3` per script.

- **Rolling release:** every push (or a manual run with the tag field left empty) replaces the release tagged `latest`, so it always matches the current scripts. Plugins you removed or renamed disappear from it.
- **Versioned release:** run "Build VST3s" manually and type a tag such as `v1.0` in the `tag` field. That release is kept as it is.

Nothing is committed back to the repository. Local build: `python build.py`, output in `dist/` (git-ignored).

## Plugin windows
- Scripts with a `@gfx` section show their own GUI.
- Scripts without one get a generated slider view. Up to 10 sliders are shown in one column, up to 24 in two columns and more in three, so every control is visible without scrolling. Window height is capped at 900 px; beyond that the list scrolls.

## Limits
- Scripts must be self-contained: no `import` or `filename:` lines. Files need the `.jsfx` extension.
- Scripts with audio inputs build as effects. Others build as instruments (route MIDI output to a synth track).
- Each script adds several minutes to the build.

## Install
Unzip, then copy the `.vst3` folders to `C:\Program Files\Common Files\VST3\` (Windows),
`~/Library/Audio/Plug-Ins/VST3/` (macOS, then run `xattr -dr com.apple.quarantine` on them) or `~/.vst3/` (Linux).

## Licences
Built from ysfx (Apache-2.0) and JUCE (AGPLv3 or commercial). Check these before distributing the plugins.
