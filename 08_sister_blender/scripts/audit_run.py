"""build, then render every Nth frame at 25% fast settings into frames/<AUD_TAG>/f_####.png"""
import bpy, os, json, time, traceback
B = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/"
G = globals()
TAG = G.get("AUD_TAG", "aud"); N = G.get("AUD_N", 6); FR = G.get("AUD_FRAMES", None)
D = B + "frames/" + TAG; os.makedirs(D, exist_ok=True)
for f in os.listdir(D):
    if f in ("DONE", "build.json"): os.remove(D + "/" + f)
for fn in ("sister_chars", "anim_core", "autocam2", "scenes", "scenes2"):
    exec(open(B + f"scripts/{fn}.py").read(), G)
def _job():
    try:
        rep = build_all2(); bpy.ops.wm.save_mainfile()
        sc = bpy.context.scene
        json.dump({"ok": True, "report": rep, "cuts": list(sc["cuts"])}, open(D + "/build.json", "w"), default=str)
        sc.render.resolution_percentage = 25; e = sc.eevee
        e.taa_render_samples = 8; e.use_raytracing = False
        q = list(FR or range(1, sc.frame_end + 1, N))
        def step():
            if not q:
                open(D + "/DONE", "w").write("ok"); return None
            f = q.pop(0); sc.frame_set(f); sc.render.filepath = f"{D}/f_{f:04d}.png"
            bpy.ops.render.render(write_still=True); return 0.02
        bpy.app.timers.register(step, first_interval=0.2)
    except Exception:
        json.dump({"ok": False, "err": traceback.format_exc()}, open(D + "/build.json", "w"))
    return None
bpy.app.timers.register(_job, first_interval=0.3)
