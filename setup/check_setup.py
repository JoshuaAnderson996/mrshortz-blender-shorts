"""check_setup.py: is this PC ready to make films?   python setup/check_setup.py
Checks Blender, ffmpeg, the Python packages, the starter scene base/Base.blend, the caption font and the optional API keys."""
import importlib, os, shutil, subprocess, sys

ROOT = os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
ok = True


def line(good, what, fix=""):
    global ok
    print(("  OK   " if good else "  MISSING ") + what + ("" if good or not fix else "\n         -> " + fix))
    ok &= good


def warn(good, what, note):
    print(("  OK   " if good else "  note ") + what + ("" if good else "\n         -> " + note))


print("MrShortz Blender pipeline: setup check\n  root:", ROOT)
# Blender
cands = [os.environ.get("BLENDER", ""), r"C:\Program Files\Blender Foundation\Blender 5.1\blender.exe",
         "/Applications/Blender.app/Contents/MacOS/Blender", shutil.which("blender") or ""]
B = next((c for c in cands if c and os.path.exists(c)), None)
ver = ""
if B:
    try: ver = subprocess.run([B, "-b", "--version"], capture_output=True, text=True, timeout=120).stdout.split("\n")[0]
    except Exception as e: ver = f"(could not run: {e})"
line(bool(B), f"Blender {ver or ''} {B or ''}".strip(), "install Blender 5.1 (blender.org) or set BLENDER=<path to blender(.exe)>")
if B and ver and "5." not in ver: warn(False, "", "the pipeline was built on Blender 5.1; older versions may fail to open Base.blend")
# ffmpeg
for exe in ("ffmpeg", "ffprobe"):
    line(bool(shutil.which(exe)), exe, "install ffmpeg and put it on PATH (winget install Gyan.FFmpeg)")
# python packages
for mod, pip in (("numpy", "numpy"), ("scipy", "scipy"), ("PIL", "pillow"), ("faster_whisper", "faster-whisper")):
    try: importlib.import_module(mod); line(True, f"python: {pip}")
    except Exception: line(False, f"python: {pip}", f"pip install {pip}")
# starter scene + vendored audio
bb = os.path.join(ROOT, "base", "Base.blend")
line(os.path.exists(bb) and os.path.getsize(bb) > 10_000_000, "base/Base.blend (starter street + cast, ~21 MB)",
     "download Base.blend from the repo's GitHub Releases page into base/ (see setup/SETUP.md)")
line(os.path.exists(os.path.join(ROOT, "vendor", "audio_core.py")), "vendor/audio_core.py")
# caption font
fonts = [os.path.join(ROOT, "09_post", "fonts", "seguibl.ttf"), os.path.join(ROOT, "fonts", "seguibl.ttf"), r"C:\Windows\Fonts\seguibl.ttf"]
warn(any(os.path.exists(f) for f in fonts), "caption font Segoe UI Black (seguibl.ttf)",
     "not on Windows? put a heavy font in fonts/seguibl.ttf, or change Fontname in the post script's ASS style")
# optional keys
warn(os.path.exists(os.path.join(ROOT, ".elevenlabs_key")), ".elevenlabs_key (optional)",
     "only needed for make_voice.py's ElevenLabs mode; any TTS take saved as audio/narration_raw.wav works too")
print("\nREADY" if ok else "\nNOT READY: fix the MISSING lines above")
sys.exit(0 if ok else 1)
