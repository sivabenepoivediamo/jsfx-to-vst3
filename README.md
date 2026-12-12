# Harmony.vst3

First save your script in this folder as `Harmony.jsfx`.

## Build on GitHub (nothing to install)
1. Create a repository and upload everything here, including the hidden `.github` folder
   (GitHub Desktop keeps it; with web upload, check that `.github/workflows/build.yml` is there).
2. Open the Actions tab and wait for "Build Harmony VST3" to finish.
3. Download the artifact for your system.

## Build on your own computer
Needs Python 3, Git, CMake and a C++ compiler (Windows: Visual Studio 2022 and NASM; macOS: Xcode).
Run `python build.py`. The result is in `dist/`.

## Install
Copy the whole `Harmony.vst3` folder to:
- Windows: `C:\Program Files\Common Files\VST3\`
- macOS: `~/Library/Audio/Plug-Ins/VST3/`, then run `xattr -dr com.apple.quarantine` on it (the build is not notarized)
- Linux: `~/.vst3/`

## Use
It loads as an instrument that makes no sound. Route its MIDI output to a synth track.

## Licences
Built from ysfx (Apache-2.0) and JUCE (AGPLv3 or commercial). Check these before distributing the plugin.
