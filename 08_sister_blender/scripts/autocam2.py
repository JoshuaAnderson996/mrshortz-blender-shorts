"""
autocam2.py — studio framing (exec after anim_core.py).

shot2(t0, t1, prim, also=(), az=0, el=6, lens=32, fill=0.6, az_range=30, push=0.9, roll=(0,0), snap=None, fstop=2.8,
      track=None)
  prim : characters (or object names) that MUST read: whole body in frame, every body point visible from the lens.
  fill : primary group height as a share of frame height (0.6 ≈ studby medium-wide). Width is also honoured.
  az   : preferred side the camera sits on (0 = south looking north). Searched within ±az_range.
Rejects a camera if: it is inside geometry, a wall is between it and the subjects, any primary body point is hidden,
or anything that is not a primary character covers more than 4 % of the frame closer than the subjects (foreground
clutter: hair, counters, pillars, other people). Floors are allowed.
"""
import bpy, math
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

ASPECT = 1080 / 1920
FX_PREFIX = ("TIMER_", "FX_", "ZZZ_", "CHALK_")


def _dg():
    return bpy.context.evaluated_depsgraph_get()


def body_points(n, dg):
    """7 points per character: head, torso, both hands, both feet, hips."""
    pts = []
    for part in ("_Head", "_Torso", "_LeftArm", "_RightArm", "_LeftLeg", "_RightLeg"):
        o = bpy.data.objects.get(n + part)
        if not o or o.hide_render: continue
        oe = o.evaluated_get(dg)
        bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]
        c = sum(bb, Vector()) / 8
        if part in ("_LeftArm", "_RightArm"):    # hand end = lowest-ish point of the arm box
            c = min(bb, key=lambda p: p.z).lerp(c, 0.4)
        if part in ("_LeftLeg", "_RightLeg"):
            c = c.lerp(min(bb, key=lambda p: p.z), 0.5)
        pts.append(c)
    return pts


def group_info(names, f):
    sc = bpy.context.scene; sc.frame_set(f); dg = _dg()
    allp = []; bodies = {}; own = {}
    for n in names:
        if bpy.data.objects.get("RIG_" + n):
            coll = bpy.data.collections["CHR_" + n]
            ms = [o for o in coll.objects if o.type == 'MESH' and not o.hide_render]
            own[n] = set(o.name for o in ms)
            for o in ms:
                oe = o.evaluated_get(dg); allp += [oe.matrix_world @ Vector(c) for c in oe.bound_box]
            bodies[n] = body_points(n, dg)
        else:
            o = bpy.data.objects[n]; oe = o.evaluated_get(dg)
            bb = [oe.matrix_world @ Vector(c) for c in oe.bound_box]; allp += bb
            own[n] = {o.name}; bodies[n] = [sum(bb, Vector()) / 8]
    lo = Vector([min(p[i] for p in allp) for i in range(3)]); hi = Vector([max(p[i] for p in allp) for i in range(3)])
    return allp, bodies, own, lo, hi


def basis(az, el, roll=0.0):
    a, e = math.radians(az), math.radians(el)
    back = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    fwd = -back; right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd).normalized()
    return back, fwd, right, up


def fit_distance(pts, c, az, el, lens, fill):
    back, fwd, right, up = basis(az, el)
    tv = 18.0 / lens; th = tv * ASPECT
    d = 0.4
    for p in pts:
        v = p - c; x, y, z = v.dot(right), v.dot(up), v.dot(back)
        d = max(d, z + abs(x) / (th * min(0.9, fill + 0.25)), z + abs(y) / (tv * fill))
    return d


def ray(o, d, dist, skip):
    """first hit that is not in `skip` / FX / glass. returns (distance, object, normal) or None."""
    sc = bpy.context.scene; dg = _dg(); trav = 0.0; p = o.copy()
    for _ in range(10):
        hit, loc, nrm, idx, ob, m = sc.ray_cast(dg, p, d, distance=max(0.0, dist - trav))
        if not hit: return None
        nm = ob.name if ob else ""
        glass = ob is not None and ob.type == 'MESH' and any(mm and "glass" in mm.name.lower() for mm in ob.data.materials)
        if nm in skip or nm.startswith(FX_PREFIX) or glass or (ob and ob.hide_render):
            step = (loc - p).length + 0.01; trav += step; p = loc + d * 0.01
            if trav >= dist: return None
            continue
        return ((loc - o).length, nm, nrm)
    return None


def cam_inside(cam):
    votes = 0
    for d in (Vector((1, 0, 0)), Vector((-1, 0, 0)), Vector((0, 1, 0)), Vector((0, -1, 0)), Vector((0, 0, 1)), Vector((0, 0, -1))):
        r = ray(cam, d, 40, set())
        if r and r[2].dot(d) > 0 and r[0] < 0.6: votes += 1
    return votes >= 3


