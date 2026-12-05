---
name: blender-roblox-story-shorts
description: >-
  Make a complete ~40-48 s vertical "In this town..." Roblox-style story Short for the MrShortz channel in Josh's Blender pipeline (C:\Users\Josh\Documents\RobloxClaudeAnimation). Covers every step: an original story with a twist, the sped-up Archie narrator, textures, the set (world_X.py), shot-by-shot staging timed to the word timings (scenes_X.py), QA contact sheets, the two-half EEVEE final render, a tone-matched score plus spot SFX plus yellow key-word captions at -14 LUFS, and delivery to Downloads\YT shorts. Use it whenever the user asks for a new MrShortz/"In this town" video, a remake of a viral Roblox short with changed details, "another one like the Lucia/Christmas/snow globe/wishes video", or to fix, re-render, re-score or re-caption one of these Blender films. Use it even when the user only pastes a YouTube Shorts link or names a premise, and even without the words "Blender" or "skill". Do not use it for the three.js shorts in ~/roblox-family-shorts.
---

# Blender Roblox story Shorts (MrShortz pipeline)

This skill turns an idea (or a viral Short to remake) into a finished 1440x2560, 24 fps, ~45 s MP4 in `C:\Users\Josh\Downloads\YT shorts\`. Every film so far was built this way: whistle, gremlin, court, paw, snow, xmas and lucia. Copy the newest film's files rather than starting from scratch.

## Where things live

| What | Where |
|---|---|
| Project root (`R`) | `C:\Users\Josh\Documents\RobloxClaudeAnimation` |
| Shared Blender scripts | `08_sister_blender/scripts/` (anim_core, autocam2, scenes, scenes2, my_chars, world_my, render_my, sheet_my) |
| Per-film Blender scripts | `08_sister_blender/scripts/{world,scenes,run}_<film>.py` |
| Per-film folder | `NN_<film>/` with `script.txt`, `tex_<film>.py`, `tex/`, `audio/`, `post/`, `frames/`, `<Film>Cast.blend`, `<Film>.blend` |
| Voice processor | `04_blender/scripts/make_voice.py` |
| SFX building blocks | `~/roblox-family-shorts/engine/audio_core.py` (the post script execs lines 7-119) |
| Blender | `"/c/Program Files/Blender Foundation/Blender 5.1/blender.exe"` |
| Delivery | `C:/Users/Josh/Downloads/YT shorts/<Title>.mp4` |

The film number goes up each time (16_lucia was the latest). Run Blender and Python from the **Bash** tool with `cd /c/Users/Josh/Documents/RobloxClaudeAnimation` at the start of each command.

## The channel's rules

The user set these over many films. Each one comes from a rejection or a correction, so treat them as part of the brief:

1. **Title and first spoken words start "In this town,"** and the title has one ALL-CAPS hook word. If it's a remake, keep whatever the user asks to keep (e.g. "crack Lucia"), but change the gags, job, climax and twist so it's original.
2. **Every video is standalone** and ends on a **genuinely unexpected twist**, set up with planted clues (e.g. Max holds the treat bag from shot 1).
3. **Every face is visible.** Whoever the line is about faces camera (front or three-quarter) and nothing blocks the face. No backs of heads, no profiles, no over-the-shoulder shots from behind. The user rejected a whole video for this, so check it in QA.
4. **Voice:** the Higgsfield "Archie" preset read once, then sped up about 1.6x and pitched up. It should sound fast and high, at about 4 words a second.
5. **Music runs the whole time and matches the tone:** a bouncy comic score for gags, a darker score for mystery, and its own section for the twist. It ducks under the voice but never drops to silence.
6. **Spot SFX only.** No ambience beds: no wind, rain, crowd or cricket hiss under the narration.
7. **Captions:** one word at a time, white Segoe UI Black, key nouns in yellow, the last 3 words in caps, lower-middle of the frame.
8. **Loudness is -14 LUFS.**

## Workflow

### 1. Story and script (~180-200 words, 40-48 s)
Write it in short declarative sentences: rule → 3-4 escalating gags → a turn → the hero's quiet win → a warm beat → the twist line. Plan one shot per sentence (~30-40 shots). Show the user the script before generating the voice, since a voice regeneration costs credits. Save it as `NN_<film>/script.txt`.

### 2. Voice
Generate it with the Higgsfield `generate_audio` tool:
- model `seed_audio`
- `voice_type` preset
- `voice_id` `bd072316-f77c-588b-b6e5-e46b9b03d008` (Archie)
- `use_unlim` false

Download the result with `curl -s --ssl-no-revoke --retry 3 -o NN_<film>/audio/narration_raw.wav <url>`. Then run:
```bash
VOICE_DIR=NN_<film>/audio VOICE_RAW=narration_raw.wav VOICE_SPEED=1.6 VOICE_MAXPAUSE=0.35 \
  python 04_blender/scripts/make_voice.py NN_<film>/script.txt
