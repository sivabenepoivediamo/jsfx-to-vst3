#!/usr/bin/env python3
"""Builds Harmony.vst3: the ysfx JSFX engine with Harmony.jsfx embedded."""
import pathlib, shutil, subprocess, sys, platform

ROOT = pathlib.Path(__file__).resolve().parent
SRC, OUT = ROOT / "ysfx", ROOT / "dist"
COMMIT = "5c3452fee62583aa3d1b7e877d0c758c4024af89"

def run(*cmd, cwd=None):
    subprocess.run([str(c) for c in cmd], cwd=cwd, check=True)

def sub(path, old, new):
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        sys.exit(f"patch failed in {path.name}: {old!r}")
    path.write_text(text.replace(old, new), encoding="utf-8")

script = ROOT / "Harmony.jsfx"
if not script.is_file() or "desc:" not in script.read_text(encoding="utf-8", errors="replace"):
    sys.exit("Put your JSFX script next to build.py and name it Harmony.jsfx")

if not SRC.exists():
    run("git", "init", "-q", SRC)
    run("git", "fetch", "-q", "--depth", "1", "https://github.com/JoepVanlier/ysfx.git", COMMIT, cwd=SRC)
    run("git", "checkout", "-q", "FETCH_HEAD", cwd=SRC)
    run("git", "submodule", "update", "-q", "--init", "--recursive", "--depth", "1", cwd=SRC)
else:
    run("git", "checkout", "-q", "--", ".", cwd=SRC)   # undo an earlier patch

shutil.copy(script, SRC / "Harmony.jsfx")

# ---- plugin identity, VST3 only, embed the script ----
f = SRC / "cmake.plugin.txt"
t = f.read_text(encoding="utf-8")
a, b = t.index("    clap_juce_extensions_plugin("), t.index("endfunction()")
f.write_text(t[:a] + t[b:], encoding="utf-8")
sub(f, "add_new_target(ysfx_plugin FALSE)", "")
sub(f, 'PLUGIN_CODE "ysf${CODE_END}"', 'PLUGIN_CODE "Hrmy"')
sub(f, 'PLUGIN_MANUFACTURER_CODE "S4IK"', 'PLUGIN_MANUFACTURER_CODE "DFum"')
sub(f, 'PRODUCT_NAME "ysfx-s${SUFFIX}"', 'PRODUCT_NAME "Harmony"')
sub(f, 'JUCE_PLUGIN_NAME "ysfx-s${SUFFIX}"', 'JUCE_PLUGIN_NAME "Harmony"')
sub(f, 'JUCE_DESCRIPTION "Host for JSFX plugins"', 'JUCE_DESCRIPTION "Scale and chord MIDI processor"')
sub(f, 'COMPANY_NAME "Jean Pierre Cimalando / Joep Vanlier"', 'COMPANY_NAME "Davide Fumai"')
sub(f, 'BUNDLE_ID "Jean_Pierre_Cimalando__Joep_Vanlier"', 'BUNDLE_ID "com.davidefumai.harmony"')
sub(f, "FORMATS VST3 AU", "FORMATS VST3")
sub(f, 'VST3_CATEGORIES "${CATEGORY}"', 'VST3_CATEGORIES "Instrument" "Tools"')
sub(f, "    target_compile_definitions(\"${target_name}\"\n    PUBLIC",
       "    juce_add_binary_data(HarmonyScript SOURCES \"${PROJECT_SOURCE_DIR}/Harmony.jsfx\")\n"
       "    target_link_libraries(\"${target_name}\" PRIVATE HarmonyScript)\n\n"
       "    target_compile_definitions(\"${target_name}\"\n    PUBLIC")

# ---- load the embedded script on startup and on project recall ----
f = SRC / "plugin" / "processor.cpp"
sub(f, "YsfxProcessor::YsfxProcessor()\n",
'''static juce::File harmonyScriptFile()
{
    const juce::String text = juce::String::fromUTF8(BinaryData::Harmony_jsfx, BinaryData::Harmony_jsfxSize);
    // one folder per script version, so different builds never overwrite each other
    const juce::File file = juce::File::getSpecialLocation(juce::File::userApplicationDataDirectory)
        .getChildFile("Harmony").getChildFile(juce::String::toHexString(text.hashCode64()))
        .getChildFile("Harmony.jsfx");
    if (!file.existsAsFile() || file.loadFileAsString() != text) {
        file.getParentDirectory().createDirectory();
        file.replaceWithText(text, false, false, "\\n");
    }
    return file;
}

YsfxProcessor::YsfxProcessor()
''')
sub(f, "    addListener(m_impl.get());\n}",
       "    addListener(m_impl.get());\n\n    loadJsfxFile(harmonyScriptFile().getFullPathName(), nullptr, false, false);\n}")
sub(f, 'path = root.getProperty("path").toString();', "path = harmonyScriptFile();")
sub(f, '#include "processor.h"', '#include "processor.h"\n#include <BinaryData.h>')

# ---- hide the JSFX host toolbar so only the Harmony GUI shows ----
sub(SRC / "plugin" / "editor.h", "int m_headerSize{45};", "int m_headerSize{0};")
f = SRC / "plugin" / "editor.cpp"
sub(f, "int w = juce::jmax(defaultEditorWidth, (int)(gfxDim[0] * scaling_factor) + 2 * sideTrim);", "int w = 1200;")
sub(f, "int h = juce::jmax(defaultEditorHeight, (int)(gfxDim[1] * scaling_factor) + m_self->m_headerSize + 2 * bottomTrim);",
       "int h = 661;\n        juce::ignoreUnused(scaling_factor, gfxDim);")

# ---- build ----
config = ["-DCMAKE_BUILD_TYPE=Release", "-DYSFX_PLUGIN_COPY=OFF", "-DYSFX_STATIC_CRT=ON"]
if platform.system() == "Darwin":
    config += ["-DCMAKE_OSX_ARCHITECTURES=x86_64;arm64", "-DCMAKE_OSX_DEPLOYMENT_TARGET=10.13"]
run("cmake", "-S", SRC, "-B", SRC / "build", *config)
run("cmake", "--build", SRC / "build", "--config", "Release", "--target", "ysfx_plugin_instrument_VST3", "--parallel")

bundles = [p for p in (SRC / "build").rglob("Harmony.vst3") if p.is_dir()]
if not bundles:
    sys.exit("build finished but Harmony.vst3 was not found")
shutil.rmtree(OUT, ignore_errors=True)
shutil.copytree(bundles[0], OUT / "Harmony.vst3", symlinks=True)
shutil.copy(SRC / "LICENSE", OUT / "LICENSE-ysfx.txt")
print("\nDone:", OUT / "Harmony.vst3")
