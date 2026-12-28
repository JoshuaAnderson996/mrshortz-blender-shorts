---
name: blender-roblox-story-shorts
description: >-
  Make a complete ~40-48 s vertical "In this town..." Roblox-style story Short with the MrShortz Blender pipeline (the mrshortz-blender-shorts repo, Blender EEVEE). Covers every step: setting up a new PC, an original story with a twist, a fast sped-up narrator, textures, the set, shot-by-shot staging timed to word timings, QA contact sheets, the final render, a tone-matched score with spot SFX and yellow key-word captions at -14 LUFS, the finished MP4, plus picking ideas, publishing and reviewing results. Use it whenever the user asks for a new MrShortz or "In this town" video, a Roblox-style story short in Blender, a remake of a viral Roblox short, "another one like the Lucia/Christmas/snow globe video", to set up or check this pipeline, to fix, re-render, re-score or re-caption one of these films, or to work out why a video got few views. Use it even when the user only pastes a YouTube Shorts link or names a premise, and even without the words "Blender" or "skill". Not for three.js or Roblox Studio shorts.
---

# Blender Roblox story Shorts (MrShortz pipeline)

This skill turns an idea (or a viral Short to remake) into a finished 1440x2560, 24 fps, ~45 s MP4. Every film in the repo was made this way: whistle, gremlin, court, paw, snow, xmas and lucia. A new film starts from the scaffold (`tools/new_film.py`), which copies working templates, so you never start from a blank file.

## 0. Find the project and check the PC (every time)

The project root `R` is the folder that contains `08_sister_blender/scripts/anim_core.py`. Look for it in this order:
1. `$MRSHORTZ_ROOT`
2. the current directory and its parents
3. `~/Documents/RobloxClaudeAnimation`
4. `~/mrshortz-blender-shorts`

If it isn't on the PC, ask the user whether to clone it (`git clone https://github.com/JoshuaAnderson996/mrshortz-blender-shorts.git`), then follow `setup/SETUP.md`.

Then run `python setup/check_setup.py` from `R`. It checks:
- Blender (`$BLENDER` or the default install path)
- ffmpeg
- numpy, scipy, pillow and faster-whisper
- the starter scene `base/Base.blend`, the caption font and the optional API keys

Fix every MISSING line before going further. `base/Base.blend` (~21 MB) comes with the repo; if it's missing, `git pull`.

In the commands below, `B` is the Blender executable the checker found. On Windows use the **Bash** tool (Git Bash) and start each command with `cd "<R>"`. Every script finds the root by itself, so no paths need editing.

