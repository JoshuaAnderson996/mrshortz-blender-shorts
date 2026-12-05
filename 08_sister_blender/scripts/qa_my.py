"""headless qa_geo over SisterMine.blend: blender -b 08_sister_blender/SisterMine.blend --python qa_my.py -- [step]
Writes frames/qa_geo.json then prints a per-shot problem summary (clip/feet/head_in/vis/facing)."""
import bpy, sys, os, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
step = int(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv and len(sys.argv) > sys.argv.index("--") + 1 else 6
G = {"__name__": "qa"}; exec(open(os.path.join(HERE, "qa_geo.py"), encoding="utf8").read(), G)
sc = bpy.context.scene; t0 = time.time(); out = []
for f in range(sc.frame_start, sc.frame_end + 1, step):
    try: out.append(G["analyse_frame"](f))
    except Exception as e: out.append({"f": f, "err": str(e)[:200]})
json.dump(out, open(G["OUT"], "w"))
print(f"QA {len(out)} frames in {time.time() - t0:.0f}s")
errs = [r for r in out if "err" in r]
if errs: print("ERRORS", len(errs), errs[:3])
# shots from timeline markers / camera binds
marks = sorted((m.frame, m.camera.name if m.camera else m.name) for m in sc.timeline_markers)
def shot(f):
    s = None
    for fr, n in marks:
        if fr <= f: s = n
    return s
bad = {}
for r in out:
    if "chars" not in r: continue
    for n, c in r["chars"].items():
        if c["inview"] < 0.3: continue           # off-stage / not in this shot
        probs = []
        cl = [(o, k) for o, k in c["clip"].items() if k >= 8]
        if cl: probs.append("clip " + ",".join(f"{o}:{k}" for o, k in cl[:3]))
        if c["feet"] is not None and abs(c["feet"]) > 0.12: probs.append(f"feet {c['feet']:+.2f}")
        if not c["head_in"] and c["hpx"] > 0.05: probs.append("head cut")
        if c["vis"] < 0.5: probs.append(f"vis {c['vis']} by {c['block']}")
        if probs: bad.setdefault((shot(r["f"]), n), []).append((r["f"], probs))
for (s, n), lst in sorted(bad.items(), key=lambda x: x[1][0][0]):
    print(f"{s} {n}: {len(lst)}x  first f{lst[0][0]} {'; '.join(lst[0][1])}")
