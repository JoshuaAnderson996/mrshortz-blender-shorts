# Staging reference (scenes_<film>.py)

The scenes file is `exec`'d after my_chars, the world files, anim_core, autocam2, scenes and scenes2, so everything below is already in globals. `tools/new_film.py` writes it from `templates/scenes_film.py`: the shared helper block (taken from scenes_lucia.py), three example shots, `<film>_init()` and `build_<film>()`. Replace the example shots; the helpers and the build function rarely need changes. `scenes_lucia.py` is the full 34-shot example.

## Time and cuts
- `F(t) = round(t*24) + 1` converts seconds (from `narration_words.json`) to frames. Shots are written in seconds.
- `END_T` is the last word's end plus about 1 s. The total frame count is `F(END_T)`.
- Every `shot(t0, t1, ...)` adds a cut at `F(t0)`. `finalize_cuts()` (called in build) makes the last key before each cut CONSTANT, so a cut is a hard jump.
- End every move at `F(t1) - 1`, never on the next cut's frame (see gotchas). The local `walk()` wrapper already does this.

## Cast (CAST in my_chars.py; rigs are `RIG_<name>`, accessed with `rig(name)`)
`Narrator` (Max, the hero, red lightning shirt), `Sister`, `Brother`, `Dad`, `Teacher`, `Bully` (mohawk, black X shirt), `Coach` (big adult: mayor, Santa...), `Robber`, `Cashier`, `Grandma`, `Fire1`, `Fire2`, `Kid1` (afro, striped shirt), `Kid2` (pink-shirt girl, e.g. Lucia), `Kid3` (green "1" shirt).

Recast freely per film (Lucia used Kid2 as Lucia, Bully as Jake, Kid1 as Leo, Kid3 as Sam, Coach as the mayor). Write the mapping in the scenes file's docstring.

- Character height is about `4.75 * 0.27 * scale` m to the head top, i.e. ~1.2-1.5 m. `head_h(n)` gives it.
- Faces: `set_face(rig, frame, "Name")`. The faces live on each rig in Base.blend (`arm["faces"]`), so a name not in that list falls back to the rig's first face and prints `face not in list`. Nearly every rig has these 27:
  Aghast, Absolutely Shocked, Awkward Grin, Cheerful Grin, Concerned, Crying, Daring, Default Roblox Face, Disbelief, Don't Wake Me Up, Embarrassed, Friendly Grin, Friendly Smile, Joyous Surprise, Know It All Grin, Laughing Fun Face, Meanie, Mildly Irritated Face, Mischievous, Nervous, Optimist, Sad, Sinister, Skeptic, Sly Guy Face, Smug, Super Happy Joy (a few rigs miss one or two: check `rig(n)["faces"]` if QA prints the warning).
  Extras: `Smiling Girl` (Sister, Kid2), `Man Face` (Dad), `Drill Sergeant` (Coach, Sister), `Daring Beard` (Coach).
  New faces or new characters need the character kit (glTF models + face PNGs exported by the separate three.js project) and a cast rebuild with my_chars, which isn't part of this repo.

## Placing people
- `stage(t, {name: (x, y, z, yaw_deg)})` teleports the listed characters at `F(t)` and **parks everyone else** at OFF (0, 900, -50) in REST pose. Call it at the start of every shot.
- Yaw convention: 0 faces +Y, 180 faces -Y, -90 faces +X, 90 faces -X.
  - `yaw_to2(a, b)` = degrees(atan2(-dx, dy)), the yaw for a to face b.
  - Forward vector `(-sin yaw, cos yaw)`; right vector `(cos yaw, sin yaw)`.
  - `rel(p, yaw, (right, fwd, up))` gives a world point relative to a character.
- **Face the camera.** `face_cheat(src, dst, cam, k)` blends "look at dst" toward "look at the camera". Use k 0.45-0.6 for two-shots and 0.75-0.85 when a back or profile showed in QA. `look(src, cam)` faces the camera fully.
- Ground heights: lawns z 0.29 (`ZL`), sidewalk z 0.14 (`ZW`), Max's porch top z 0.95.
- Moving people:
  - `walk(rig, f0, f1, p0, p1, run=False)` does legs and position.
  - `key_obj(obj, f, loc=, rot=, scale=)` sets raw keys; follow it with `linear(o, f0, f1)` for constant speed.
  - `move(n, t0, t1, p1)` eases a move.