| What | Where |
|---|---|
| Shared Blender scripts | `08_sister_blender/scripts/` (anim_core, autocam2, scenes, scenes2, my_chars, world_*, render_my, sheet_my) |
| Per-film Blender scripts | `08_sister_blender/scripts/{world,scenes,run}_<film>.py` |
| Per-film folder | `NN_<film>/`: `script.txt`, `tex_<film>.py`, `tex/`, `audio/`, `post/`, `frames/`, `<Film>Cast.blend`, `<Film>.blend` |
| Templates and scaffold | `templates/*`, `tools/new_film.py` |
| Starter scene | `base/Base.blend` (the street, all 15 rigged characters with their faces, and the earlier films' props, packed) |
| Voice tool | `04_blender/scripts/make_voice.py` |
| SFX building blocks | `vendor/audio_core.py` (the post scripts exec it) |
| Output | `$OUT_DIR`, default `~/Downloads/YT shorts/<Title>.mp4` |

Film numbers go up each time: look at the highest `NN_*` folder and add 1. The newest complete example is `16_lucia` with `scenes_lucia.py`: read it when you need a pattern the template doesn't show (dog packs, an animal rig, roof POVs, a night flashback, attached hats).

## The house style

These rules come from the channel's owner, and each one came from a rejection or a correction. If a different user wants a different style, ask; otherwise treat them as part of the brief:

1. **The title and the first spoken words start "In this town,"** and the title has one ALL-CAPS hook word. For a remake, keep whatever the user asks to keep, but change the gags, job, climax and twist so it's original.
2. **Every video is standalone** and ends on a **genuinely unexpected twist** that planted clues set up (e.g. the hero holds the treat bag from shot 1).
3. **Every face is visible.** Whoever the line is about faces the camera (front or three-quarter) and nothing blocks the face. No backs of heads, no profiles, no over-the-shoulder shots from behind. A whole video was rejected for this, so check it in QA.
4. **The voice is fast and high:** one take, then sped up about 1.6x and pitched up, landing around 4 words a second.
5. **Music runs the whole time and matches the tone:** a bouncy comic score for gags, a darker one for mystery, and its own section for the twist. It ducks under the voice but never drops to silence.
6. **Spot SFX only.** No ambience beds: no wind, rain, crowd or cricket hiss under the narration.
7. **Captions:** one word at a time in white Segoe UI Black, key nouns in yellow, the last 3 words in caps, in the lower-middle of the frame.
8. **Loudness is -14 LUFS.**

### Two formats
The house format above is the default. There is also a **growth format** (62-85 s, slower voice, one mystery, open ending) that tests what bigger channels in this niche do. It bends rules 2 and 4, so use it only when the user asks for it or agrees to it. [references/growth.md](references/growth.md) has both side by side.

## Workflow

### 1. Idea, story and script (~180-200 words, 40-48 s)
**Test the idea first.** Read parts 1 and 2 of [references/growth.md](references/growth.md), run `python tools/idea_check.py "<the rule>"` on every idea, offer the user 5 that aren't CROWDED and pass the list, and let them pick. If the user brings a rule that comes back CROWDED, show them the numbers before building it. The set and the animation cost far more than the idea, so this is the cheapest place to fix a weak film.

For the house format, write short declarative sentences in this order:
- the rule
- 3-4 escalating gags
- a turn
- the hero's quiet win
- a warm beat
- the twist line

Plan one shot per sentence, about 30-40 shots. **Show the user the script before making the voice**, because regenerating a voice can cost credits. Then scaffold the film:
```bash
python tools/new_film.py NN <film> "In this town, ... TITLE"
```
This writes these files:
- `NN_<film>/` with script.txt, publish.md, tex_<film>.py, post/<film>_post.py and post/final_<film>.sh
- `08_sister_blender/scripts/` world_<film>.py, scenes_<film>.py and run_<film>.py

It never overwrites anything. Put the script in `NN_<film>/script.txt`, fill in "Before building" in `NN_<film>/publish.md`, and check the script before paying for a voice:
```bash
python tools/story_check.py NN_<film>/script.txt        # add --format growth for the growth format
```
It flags slips such as a late narrator or nothing that repeats. It doesn't predict views.

### 2. Voice → `NN_<film>/audio/narration.mp3` + `narration_words.json`
Get one clean take of the whole script into `NN_<film>/audio/narration_raw.wav` (or .mp3). Use whichever option the user has:
- **A TTS tool or connector they have**, e.g. the Higgsfield `generate_audio` tool. The original channel used `seed_audio`, `voice_type` preset, `voice_id` `bd072316-f77c-588b-b6e5-e46b9b03d008` ("Archie"), `use_unlim` false. Download the result with `curl -s --ssl-no-revoke --retry 3 -o NN_<film>/audio/narration_raw.wav <url>`.
- **ElevenLabs:** save the API key as `.elevenlabs_key` in `R` (git-ignored) and set `VOICE_NAME` to a voice in their library. make_voice.py then makes the take itself.
- **Their own recording.**

Then speed it up and get the word timings:
```bash
VOICE_DIR=NN_<film>/audio VOICE_RAW=narration_raw.wav VOICE_SPEED=1.6 VOICE_MAXPAUSE=0.35 \
  python 04_blender/scripts/make_voice.py NN_<film>/script.txt
```
For the growth format use `VOICE_SPEED=1.3` and a slightly longer `VOICE_MAXPAUSE=0.5`, then check the pace with story_check.py.

This writes `narration.mp3` and `narration_words.json`: a list of `[word, start, end]` in seconds. **Every shot is timed to these numbers.** Print them compactly (`f"{i}:{a:.2f}:{w}"`) and plan cuts on sentence starts. If the script changes, regenerate the voice, because the old timings break every shot.

### 3. Textures (`NN_<film>/tex_<film>.py`)
Use PIL to draw the text and graphic props: signs, plaques, labels, cards. The template draws one example sign and has a font fallback for non-Windows PCs. Run it with plain `python` (PIL isn't importable under `python -I`).

### 4. Set (`world_<film>.py` → `build_<film>_world()`)
Build a `<FILM>` collection of props from primitives. Each prop is an empty root with its origin at the foot, plus child meshes, parked at `OFF = (0, 900, -50)`; the scenes move props in and out.
- The street, houses and cast are already in Base.blend.
- `tmat("file.png")` makes a texture material and packs the image.
- The example sign shows the pattern, including which way a printed face must point.

Read [references/world-and-street.md](references/world-and-street.md) for the street map (house footprints, lawns, sidewalk, trees, mailbox) and the helpers before placing anything.

### 5. Staging (`scenes_<film>.py` → `build_<film>()`)
The template has the shared helpers plus three example shots. Replace the examples with one function per sentence. Each shot:
- sets the mood
- places characters (`stage`), poses them (`pose`/`hold`/`gest`) and sets faces (`set_face`)
- places props (`prop_at`)
- adds one camera move (`shot` or `close`)

**Shot 1 decides whether anyone sees shot 2.** Put the strange or dangerous thing in frame 1, large, with a kid's face beside it. Don't open on a wide view of the street, a sign to read, or a character walking in.

Read [references/staging.md](references/staging.md) for the API, the yaw and framing maths, the cast list and the faces. Only faces already stored on each rig work; see the cast notes there.

### 6. Runner (`run_<film>.py`)
The scaffold's runner needs no edits. On the first run, or with `--rebuild`, it opens `base/Base.blend`, builds your props and caches them in `<Film>Cast.blend`. Later runs open that cache. Pass `--rebuild` whenever world_<film>.py changes.

### 7. QA loop. Do NOT skip it.
```bash
"$B" -b --python 08_sister_blender/scripts/run_<film>.py -- qa1 "" --rebuild > NN_<film>/qa1.log 2>&1
python 08_sister_blender/scripts/sheet_my.py NN_<film>/frames/qa1      # -> sheet_0..2.jpg
```
Read every contact sheet. Each shot shows 3 stills (start, middle, end). Look for:
- a back of a head or a profile on the person the line is about
- arms, props, hair or a foreground character covering a face
- a character too small (they should usually fill at least 20% of the frame height)
- a camera inside something: solid green means a tree, blank means a character or wall
- a prop missing, wrongly hidden, facing away, or drifting
- a twist clue you can't see
- a first frame that doesn't show the hook: look at still 1 alone, phone-sized, and ask what a stranger would see

Fix the problems, then rerun only those shots: `-- qa2 "0,20,21"`. Open single stills when a sheet is ambiguous. Most films need 3-5 rounds. Check for errors with `grep -i "error\|traceback" qaN.log` and read `frames/qaN/build.json` (`"ok": false` holds the traceback).

### 8. Final render (~8-25 min)
After the last QA run, `<Film>.blend` holds the full build. The frame count is the last entry of `cuts` in build.json minus 1 (e.g. 1088). Render the two halves in parallel in the background:
```bash
"$B" -b NN_<film>/<Film>.blend --python 08_sister_blender/scripts/render_my.py -- 1 544 final > NN_<film>/rA.log 2>&1 &
"$B" -b NN_<film>/<Film>.blend --python 08_sister_blender/scripts/render_my.py -- 545 1088 final > NN_<film>/rB.log 2>&1 & wait
```
Wait for the background task's notification instead of polling. render_my.py skips frames already on disk, so a stopped render resumes. When it finishes:
- check the frame count
- look for flat or white frames (numpy std < 6 on downscaled PNGs)

### 9. Post (`NN_<film>/post/<film>_post.py` + `final_<film>.sh`)
The scaffolded post script already runs: it gives placeholder events, a five-section score and an empty KEY set. Read [references/post-audio.md](references/post-audio.md) for its structure, then write this story's:
- SFX
- `ev` hits at word times
- `SEC` sections and `GAIN`
- `KEY` words (20-30)

Run `python <film>_post.py <nframes>`, then `bash final_<film>.sh`. The .sh copies the caption font into `post/fonts/` and writes to `$OUT_DIR` (default `~/Downloads/YT shorts/`).

### 10. Verify and deliver
- `ffprobe`: 1440x2560, nb_frames equals the render count, duration about `END_T`.
- `ffmpeg -af ebur128`: I is about -14 LUFS.
- Grab 6 frames tiled into one image and check the captions and grade.
- Send the file to the user (SendUserFile where available).
- Add the film to the README's films table. Put any new, generally useful gotcha in `references/gotchas.md` so the next film benefits.

### 11. Publish and review
Work through parts 3 and 4 of [references/growth.md](references/growth.md): fill in `publish.md` (title checked letter by letter, the question to pin, the cover), and 48 hours after the upload run `python tools/channel_check.py @Handle`. Ask the user for "Viewed vs swiped away" and "Average percentage viewed" from YouTube Studio, because only those show whether the opening or the middle lost people. Write the result and one change for next time in `publish.md`.

## Gotchas that have cost real time
Read [references/gotchas.md](references/gotchas.md) before staging. The worst ones:
- `clear_anim()` hides every object named `PR_*`, `FX_*`, `CHALK_*` or `TIMER_*`, so give new props other prefixes.
- `finalize_cuts()` makes the last key before a cut CONSTANT. A move whose end key sits on the next cut's frame never moves, so end it at `F(t1) - 1` (the scenes files wrap `walk()` to do this).
- An object's parent can't be animated. Parent once in init, and give each group (e.g. each dog pack) its own objects.
- Iterating `collection.all_objects` while changing objects crashes Blender, so loop over `list(...)`. Zero-user materials vanish on save, so use `bpy.data.materials.get(name) or mat(...)`.
