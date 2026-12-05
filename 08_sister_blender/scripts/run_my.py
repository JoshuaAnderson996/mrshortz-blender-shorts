"""run_my.py: whole sister short on MY cast + MY sets, headless.
   blender -b --python 08_sister_blender/scripts/run_my.py -- [qa_tag] [shot,shot,...]
builds world + cast -> runs the reference scenes2.build_all2() (with my_overrides) -> saves SisterMine.blend ->
renders QA stills (start / middle / end of every shot, 25 %) to 08_sister_blender/frames/<qa_tag>/ + build.json."""
import bpy, os, sys, json, time, traceback
P = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/scripts/"
FR = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/frames/"
_BLENDPATH = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/SisterMine.blend"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
TAG = argv[0] if argv else "qa_my1"
ONLY = [int(x) for x in argv[1].split(",")] if len(argv) > 1 and argv[1] else None
D = FR + TAG; os.makedirs(D, exist_ok=True)
G = globals(); t = time.time()
try:
    if os.path.exists(_BLENDPATH) and "--rebuild" not in argv:
        bpy.ops.wm.open_mainfile(filepath=_BLENDPATH)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        exec(open(P + "my_chars.py").read(), G); exec(open(P + "world_my.py").read(), G)
        build_world(); build_cast()
    for f in ("my_chars.py", "anim_core.py", "autocam2.py", "scenes.py", "scenes2.py", "my_overrides.py"):
        exec(open(P + f).read(), G)
    rep = build_all2()
    for fnt in list(bpy.data.fonts):                      # reference make_timer() tries macOS font paths
        if "System" in fnt.filepath: bpy.data.fonts.remove(fnt)
    sc = bpy.context.scene
    bpy.ops.wm.save_as_mainfile(filepath=_BLENDPATH)
    cuts = list(sc["cuts"]) + [sc.frame_end + 1]
    frames = []
    for i in range(len(cuts) - 1):
        if ONLY and i not in ONLY: continue
        a, b = cuts[i], cuts[i + 1] - 1
        frames += [(i, a + 1), (i, (a + b) // 2), (i, b - 1)]
    json.dump({"ok": True, "secs": time.time() - t, "report": rep, "cuts": cuts, "frames": frames}, open(D + "/build.json", "w"), default=str, indent=0)
    sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 8
    for i, f in frames:
        sc.frame_set(f); sc.render.filepath = f"{D}/s{i:02d}_f{f:04d}.png"; bpy.ops.render.render(write_still=True)
    print("DONE", len(frames), "stills", round(time.time() - t), "s")
except Exception:
    traceback.print_exc()
    json.dump({"ok": False, "err": traceback.format_exc()}, open(D + "/build.json", "w"))
