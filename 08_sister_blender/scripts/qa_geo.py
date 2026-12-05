"""
qa_geo.py — per-frame geometric QA for every frame of the timeline. exec() in Blender, then start_qa().
Writes frames/qa_geo.json : one record per frame with, for every on-stage character:
  clip   : [(other_object, n_intersecting_triangle_pairs)]  surface intersections vs set/props/other characters
  feet   : lowest point of the body minus floor height under it (+ = floating, - = sunk)
  inview : fraction of 8 body points inside the camera frame (head, torso, hands, feet...)
  head_in: head bbox fully inside frame
  vis    : fraction of body points visible (ray from camera not blocked by something else)
  block  : name of first blocker of the head ray
  facing : dot(head forward, dir to camera)  (1 = looking into lens, <0 = back of head)
  hpx    : head height in frame (fraction of frame height)
plus camera: inside (camera inside a mesh), near (closest surface distance)
"""
import bpy, json, os, time, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from bpy_extras.object_utils import world_to_camera_view

OUT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/frames/qa_geo.json"
SKIP_COLL = ("TREES", "LIB", "STREET_SOUTH", "PIGEON_A")
_static_cache = {}


def char_names():
    return [o.name[4:] for o in bpy.data.objects if o.name.startswith("RIG_")]


def char_meshes(n):
    c = bpy.data.collections["CHR_" + n]
    return [o for o in c.objects if o.type == 'MESH' and not o.hide_render]


def bvh_eval(o, dg):
    oe = o.evaluated_get(dg)
    me = oe.to_mesh()
    mw = oe.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    polys = [tuple(p.vertices) for p in me.polygons]
    oe.to_mesh_clear()
    if not polys: return None, verts
    return BVHTree.FromPolygons(verts, polys), verts


def static_bvh(o, dg):
    if o.name in _static_cache: return _static_cache[o.name]
    b, v = bvh_eval(o, dg)
    lo = Vector([min(p[i] for p in v) for i in range(3)]) if v else Vector()
    hi = Vector([max(p[i] for p in v) for i in range(3)]) if v else Vector()
    _static_cache[o.name] = (b, lo, hi)
    return _static_cache[o.name]


def is_static_candidate(o):
    if o.type != 'MESH' or o.hide_render: return False
    if o.name.startswith(("TIMER_", "FX_", "ZZZ_", "CHALK_", "GROUND", "YARD_GRASS")): return False
    for c in o.users_collection:
        if c.name in SKIP_COLL or c.name.startswith("CHR_"): return False
    return True


STATIC = None


def static_index():
    global STATIC
    if STATIC is None:
        STATIC = []
        for o in bpy.data.objects:
            if is_static_candidate(o):
                pts = [o.matrix_world @ Vector(c) for c in o.bound_box]
                lo = Vector([min(p[i] for p in pts) for i in range(3)]); hi = Vector([max(p[i] for p in pts) for i in range(3)])
                animated = bool(o.animation_data) or (o.parent is not None and o.parent.type == 'ARMATURE')
                STATIC.append((o, lo, hi, animated))
    return STATIC


def overlap_box(lo1, hi1, lo2, hi2, pad=0.02):
    return all(lo1[i] - pad <= hi2[i] and lo2[i] - pad <= hi1[i] for i in range(3))


