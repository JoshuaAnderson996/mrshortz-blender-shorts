"""run_chair.py: "In this town, we always set one EXTRA chair", headless.
   blender -b --python 08_sister_blender/scripts/run_chair.py -- [qa_tag] [shot,shot,...] [--rebuild] [--nostills]
Opens the cached set 17_chair/ChairCast.blend (or, the first time / with --rebuild, the starter base/Base.blend),
builds this film's props with build_chair_world() and caches the result. Then stages every shot with build_chair(),
saves 17_chair/Chair.blend and writes QA stills (start / middle / end of every shot, 25 %) + build.json
to 17_chair/frames/<qa_tag>/."""
import bpy, os, sys, json, time, traceback
R = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/"
P = R + "08_sister_blender/scripts/"
FR = R + "17_chair/frames/"
_BLENDPATH = R + "17_chair/Chair.blend"
_SETPATH = R + "17_chair/ChairCast.blend"
_BASE = R + "base/Base.blend"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = argv[0] if argv else "qa1"
ONLY = [int(x) for x in argv[1].split(",")] if len(argv) > 1 and argv[1] and argv[1][0].isdigit() else None
NOSTILLS = "--nostills" in argv
D = FR + TAG; os.makedirs(D, exist_ok=True)
G = globals(); t = time.time()
# every world file is exec'd so its helpers exist (world_lucia's cat(), hide_snow(), lmat()...); only this film's world is BUILT
WORLDS = ["my_chars.py", "world_my.py", "world_whistle.py", "world_gremlin.py", "world_court.py", "world_paw.py",
          "world_snow.py", "world_xmas.py", "world_lucia.py", "world_chair.py"]
try:
    cached = os.path.exists(_SETPATH) and "--rebuild" not in argv
    if not cached and not os.path.exists(_BASE):
        raise SystemExit("base/Base.blend is missing: it comes with the repo (git pull / re-clone, see setup/SETUP.md)")
    bpy.ops.wm.open_mainfile(filepath=_SETPATH if cached else _BASE)
    for f in WORLDS:
        exec(open(P + f, encoding="utf8").read(), G)
    if not cached:
        build_chair_world()
        bpy.ops.wm.save_as_mainfile(filepath=_SETPATH)
    for f in ("anim_core.py", "autocam2.py", "scenes.py", "scenes2.py", "scenes_chair.py"):
        exec(open(P + f, encoding="utf8").read(), G)
    rep = build_chair()
    sc = bpy.context.scene
    bpy.ops.wm.save_as_mainfile(filepath=_BLENDPATH)
    cuts = list(sc["cuts"]) + [sc.frame_end + 1]
    frames = []
    for i in range(len(cuts) - 1):
        if ONLY and i not in ONLY: continue
        a, b = cuts[i], cuts[i + 1] - 1
        frames += [(i, a + 1), (i, (a + b) // 2), (i, b - 1)]
    json.dump({"ok": True, "secs": time.time() - t, "report": rep, "cuts": cuts, "frames": frames}, open(D + "/build.json", "w"), default=str, indent=0)
    if not NOSTILLS:
        sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 8
        for i, f in frames:
            sc.frame_set(f); sc.render.filepath = f"{D}/s{i:02d}_f{f:04d}.png"; bpy.ops.render.render(write_still=True)
    print("DONE", len(frames), "stills", round(time.time() - t), "s")
except BaseException:
    traceback.print_exc()
    json.dump({"ok": False, "err": traceback.format_exc()}, open(D + "/build.json", "w"))
