"""run_snow.py: "In this town, it SNOWS every Sunday" (snow globe), headless.
   blender -b --python 08_sister_blender/scripts/run_gremlin.py -- [qa_tag] [shot,shot,...] [--rebuild]
builds world + whistle world + cast -> scenes_whistle.build_whistle() -> saves 14_snow/Snow.blend ->
QA stills (start / middle / end of every shot, 25 %) to 14_snow/frames/<qa_tag>/ + build.json."""
import bpy, os, sys, json, time, traceback
R = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/"
P = R + "08_sister_blender/scripts/"
FR = R + "14_snow/frames/"
_BLENDPATH = R + "14_snow/Snow.blend"
_SETPATH = R + "14_snow/SnowCast.blend"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = argv[0] if argv else "qa1"
ONLY = [int(x) for x in argv[1].split(",")] if len(argv) > 1 and argv[1] and argv[1][0].isdigit() else None
NOSTILLS = "--nostills" in argv
D = FR + TAG; os.makedirs(D, exist_ok=True)
G = globals(); t = time.time()
EXTRA = ["Mischievous", "Sinister", "Don't Wake Me Up", "Optimist", "Friendly Smile", "Know It All Grin", "Smug", "Sly Guy Face", "Daring", "Super Happy Joy", "Laughing Fun Face", "Sad", "Embarrassed", "Meanie", "Mildly Irritated Face", "Awkward Grin", "Friendly Grin", "Joyous Surprise", "Aghast", "Skeptic", "Nervous", "Concerned", "Absolutely Shocked", "Cheerful Grin", "Default Roblox Face", "Disbelief", "Crying"]
def _faces():
    for n, spec in G["CAST"].items():
        for f in EXTRA:
            if f not in spec["faces"]: spec["faces"].append(f)
try:
    if os.path.exists(_SETPATH) and "--rebuild" not in argv:
        bpy.ops.wm.open_mainfile(filepath=_SETPATH)
        exec(open(P + "my_chars.py").read(), G); exec(open(P + "world_my.py").read(), G); exec(open(P + "world_whistle.py").read(), G); exec(open(P + "world_gremlin.py").read(), G); exec(open(P + "world_court.py").read(), G); exec(open(P + "world_paw.py").read(), G); exec(open(P + "world_snow.py").read(), G); _faces()
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        exec(open(P + "my_chars.py").read(), G); exec(open(P + "world_my.py").read(), G); exec(open(P + "world_whistle.py").read(), G); exec(open(P + "world_gremlin.py").read(), G); exec(open(P + "world_court.py").read(), G); exec(open(P + "world_paw.py").read(), G); exec(open(P + "world_snow.py").read(), G); _faces()
        build_world(); build_paw_world(); build_snow_world(); build_cast()
        bpy.ops.wm.save_as_mainfile(filepath=_SETPATH)
    for f in ("anim_core.py", "autocam2.py", "scenes.py", "scenes2.py", "scenes_snow.py"):
        exec(open(P + f).read(), G)
    rep = build_snow()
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
except Exception:
    traceback.print_exc()
    json.dump({"ok": False, "err": traceback.format_exc()}, open(D + "/build.json", "w"))