def analyse_frame(f):
    sc = bpy.context.scene; sc.frame_set(f)
    dg = bpy.context.evaluated_depsgraph_get()
    cam = sc.camera; camloc = cam.matrix_world.translation
    rec = {"f": f, "chars": {}}
    # camera inside / near geometry
    near = 99.0; inside_votes = 0
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1))):
        hit, loc, nrm, idx, ob, m = sc.ray_cast(dg, camloc, d, distance=50)
        if hit:
            near = min(near, (loc - camloc).length)
            if nrm.dot(d) > 0: inside_votes += 1
    rec["cam_near"] = round(near, 3); rec["cam_inside"] = inside_votes >= 3
    on = []
    for n in char_names():
        a = bpy.data.objects["RIG_" + n]
        if a.matrix_world.translation.y > 800: continue
        on.append(n)
    bvhs = {}
    for n in on:
        parts = []
        for o in char_meshes(n):
            b, v = bvh_eval(o, dg)
            if b: parts.append((o.name, b, v))
        allv = [p for _, _, v in parts for p in v]
        lo = Vector([min(p[i] for p in allv) for i in range(3)]); hi = Vector([max(p[i] for p in allv) for i in range(3)])
        bvhs[n] = (parts, lo, hi)
    for n in on:
        parts, lo, hi = bvhs[n]
        clips = {}
        cx0, cy0 = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
        floor_names = set(); fz = None
        for dx, dy in ((0, 0), (0.08, 0), (-0.08, 0), (0, 0.08), (0, -0.08)):
            o0 = Vector((cx0 + dx, cy0 + dy, lo.z + 0.25))
            for _ in range(6):
                hit, loc, nrm, idx, ob, mm = sc.ray_cast(dg, o0, Vector((0, 0, -1)), distance=3)
                if not hit: break
                if ob and ob.name in [p[0] for p in parts]: o0 = loc + Vector((0, 0, -0.002)); continue
                floor_names.add(ob.name[:40]); fz = loc.z if fz is None else max(fz, loc.z); break
        sunk = (fz is not None and lo.z < fz - 0.04)
        # vs static/props
        for o, slo, shi, anim in static_index():
            if anim:
                pts = [o.evaluated_get(dg).matrix_world @ Vector(c) for c in o.bound_box]
                slo = Vector([min(p[i] for p in pts) for i in range(3)]); shi = Vector([max(p[i] for p in pts) for i in range(3)])
            if not overlap_box(lo, hi, slo, shi): continue
            if anim:
                sb, _ = bvh_eval(o, dg)
            else:
                sb = static_bvh(o, dg)[0]
            if not sb: continue
            k = 0
            for pn, pb, pv in parts:
                k += len(pb.overlap(sb))
            if k and (o.name[:40] not in floor_names or sunk): clips[o.name[:40]] = k
        # vs other characters
        for m in on:
            if m == n: continue
            p2, lo2, hi2 = bvhs[m]
            if not overlap_box(lo, hi, lo2, hi2): continue
            k = sum(len(pb.overlap(qb)) for _, pb, _ in parts for _, qb, _ in p2)
            if k: clips["CHAR:" + m] = k
        # feet vs floor
        footz = lo.z
        cx, cy = (lo.x + hi.x) / 2, (lo.y + hi.y) / 2
        floor = None
        hit, loc, nrm, idx, ob, mm = sc.ray_cast(dg, Vector((cx, cy, lo.z + 0.6)), Vector((0, 0, -1)), distance=5)
        # skip own body hits
        tries = 0
        while hit and ob and ob.name in [p[0] for p in parts] and tries < 5:
            hit, loc, nrm, idx, ob, mm = sc.ray_cast(dg, loc + Vector((0, 0, -0.002)), Vector((0, 0, -1)), distance=5); tries += 1
        feet = round(footz - loc.z, 3) if hit else None
        # framing
        head = bpy.data.objects[n + "_Head"].evaluated_get(dg)
        hpts = [head.matrix_world @ Vector(c) for c in head.bound_box]
        hc = sum(hpts, Vector()) / 8
        proj = [world_to_camera_view(sc, cam, p) for p in hpts]
        head_in = all(0 <= q.x <= 1 and 0 <= q.y <= 1 and q.z > 0 for q in proj)
        hpx = max(q.y for q in proj) - min(q.y for q in proj) if all(q.z > 0 for q in proj) else 0
        body_pts = [hc]
        for part in ("_Torso", "_LeftArm", "_RightArm", "_LeftLeg", "_RightLeg"):
            o = bpy.data.objects.get(n + part)
            if o and not o.hide_render:
                oe = o.evaluated_get(dg)
                body_pts.append(sum((oe.matrix_world @ Vector(c) for c in oe.bound_box), Vector()) / 8)
        body_pts.append(Vector((cx, cy, lo.z + 0.03)))
        inview = sum(1 for p in body_pts if (lambda q: 0 <= q.x <= 1 and 0 <= q.y <= 1 and q.z > 0)(world_to_camera_view(sc, cam, p))) / len(body_pts)
        own = set(p[0] for p in parts)
        vis = 0; block = None
        for i, p in enumerate(body_pts):
            d = p - camloc; L = d.length
            if L < 1e-3: continue
            o0 = camloc.copy(); dirn = d.normalized(); trav = 0; blocked = None
            for _ in range(8):
                hit, loc, nrm, idx, ob, mm = sc.ray_cast(dg, o0, dirn, distance=L - trav - 0.02)
                if not hit: break
                nm = ob.name if ob else ""
                if nm in own: break
                mats = [m.name.lower() for m in ob.data.materials if m] if ob and ob.type == 'MESH' else []
                if nm.startswith(("TIMER_", "FX_", "ZZZ_", "CHALK_")) or any("glass" in x for x in mats):
                    trav += (loc - o0).length + 0.01; o0 = loc + dirn * 0.01; continue
                blocked = nm; break
            if not blocked: vis += 1
            elif i == 0: block = blocked[:40]
        # facing
        fwd = (head.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized()
        a = bpy.data.objects["RIG_" + n]
        fwd = (a.matrix_world.to_3x3() @ Vector((0, 1, 0))).normalized() if fwd.length < 0.5 else fwd
        hb = a.pose.bones["Head"]
        fwd = -(a.matrix_world.to_3x3() @ (hb.matrix.to_3x3() @ Vector((0, 1, 0)))).normalized()
        tocam = (camloc - hc).normalized()
        rec["chars"][n] = {"clip": clips, "feet": feet, "inview": round(inview, 2), "head_in": head_in, "hpx": round(hpx, 3),
                           "vis": round(vis / len(body_pts), 2), "block": block, "facing": round(fwd.dot(tocam), 2)}
    return rec


STATE = {}


def start_qa(frames=None):
    sc = bpy.context.scene
    STATE["q"] = list(frames or range(sc.frame_start, sc.frame_end + 1))
    STATE["out"] = []; STATE["t0"] = time.time()
    def step():
        t = time.time()
        while STATE["q"] and time.time() - t < 1.5:
            f = STATE["q"].pop(0)
            try:
                STATE["out"].append(analyse_frame(f))
            except Exception as e:
                STATE["out"].append({"f": f, "err": str(e)[:200]})
        if not STATE["q"]:
            json.dump(STATE["out"], open(OUT, "w"))
            open(OUT + ".done", "w").write(str(time.time() - STATE["t0"]))
            return None
        if len(STATE["out"]) % 50 < 3:
            open(OUT + ".progress", "w").write(str(len(STATE["out"])))
        return 0.02
    for p in (OUT + ".done",):
        if os.path.exists(p): os.remove(p)
    bpy.app.timers.register(step, first_interval=0.2)