```
This writes `narration.mp3` and `narration_words.json`, a list of `[word, start, end]` with times in seconds. **Every shot is timed to these numbers.** Print them compactly (`f"{a:.2f}:{w}"`) and plan the cuts on sentence starts. If the user changes the script mid-way, regenerate the voice, because old timings break every shot.

### 3. Textures (`NN_<film>/tex_<film>.py`)
Use PIL to draw the text and graphic props: signs, plaques, labels, firework words, cards. Run it with plain `python` (PIL isn't available under `python -I`).

### 4. Set (`world_<film>.py` → `build_<film>_world()`)
Make a `<FILM>` collection of props built from primitives/bmesh. Park every prop at `OFF = (0, 900, -50)`; scenes move props in and out. The street from world_my is reused. Read [references/world-and-street.md](references/world-and-street.md) for the street map (house footprints, lawns, sidewalk, trees, mailbox) and the prop-building helpers before placing anything.

### 5. Staging (`scenes_<film>.py` → `build_<film>()`)
Copy the newest scenes file and replace the shot functions. Each shot sets the mood, places characters, poses them, sets faces, places props, and adds one camera move. Read [references/staging.md](references/staging.md) for the API (`stage`, `pose`, `hold`, `gest`, `set_face`, `shot`, `close`, `prop_at`, `face_cheat`...), the yaw and framing maths, and the cast list.

### 6. Runner (`run_<film>.py`)
Copy `run_lucia.py` with sed. Change the paths, the base cast file (open the previous film's `*Cast.blend` on `--rebuild`), the exec list (add your world file) and the build function names. It caches the set in `<Film>Cast.blend`, so add `--rebuild` only when the world file changes.

### 7. QA loop. Do NOT skip it.
```bash
"$B" -b --python 08_sister_blender/scripts/run_<film>.py -- qa1 "" [--rebuild] > NN_<film>/qa1.log 2>&1
python 08_sister_blender/scripts/sheet_my.py NN_<film>/frames/qa1      # -> sheet_0..2.jpg
```
Read every contact sheet. Each shot shows 3 stills (start, middle, end). Check each shot for these problems:
- a back of a head or a profile on the person the line is about
- arms, props, hair or a foreground character covering a face
- the character too small (they should usually fill at least 20% of the frame height)
- a camera inside something: solid green means a tree, a blank frame means a character or wall
- a prop missing or wrongly hidden
- a twist clue that's invisible

Fix the problems, then rerun only those shots: `-- qa2 "0,20,21"`. Open single stills when a sheet is ambiguous. Most films need 3-5 rounds; Lucia needed 5. Check for errors with `grep -i "error\|traceback" qaN.log`.

### 8. Final render (~8-25 min)
After the last QA run, `<Film>.blend` holds the full build (check that `build.json` lists all cuts). The total frame count is `F(END_T)` (e.g. 1088). Render the two halves in parallel in the background:
```bash
"$B" -b NN_<film>/<Film>.blend --python 08_sister_blender/scripts/render_my.py -- 1 544 final > NN_<film>/rA.log 2>&1 &
"$B" -b NN_<film>/<Film>.blend --python 08_sister_blender/scripts/render_my.py -- 545 1088 final > NN_<film>/rB.log 2>&1 & wait
```
Wait for the background task's notification instead of polling. When it finishes, check the frame count and look for flat or white frames (numpy std < 6 on downscaled PNGs).

### 9. Post (`NN_<film>/post/<film>_post.py` + `final_<film>.sh`)
Copy the previous film's post script. Read [references/post-audio.md](references/post-audio.md) for its structure: SFX synths → event list at word times → sectioned score → ducked mix → two-pass -14 LUFS → ASS captions with a KEY word set. Write the new SFX, events, score sections and KEY words for this story. Run `python <film>_post.py <nframes>`, then `bash final_<film>.sh`. Copy `post/fonts` from the previous film.

### 10. Verify and deliver
- `ffprobe`: 1440x2560, nb_frames equals the render count, duration about `END_T`.
- `ffmpeg -af ebur128`: I is about -14 LUFS.
- Grab 6 frames tiled into one image and look at the captions and grade.
- Send the file with SendUserFile. Then add a paragraph about the film (premise, twist, files, new gotchas) to the memory file `reference_kreelux_blender_pipeline.md`.

## Gotchas that have cost real time
Read [references/gotchas.md](references/gotchas.md) before staging. The worst ones:
- `clear_anim()` hides any object named `PR_*`, `FX_*`, `CHALK_*` or `TIMER_*`, so give new props other prefixes.
- `finalize_cuts()` makes the last key before a cut CONSTANT. A move whose end key sits on the next cut's frame never moves, so end it at `F(t1) - 1` (the scenes files wrap `walk()` to do this).
- An object's parent can't be animated. Parent once in init, and give each group (e.g. each dog pack) its own objects.
- Iterating `collection.all_objects` while changing objects crashes Blender, so loop over `list(...)`. Zero-user materials vanish on save, so use `bpy.data.materials.get(name) or mat(...)`.