## Posing
- Pose dicts are `{bone: (x, y, z) degrees}`. Bones: Hips, Lowertorso, Uppertorso, Head, Upperarm.R/L, Lowerarm.R/L, Hand.R/L, Upperleg.R/L, Lowerleg.R/L.
  - Arm X+ raises the arm forward (90 = horizontal, 175 = straight up). Z spreads the arm sideways (R negative = out).
  - Head X+ looks down, X- looks up. Head Z turns the head.
  - Leg X+ lifts the thigh forward; Lowerleg X- bends the knee.
- Library: REST, POINT, POINT_UP, CROSS, HIPS, ARMS_UP, HANDS_UP, CRY, SHOCK, PANIC, LAUGH, BEG, SIT, HOLD, HOLD_UP, GIVE, YELL, SHRUG, WRITE (anim_core), plus PROUD and WAVE_A/B (scenes2). Films define their own at the top (Lucia: PLAY, EARS, LEASH, DRAG, CLAP, REACH, CATCH, CRADLE, CLING, SHUSH, CLIMB, SNEEZE_A/B, UNVEIL...).
- `mix(P1, P2)` merges poses (later wins).
- `pose(rig, f, P)` keys one pose.
- `hold(rig, f0, f1, P, amp)` holds a pose with breathing (nobody should ever be frozen).
- `gest(rig, f0, f1, [P1, P2], every=n)` cycles poses for lively acting.
- `head_scale(name, f, s)` keys the Head bone scale (a swollen head, a tiny head).
- Raised arms in front of a face hide it. When QA shows a hidden face, lower the arms, turn the head toward the camera or move the camera.

## Camera
- `shot(t0, t1, (cam_loc, target), (cam_loc2, target2), lens=(a, b), fstop=f)` is one camera move per shot: a slow creep, push-in or tracking move. `snap=(t, lens)` adds a punch-in on a word.
- `close(t0, t1, n, p, yaw_cam, d0, d1, lens, up, side)` (defined in scenes_lucia) gives a close-up on character n's head from direction `yaw_cam`. Use `look(p, cam)` or the character's own yaw (± 10-20°) for a frontal face.
- `shake(t0, t1, amp, rot, scale)` adds noise-modifier camera shake.
- **Framing maths (9:16, sensor 36 mm on the HEIGHT):** visible height = d*36/lens and width = d*20.25/lens (horizontal half-FOV only ~17° at 32 mm).
  - A person should fill at least ~20-25% of the frame height. At lens 24, d = 4 m gives a 6 m tall frame and a 3.4 m wide one.
  - People spread more than ~4 m apart need lens ≤ 20 or to be lined up along the depth axis.
- Wides that worked: camera 1.5-3 m high, 4-6 m from the group, lens 20-24. Close-ups: d 1.3-1.7 m, lens 28-32.
- Walking shots along the sidewalk: put the camera in the road at y = SWY - 1.9 and ahead of the walker for a three-quarter front view. Head-on down the sidewalk looks tiny.
- Rooftop or "POV" cameras must sit 0.6-0.9 m to the side of whatever they're "seeing from", or it fills the frame.
- `fstop` 2.2-2.8 for close-ups, 4-5.6 for mids, 8 for big wides.

## Props
- `prop_at(o, t, t1, loc, rot, scale)` places a prop, shows it for [t, t1) and parks it after. `place()` keys position only; `show(o, t0, t1)` keys visibility on every mesh descendant.
- Keying visibility on an empty doesn't hide its children. `show`/`hide_all` key every mesh.
- Props that interpolate between two `place()` calls drift during the shot. When one prop moves between shots, add a key at `F(next)-1/24` to hold it.
- `attach(o, name, bone, offset, rot)` parents a prop to a bone. Offsets are in bone-space studs.
  - Head bone: local Z up, -Y forward.
  - Hand and arm bones: Y runs down the bone, Z is forward.
  - Scale the child by `1/(0.27*charscale)` to work in metres.
  - Attach BEFORE the frame-1 park loop in init, or the attached props get park keys.
- Day and night: `night(t, True, fill=(x,y,z), e=energy)` (set_night plus a fill point light). `night(t, False)` switches back. Light and world keys are made CONSTANT at the end of build.
- FX meshes (hearts, notes, sneezes, bursts) are emissive alpha planes from the world file. Animate them with place/scale keys plus `linear()`.

## Init (`<film>_init()`), called once at frame 1
1. Hide other films' collections and stray objects. Copy the list from `lucia_init`, add the previous film's collection, and use `key_vis(m, 1, False)` on each mesh.
2. Attach accessories (hats, sashes, held props) to bones.
3. Park every top-level prop in your collection at frame 1 (`key_obj(o, 1, loc=PARK)`) and hide all its meshes.
4. Create lights, packs and any other per-film helpers.
5. Show anything that must be visible from frame 1 (a key_vis True at frame 1 must come before any False key).
