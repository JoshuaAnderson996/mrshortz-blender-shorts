# Gotchas (learned the hard way, film by film)

## Animation system
- `clear_anim()` hides and un-animates every object whose name starts `PR_`, `FX_`, `CHALK_` or `TIMER_`. New props need other prefixes (the Christmas presents became `GF_*`).
- `finalize_cuts()` makes the last key before a cut CONSTANT, so a move whose end key sits exactly on the next cut frame never moves. End moves at `F(t1) - 1`.
- `key_vis(obj, f, False)` with no earlier True key hides the object from frame 1. Key True at frame 1 (or the first frame it should show) before any False.
- `key_vis` on an empty doesn't hide its children. Key every mesh descendant (`show()`/`hide_all()` do this).
- **An object's parent can't be animated.** Set parenting once in init. When groups change hands (dog packs led by different walkers), give each group its own objects (PACK_M/L/S/J each own their pups).
- Attach props to bones BEFORE the frame-1 park loop in init, or they get park keys and fly off.
- A prop placed with two `place()` keys interpolates (Bezier) between them and drifts through the earlier shot. Add a holding key one frame before the change. The template's `prop_at()` makes its placement key CONSTANT for this reason (Lucia's older copy doesn't).
- Printed faces of props (signs, plaques) must be on local +Y: `yaw_to2(prop, camera)` points +Y at the camera. A plane with `rot=(90, 0, 180)` faces +Y and reads the right way round.
- `matrix_world` read right after `frame_set` inside the build can be stale. Compute positions analytically, or use `evaluated_get`.

## Setup and portability
- Scripts find the project root themselves (`$MRSHORTZ_ROOT`, else two folders up from the script; Blender sets `__file__` for `--python` scripts and the exec'd files share it). Don't hardcode paths in new files.
- Textures, faces and other images must be packed into the .blend (`image.pack()`) to survive on another PC; `tmat()` does it. Base.blend was saved with `bpy.ops.file.pack_all()`.
- Base.blend holds every film's sets except 15_xmas's. The old films' run files open their own `*Cast.blend` (not in git), so only Lucia and new films rebuild on a fresh clone.

## Blender stability
- Iterating `collection.all_objects` while hiding, keying or changing objects can crash with EXCEPTION_ACCESS_VIOLATION in `Collection_all_objects_next`. Always iterate over `list(c.all_objects)`.
- Zero-user materials are purged on save, so a material created in the world build can be gone from the cached Cast.blend. Use `bpy.data.materials.get("Name") or mat(...)`.
- PIL isn't importable under `python -I`. Run your own texture and post scripts with plain `python`.

## Cameras and faces
- A blank or flat first frame usually means the camera starts inside a character or wall. A solid green frame means it's inside a tree (see the tree table in world-and-street.md).
- A rooftop "POV" camera placed over the cat fills the frame with cat. Offset it 0.6-0.9 m sideways.
- A camera above a roof can't see people at the wall below: the eave hides them. Shoot ladder action from the lawn, with the climber turned to face out.
- A low camera on someone looking up (head X-) shows only the chin. Raise the camera to ~2.4 m or tip the head down (X+ 10-20).
- Raised-arm poses (REACH, PLAY, SNEEZE) cover faces. Lower the arms, or turn the character more toward the camera with `face_cheat(..., 0.8)`.
- autocam2's `shot2` backs far off for spread groups in 9:16. Use manual `shot()` for wides.
- A camera running along a long counter or wall fills the frame with it.
- Giant props need the camera above the snout, or the front face hides the eyes and ears. A ×480 giant face only reads from ~100 m away.
- Open-roof dioramas get full sun, so pale walls and floors wash out. Use mid-tone colours.
- One-sided signs read mirrored when the camera sees them from behind.

## Characters
- my_chars rigs: head and torso bones point BACK (-Y) with Z up. Facing = -bone Y.
- attach() offsets are in bone-space studs. Head bone: local Z up, -Y forward. Hand and arm bones: Y down the bone, Z forward. An attached prop's rot X+ droops forward/down and X- points up.
- Hide accessories that fight added hats (e.g. `Coach_Acc_607702162`, the red cap).
- Hide a character's body meshes while they're sealed inside something, or hair pokes through.

## Audio, captions, delivery
- If the user changes the script after the voice is made, regenerate the voice. Every shot time depends on narration_words.json.
- One-pass loudnorm lands around -15.7 LUFS. The post scripts do measure → gain → limit → re-measure until within 0.15 of -14.
- Git Bash mangles `C:\` and apostrophe paths for ffmpeg. Use `C:/...`.
- Render halves run in parallel: two Blender processes take about 8-25 min. `render_my.py` is restartable (it skips frames on disk), so a stopped render resumes with the same command.

## Process
- Show the user the script before spending voice credits, and keep anything they ask to keep (names, catchphrases) word for word.
- Never deliver without reading every QA contact sheet. The user has rejected videos over back-of-head shots.
- After delivery, add the film to the README's films table and put any new, generally useful gotcha in this file.
