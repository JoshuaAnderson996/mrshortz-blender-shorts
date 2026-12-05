# Setting up a new PC

It takes about 15 minutes. Everything is free except the voice, which is optional because any recording works.

## 1. Install the tools
| Tool | How |
|---|---|
| **Blender 5.1** | [blender.org/download](https://www.blender.org/download/). If it isn't in the default place, set `BLENDER` to the full path of `blender.exe` (or `blender`). |
| **Python 3.10+** | [python.org](https://www.python.org/downloads/), then `pip install numpy scipy pillow faster-whisper` |
| **ffmpeg** | Windows: `winget install Gyan.FFmpeg`; macOS: `brew install ffmpeg`. It must be on PATH. |
| **Git** (with Git Bash on Windows) | [git-scm.com](https://git-scm.com/). The `.sh` scripts and the skill's commands use bash. |
| **Claude Code** (desktop app or CLI) | Runs the skill. |

## 2. Get the repo and the starter scene
```bash
git clone https://github.com/JoshuaAnderson996/mrshortz-blender-shorts.git
cd mrshortz-blender-shorts
```
The repo is private, so you need to be added as a collaborator first.

Then download **Base.blend** from the repo's **Releases** page (the `base-v1` release, about 21 MB) and put it at `base/Base.blend`. It holds the street, all 15 rigged characters with their faces, and the earlier films' props, with every texture packed. Git doesn't store it because .blend files are large binaries.

## 3. Install the skill
Copy the skill folder into Claude Code's skills folder:
```bash
# Windows (Git Bash) / macOS / Linux
mkdir -p ~/.claude/skills && cp -r skills/blender-roblox-story-shorts ~/.claude/skills/
```
Or install the packaged `blender-roblox-story-shorts.skill` file attached to the same release.

## 4. Check everything
```bash
python setup/check_setup.py
```
It should end with `READY`. Fix any `MISSING` line it prints.

## 5. Optional
- **Voice:** any TTS or recording saved as `NN_<film>/audio/narration_raw.wav` works. For ElevenLabs, put your API key in a file named `.elevenlabs_key` in the repo root (it's git-ignored) and set `VOICE_NAME` to one of your voices.
- **Where the videos go:** set `OUT_DIR` (default `~/Downloads/YT shorts`).
- **Repo somewhere unusual:** the scripts find their own folder, but you can set `MRSHORTZ_ROOT` to force it.
- **Not on Windows:** put a heavy font at `fonts/seguibl.ttf` for the captions. Segoe UI Black is a Windows font and can't be shipped in the repo.

## 6. Make a film
Open Claude Code in the repo folder and ask for a video, e.g. *"make an In this town short about a town where every dog can talk except mine"*. The skill does the rest: script, voice, set, staging, QA, render, music, captions. It will show you the script before making the voice.

To do it by hand:
```bash
python tools/new_film.py 17 robot "In this town, every robot is BANNED... except mine"
```
Then follow the steps it prints.
