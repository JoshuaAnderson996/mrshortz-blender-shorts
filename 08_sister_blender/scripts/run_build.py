"""run_build.py — rebuild timeline (scenes2) then render QA stills (start/mid/end of every shot) at 25 %.
exec(open(.../run_build.py).read()) ; set QA_TAG beforehand (folder name)."""
import bpy, os, json, time, traceback
P = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/scripts/"
FR = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/frames/"
G = globals()
for f in ("sister_chars.py", "anim_core.py", "autocam2.py", "scenes.py", "scenes2.py"):
    exec(open(P + f).read(), G)
TAG = G.get("QA_TAG", "qa_v6")
ONLY = G.get("QA_ONLY", None)          # list of shot indices to render, or None = all
D = FR + TAG; os.makedirs(D, exist_ok=True)


def _job():
    t = time.time()
    try:
        rep = build_all2()
        bpy.ops.wm.save_mainfile()
        sc = bpy.context.scene
        cuts = list(sc["cuts"]) + [sc.frame_end + 1]
        frames = []
        for i in range(len(cuts) - 1):
            if ONLY and i not in ONLY: continue
            a, b = cuts[i], cuts[i + 1] - 1
            frames += [(i, a + 1), (i, (a + b) // 2), (i, b - 1)]
        json.dump({"ok": True, "secs": time.time() - t, "report": rep, "cuts": cuts, "frames": frames}, open(D + "/build.json", "w"), default=str)
        sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 8
        q = list(frames)
        def step():
            if not q:
                sc.render.resolution_percentage = 100; sc.eevee.taa_render_samples = 16
                open(D + "/DONE", "w").write("ok"); return None
            i, f = q.pop(0)
            sc.frame_set(f); sc.render.filepath = f"{D}/s{i:02d}_f{f:04d}.png"
            bpy.ops.render.render(write_still=True)
            return 0.02
        bpy.app.timers.register(step, first_interval=0.2)
    except Exception:
        json.dump({"ok": False, "err": traceback.format_exc()}, open(D + "/build.json", "w"))
    return None


for fn in ("build.json", "DONE"):
    if os.path.exists(D + "/" + fn): os.remove(D + "/" + fn)
bpy.app.timers.register(_job, first_interval=0.3)
