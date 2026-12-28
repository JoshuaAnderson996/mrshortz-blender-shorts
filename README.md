# Roblox-style story Shorts in Blender (MrShortz pipeline)

This is a script-driven pipeline for 40-48 s vertical "In this town..." story Shorts. It uses blocky Roblox-style characters on a little suburban street and renders with Blender 5.1 EEVEE at 1440x2560, 24 fps. Everything is code: sets, staging, cameras, QA, music, SFX and captions.

## Films
| Folder | Title |
|---|---|
| `10_whistle` | In this town, it's ILLEGAL to whistle |
| `11_gremlin` | In this town, only my brother and I can see the GREMLIN |
| `12_court` | In this town, everyone gets invited out... except ME |
| `13_paw` | In this town, nobody makes WISHES |
| `14_snow` | In this town, it SNOWS every Sunday |
| `15_xmas` | In this town, everyone FORGETS Christmas every night |
| `16_lucia` | In this town, everyone is trying to crack Lucia... except me |

Each film folder holds `script.txt`, `tex_<film>.py` (PIL textures), `audio/narration_words.json` (word timings) and `post/` (`<film>_post.py` for score, SFX, captions and -14 LUFS; `final_<film>.sh` to encode). The Blender side of each film is in `08_sister_blender/scripts/`: `world_<film>.py` (the set and props), `scenes_<film>.py` (shots timed to the narration) and `run_<film>.py` (headless build, QA stills and the cached cast file).

## Getting started on a new PC
Follow [`setup/SETUP.md`](setup/SETUP.md): install Blender 5.1, Python packages and ffmpeg, install the Claude skill, then run `python setup/check_setup.py`.

## How to make a film
The full workflow, rules and gotchas are in the Claude skill at [`skills/blender-roblox-story-shorts/SKILL.md`](skills/blender-roblox-story-shorts/SKILL.md). In Claude Code, just ask for an "In this town" short. By hand:

```bash
python tools/new_film.py 17 robot "In this town, every robot is BANNED... except mine"   # scaffold from templates/
python tools/idea_check.py "every robot is banned except mine"                          # already done to death?
# write 17_robot/script.txt, then check it before paying for a voice
python tools/story_check.py 17_robot/script.txt
# make the voice -> 17_robot/audio/narration.mp3 + narration_words.json
B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
python 17_robot/tex_robot.py
"$B" -b --python 08_sister_blender/scripts/run_robot.py -- qa1 "" --rebuild   # build + QA stills
python 08_sister_blender/scripts/sheet_my.py 17_robot/frames/qa1               # contact sheets
"$B" -b 17_robot/Robot.blend --python 08_sister_blender/scripts/render_my.py -- 1 544 final
python 17_robot/post/robot_post.py <nframes> && bash 17_robot/post/final_robot.sh
```

| Folder | What |
|---|---|
| `templates/` | the files `tools/new_film.py` copies for a new film (run, world, scenes, textures, post, encode) |
| `tools/idea_check.py` | searches YouTube for a rule and shows how many people have made it and what they got |
| `tools/story_check.py` | checks a script's length, pace, opening and repeats before you spend on a voice |
| `tools/channel_check.py` | shows each upload against the channel's normal, from YouTube's public feed (no key) |
| `setup/` | `SETUP.md` and `check_setup.py` |
| `base/` | `Base.blend`, the starter scene (street + 15 rigged characters + props, all textures packed) |
| `vendor/audio_core.py` | SFX building blocks the post scripts exec |

## Getting views
Picking ideas, the longer test format, the publishing checklist and the 48-hour review are in [`growth.md`](skills/blender-roblox-story-shorts/references/growth.md). Each new film gets a `publish.md` to fill in.

## Not in this repo (on purpose)
- **Binary and generated files:** `.blend` scenes (except the starter `base/Base.blend`), renders, audio, character `.glb` models and face PNGs, and textures (the `tex_*.py` scripts regenerate them). Also fonts: Segoe UI Black is a Windows system font, and the encode scripts copy it from `C:/Windows/Fonts`.
- **API keys:** `make_voice.py` reads `.elevenlabs_key` and `sf_fetch.py` reads `.sketchfab_token` from the project root. Both are git-ignored.
- **The character kit** (glTF models + face PNGs) comes from a separate three.js project (exported by `07_mychars/export.mjs`). Base.blend already has all 15 characters rigged with their faces, so you only need the kit to add new characters or faces.
- **The older films' cast files.** `run_whistle.py` … `run_xmas.py` open their own `*Cast.blend`, so on a fresh clone they're for reference. Lucia (which falls back to Base.blend) and new films build fine.

## Credits
The core Blender tooling (`anim_core.py`, `autocam2.py`, `qa_geo.py`, `scenes.py`, `sister_chars.py`, `roblox*.py`, `polyhaven.py`, `sf_fetch.py`) started from the "roblox-story-shorts-claude-blender" guide bundle that kreelux shared publicly, and was adapted and extended here. Thanks to kreelux.

## Customising
The characters in `base/Base.blend` use Roblox-style face decals and outfits. Swap in your own faces, characters and sets to make the films yours (see the skill's `references/staging.md`, Cast section).