def evaluate(names, f, cam, tgt, lens, roll=0.0, seated=()):
    """score a camera position at frame f. lower = better. returns (score, report)."""
    allp, bodies, own, lo, hi = group_info(names, f)
    allown = set().union(*own.values())
    rep = {}
    if cam_inside(cam): return 99, {"inside": True}
    # every primary body point visible
    hidden = 0; total = 0
    for n, pts in bodies.items():
        if n in seated: pts = pts[:4]
        for p in pts:
            total += 1
            d = p - cam
            r = ray(cam, d.normalized(), d.length - 0.03, own[n])
            if r: hidden += 1; rep.setdefault("blk", r[1][:24])
    rep["hidden"] = f"{hidden}/{total}"
    # foreground clutter: grid of rays inside the frustum
    fwd = (tgt - cam).normalized(); right = fwd.cross(Vector((0, 0, 1))).normalized(); up = right.cross(fwd)
    tv = 18.0 / lens; th = tv * ASPECT
    dsub = (tgt - cam).length
    near_hits = 0; n_rays = 0
    for i in range(7):
        for j in range(11):
            x = (i / 6 * 2 - 1) * th * 0.95; y = (j / 10 * 2 - 1) * tv * 0.95
            dv = (fwd + right * x + up * y).normalized()
            n_rays += 1
            r = ray(cam, dv, dsub * 0.8, allown)
            if r and r[0] < dsub * 0.75 and abs(r[2].z) < 0.75:   # not floor/ceiling
                near_hits += 1
    rep["clutter"] = round(near_hits / n_rays, 3)
    score = hidden * 3 + max(0, rep["clutter"] - 0.04) * 60
    return score, rep


def solve2(names, f, az, el, lens, fill, az_range, seated=()):
    allp, bodies, own, lo, hi = group_info(names, f)
    c = (lo + hi) / 2
    best = None
    steps = sorted(set([0] + [s * k for k in range(5, az_range + 1, 5) for s in (1, -1)]), key=abs)
    for daz in steps:
        for de in (0, 8, -5):
            a = az + daz; e = el + de; L = lens
            back = basis(a, e)[0]
            d = fit_distance(allp, c, a, e, L, fill)
            # wall/room check from subjects outward
            r0 = max((hi - lo).x, (hi - lo).y) / 2 + 0.1
            wall = ray(c + back * r0, back, 60, set().union(*own.values()))
            room = wall[0] + r0 - 0.3 if wall else 99
            while d > room and L > 15:
                L = max(14.0, L * 0.85); d = fit_distance(allp, c, a, e, L, fill)
            short = 0.0
            if d > room:
                short = d - room; d = room
            cam = c + back * d
            s, rep = evaluate(names, f, cam, c, L, seated=seated)
            s += abs(daz) * 0.01 + abs(de) * 0.01 + short * 3.0 + (2.0 if d < 1.3 else 0)
            cand = (s, a, e, L, d, c, room, rep)
            if best is None or s < best[0]: best = cand
            if s < 0.2: return best
    return best


def shot2(t0, t1, prim, also=(), az=0, el=6, lens=32, fill=0.6, az_range=30, push=0.9, roll=(0, 0), snap=None, fstop=2.8,
          aim_z=0.0, report=None, seated=()):
    f0, f1 = F(t0), F(t1) - 1
    CUTS.append(f0)
    fm = (f0 + f1) // 2
    s, a, e, L, d, c, room, rep = solve2(list(prim), fm, az, el, lens, fill, az_range, seated)
    c = c + Vector((0, 0, aim_z))
    back, fwd, right, up = basis(a, e)
    d0 = min(room, d / max(push, 0.5) ** 0.5); d1 = min(room, d * max(push, 0.5) ** 0.5)
    start = c + back * d0; end = c + back * d1
    cam_key(f0, tuple(start), tuple(c), L, roll[0], fstop)
    if snap:
        ts, who, sf = snap
        fs = F(ts); k = (fs - f0) / max(1, f1 - f0)
        loc = start.lerp(end, k)
        cam_key(fs - 1, tuple(loc), tuple(c), L, roll[0])
        allp, bodies, own, lo, hi = group_info([who], fs)
        tgt = Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z + (hi.z - lo.z) * 0.58))
        dist = (loc - tgt).length
        Ls = max(L * 1.15, min(85, 18.0 / ((hi.z - lo.z) / sf / 2 / dist)))
        cam_key(fs + 2, tuple(loc), tuple(tgt), Ls, roll[1])
        cam_key(f1, tuple(loc.lerp(tgt, 0.06)), tuple(tgt), Ls * 1.04, roll[1])
    else:
        cam_key(f1, tuple(end), tuple(c), L, roll[1])
    info = {"t": t0, "az": a, "el": e, "lens": round(L, 1), "d": round(d, 2), "score": round(s, 2), **rep}
    if report is not None: report.append(info)
    return info


def track_shot(t0, t1, who, offset=(2.5, -3.0, -0.6), lens=24, every=4, roll=(0, 0), lead=0.15):
    """camera follows a moving character smoothly (flap-up etc.)."""
    f0, f1 = F(t0), F(t1) - 1
    CUTS.append(f0)
    sc = bpy.context.scene
    for f in list(range(f0, f1, every)) + [f1]:
        allp, bodies, own, lo, hi = group_info([who], f)
        c = (lo + hi) / 2
        k = (f - f0) / max(1, f1 - f0)
        cam_key(f, tuple(c + Vector(offset)), tuple(c + Vector((0, 0, lead))), lens, roll[0] + (roll[1] - roll[0]) * k)
