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

## How to make a film
The full workflow, rules and gotchas are in the Claude skill at [`skills/blender-roblox-story-shorts/SKILL.md`](skills/blender-roblox-story-shorts/SKILL.md). In short:

```bash
B="/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"
"$B" -b --python 08_sister_blender/scripts/run_<film>.py -- qa1 "" [--rebuild]   # build + QA stills
python 08_sister_blender/scripts/sheet_my.py NN_<film>/frames/qa1              # contact sheets
"$B" -b NN_<film>/<Film>.blend --python 08_sister_blender/scripts/render_my.py -- 1 544 final
python NN_<film>/post/<film>_post.py <nframes> && bash NN_<film>/post/final_<film>.sh
```

## Not in this repo (on purpose)
- **Binary and generated files:** `.blend` scenes, renders, audio, character `.glb` models and face PNGs, textures (regenerate them with the `tex_*.py` scripts) and fonts (Segoe UI Black is a Windows system font: copy `seguibl.ttf` into each `post/fonts/`).
- **API keys:** `make_voice.py` reads `.elevenlabs_key` and `sf_fetch.py` reads `.sketchfab_token` from the project root. Both are git-ignored.
- **The character kit** comes from the separate three.js project `~/roblox-family-shorts` (exported by `07_mychars/export.mjs`). The post scripts exec the SFX building blocks from `~/roblox-family-shorts/engine/audio_core.py`; a copy is kept in `vendor/audio_core.py` for reference.

## Credits
The core Blender tooling (`anim_core.py`, `autocam2.py`, `qa_geo.py`, `scenes.py`, `sister_chars.py`, `roblox*.py`, `polyhaven.py`, `sf_fetch.py`) started from the third-party "kreelux roblox-story-shorts-claude-blender" guide bundle and was adapted here. Check that bundle's licence before making this repository public.
