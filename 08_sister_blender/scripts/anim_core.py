"""
anim_core.py — helpers for "My little sister copies people" (Blender, studby-style).
exec() inside Blender after sister_chars.py.  All times in SECONDS of VO_full_Roger.mp3 (48.33 s); FPS 24.

Key idea: every shot calls stage(t0, {char: (x, y, z, yaw)}) which teleports the listed characters there and parks
everybody else OFF stage, with CONSTANT keys, so cuts are clean. Motion inside a shot uses normal keys.
"""
import bpy, math, random
from mathutils import Vector, Matrix, Euler

FPS = 24
END_T = 48.33
OFF = (0.0, 900.0, -50.0)


def F(t):
    return int(round(t * FPS)) + 1


CUTS = []          # list of shot start frames (filled by shot())


def _fcurves(action):
    try:
        if action.fcurves is not None: return list(action.fcurves)
    except Exception:
        pass
    out = []
    for layer in getattr(action, "layers", []):
        for strip in layer.strips:
            for cb in strip.channelbags:
                out += list(cb.fcurves)
    return out


def fcurves(idb):
    ad = getattr(idb, "animation_data", None)
    return _fcurves(ad.action) if ad and ad.action else []


def key_obj(o, f, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert("location", frame=f)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert("rotation_euler", frame=f)
    if scale is not None: o.scale = scale; o.keyframe_insert("scale", frame=f)


def key_vis(o, f, visible):
    o.hide_render = not visible; o.hide_viewport = not visible
    o.keyframe_insert("hide_render", frame=f); o.keyframe_insert("hide_viewport", frame=f)


def key_prop(o, prop, f, v):
    o[prop] = v; o.keyframe_insert(f'["{prop}"]', frame=f)


# ------------------------------------------------------------------ rig posing
BONES = ["Lowertorso", "Uppertorso", "Head", "Upperarm.R", "Lowerarm.R", "Upperarm.L", "Lowerarm.L",
         "Upperleg.R", "Lowerleg.R", "Upperleg.L", "Lowerleg.L", "Hips"]


def prep_rig(arm):
    for b in BONES + ["Master"]:
        arm.pose.bones[b].rotation_mode = 'XYZ'


def pose(arm, f, P, hip=(0, 0, 0)):
    """P: {bone: (x, y, z) deg}. Unlisted bones -> rest. Rig faces +Y; arm X+ = raise forward;
    R arm out to side = -Z, L arm out = +Z; leg X+ = forward; head X+ = look down?, Z = turn."""
    for b in BONES:
        pb = arm.pose.bones[b]
        pb.rotation_euler = tuple(math.radians(v) for v in P.get(b, (0, 0, 0)))
        pb.keyframe_insert("rotation_euler", frame=f)
    m = arm.pose.bones["Master"]; m.location = hip; m.keyframe_insert("location", frame=f)


def mix(*poses):
    out = {}
    for p in poses:
        for k, v in p.items():
            out[k] = tuple(a + b for a, b in zip(out.get(k, (0, 0, 0)), v))
    return out


def scale_pose(P, s):
    return {k: tuple(x * s for x in v) for k, v in P.items()}


# pose library (degrees)
REST = {}
POINT = {"Upperarm.R": (92, 0, 6), "Lowerarm.R": (4, 0, 0), "Uppertorso": (0, 0, 8), "Head": (0, 0, 0)}
POINT_UP = {"Upperarm.R": (125, 0, 6), "Uppertorso": (-4, 0, 6), "Head": (-8, 0, 0)}
CROSS = {"Upperarm.R": (55, 0, -38), "Lowerarm.R": (95, 0, 0), "Upperarm.L": (55, 0, 38), "Lowerarm.L": (95, 0, 0)}
HIPS = {"Upperarm.R": (10, 0, -35), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (10, 0, 35), "Lowerarm.L": (60, 0, 0)}
ARMS_UP = {"Upperarm.R": (165, 0, -20), "Upperarm.L": (165, 0, 20), "Head": (-10, 0, 0)}
HANDS_UP = {"Upperarm.R": (150, 0, -30), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (150, 0, 30), "Lowerarm.L": (30, 0, 0), "Head": (-6, 0, 0)}
CRY = {"Upperarm.R": (70, 0, 20), "Lowerarm.R": (110, 0, 0), "Upperarm.L": (70, 0, -20), "Lowerarm.L": (110, 0, 0), "Head": (14, 0, 0), "Uppertorso": (10, 0, 0)}
SHOCK = {"Upperarm.R": (40, 0, -45), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (40, 0, 45), "Lowerarm.L": (40, 0, 0), "Uppertorso": (-8, 0, 0), "Head": (-6, 0, 0)}
PANIC = {"Upperarm.R": (130, 0, -50), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (130, 0, 50), "Lowerarm.L": (40, 0, 0), "Head": (-8, 0, 0)}
LAUGH = {"Upperarm.R": (30, 0, 10), "Lowerarm.R": (100, 0, 0), "Upperarm.L": (30, 0, -10), "Lowerarm.L": (100, 0, 0), "Uppertorso": (14, 0, 0), "Head": (-14, 0, 0)}
BEG = {"Upperarm.R": (80, 0, 20), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (80, 0, -20), "Lowerarm.L": (60, 0, 0),
       "Upperleg.R": (-10, 0, 0), "Lowerleg.R": (-95, 0, 0), "Upperleg.L": (-10, 0, 0), "Lowerleg.L": (-95, 0, 0), "Head": (-12, 0, 0)}
SIT = {"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0), "Upperleg.L": (90, 0, 0), "Lowerleg.L": (-90, 0, 0)}
HOLD_UP = {"Upperarm.R": (175, 0, -6), "Upperarm.L": (40, 0, 20), "Lowerarm.L": (60, 0, 0)}   # R hand overhead
HOLD = {"Upperarm.R": (55, 0, 12), "Lowerarm.R": (35, 0, 0), "Upperarm.L": (55, 0, -12), "Lowerarm.L": (35, 0, 0)}
GIVE = {"Upperarm.R": (80, 0, 10), "Lowerarm.R": (10, 0, 0), "Upperarm.L": (80, 0, -10), "Lowerarm.L": (10, 0, 0), "Uppertorso": (8, 0, 0)}
YELL = {"Upperarm.R": (120, 0, -55), "Lowerarm.R": (25, 0, 0), "Upperarm.L": (35, 0, 25), "Lowerarm.L": (80, 0, 0), "Uppertorso": (-8, 0, 0), "Head": (-10, 0, 0)}
SHRUG = {"Upperarm.R": (20, 0, -40), "Lowerarm.R": (70, 0, 0), "Upperarm.L": (20, 0, 40), "Lowerarm.L": (70, 0, 0), "Head": (0, 10, 0)}
FLAP_UP = {"Upperarm.R": (0, 0, -95), "Upperarm.L": (0, 0, 95)}
FLAP_DN = {"Upperarm.R": (0, 0, -25), "Upperarm.L": (0, 0, 25)}
WRITE = {"Upperarm.R": (120, 0, 0), "Lowerarm.R": (20, 0, 0), "Head": (-6, 0, 0)}
HIDE_HANDS = {"Upperarm.R": (-35, 0, 0), "Upperarm.L": (-35, 0, 0), "Head": (6, 0, 0)}
SLEEP_SIT = {"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0), "Upperleg.L": (90, 0, 0), "Lowerleg.L": (-90, 0, 0),
             "Head": (24, 0, 18), "Uppertorso": (-14, 0, 0), "Upperarm.R": (8, 0, -6), "Upperarm.L": (8, 0, 6)}


def idle(arm, f0, f1, base=None, amp=1.0, seed=0, every=14):
    """breathing + head drift + tiny arm sway layered on base — something always moves."""
    r = random.Random(seed + hash(arm.name) % 997); base = base or {}
    f = f0; i = 0
    while f < f1:
        ph = (i % 2) * 2 - 1
        add = {"Uppertorso": (2.0 * ph * amp, r.uniform(-2, 2) * amp, 0),
               "Head": (r.uniform(-4, 4) * amp, r.uniform(-4, 4) * amp, r.uniform(-8, 8) * amp),
               "Upperarm.R": (r.uniform(-3, 3) * amp, 0, -2.5 * ph * amp), "Upperarm.L": (r.uniform(-3, 3) * amp, 0, 2.5 * ph * amp)}
        pose(arm, f, mix(base, add))
        f += every + r.randint(-3, 3); i += 1
    pose(arm, f1, base)


def hold(arm, f0, f1, P, amp=0.6, seed=1):
    idle(arm, f0, f1, P, amp=amp, seed=seed)


def walk(arm, f0, f1, p0, p1, run=False, z=None):
    """root p0->p1 world (x, y, z), faces travel direction, with leg/arm swing + bob."""
    d = Vector(p1) - Vector(p0); yaw = math.atan2(-d.x, d.y)
    key_obj(arm, f0, loc=p0, rot=(0, 0, yaw)); key_obj(arm, f1, loc=p1, rot=(0, 0, yaw))
    for fc in fcurves(arm):
        if fc.data_path in ("location", "rotation_euler"):
            for k in fc.keyframe_points:
                if f0 <= k.co.x < f1: k.interpolation = 'LINEAR'
    step = 5 if run else 8
    leg = 50 if run else 32; sw = 60 if run else 32
    f = f0; s = 1
    while f <= f1:
        P = {"Upperleg.R": (leg * s, 0, 0), "Upperleg.L": (-leg * s, 0, 0),
             "Lowerleg.R": (-40 if (run and s < 0) else -10, 0, 0), "Lowerleg.L": (-40 if (run and s > 0) else -10, 0, 0),
             "Upperarm.R": (-sw * s, 0, -4), "Upperarm.L": (sw * s, 0, 4),
             "Lowerarm.R": (30 if run else 10, 0, 0), "Lowerarm.L": (30 if run else 10, 0, 0),
             "Uppertorso": (10 if run else 3, 0, 0), "Head": (-6 if run else 0, 0, 0)}
        pose(arm, f, P)
        mid = f + step // 2
        if mid <= f1: pose(arm, mid, scale_pose(P, 0.1), hip=(0, 0, 0.35 if run else 0.18))
        f += step; s = -s
    return yaw


def yaw_to(src, dst):
    d = Vector(dst) - Vector(src)
    return math.degrees(math.atan2(-d.x, d.y))


def set_face(arm, f, name):
    names = arm["faces"].split(",")
    if name not in names:
        print("face not in list", arm.name, name); name = names[0]
    arm["face"] = names.index(name)
    arm.keyframe_insert('["face"]', frame=f)


# ------------------------------------------------------------------ staging
def rig(n): return bpy.data.objects["RIG_" + n]


ALL_CAST = []


def stage(t, places):
    """places: {name: (x, y, z, yaw_deg)} — teleport at frame F(t); everyone else off stage."""
    f = F(t)
    for n in ALL_CAST:
        a = rig(n)
        if n in places:
            x, y, z, yaw = places[n]
            key_obj(a, f, loc=(x, y, z), rot=(0, 0, math.radians(yaw)))
        else:
            key_obj(a, f, loc=OFF, rot=(0, 0, 0))
            pose(a, f, REST)
    return f


def move(n, t0, t1, p1, yaw1=None, ease=True):
    """move a placed character from its staged spot to p1 between t0..t1 (keys at both ends)."""
    a = rig(n); f0, f1 = F(t0), F(t1)
    bpy.context.scene.frame_set(f0)
    key_obj(a, f0, loc=tuple(a.location), rot=tuple(a.rotation_euler))
    r = (0, 0, math.radians(yaw1)) if yaw1 is not None else tuple(a.rotation_euler)
    key_obj(a, f1, loc=p1, rot=r)


# ------------------------------------------------------------------ camera
CAM = None


def camera():
    global CAM
    cam = bpy.data.objects.get("CAM")
    if not cam:
        cam = bpy.data.objects.new("CAM", bpy.data.cameras.new("CAM")); bpy.context.scene.collection.objects.link(cam)
    cam.animation_data_clear(); cam.data.animation_data_clear()
    cam.data.sensor_width = 36; cam.data.clip_start = 0.05; cam.data.clip_end = 900
    cam.data.dof.use_dof = True; cam.data.dof.aperture_fstop = 2.8
    foc = bpy.data.objects.get("CAM_FOCUS") or bpy.data.objects.new("CAM_FOCUS", None)
    if foc.name not in bpy.context.scene.collection.objects: bpy.context.scene.collection.objects.link(foc)
    foc.animation_data_clear()
    cam.data.dof.focus_object = foc
    bpy.context.scene.camera = cam
    CAM = cam
    return cam


def cam_key(f, loc, target, lens, roll=0.0, fstop=None):
    cam = CAM
    cam.location = loc
    d = Vector(target) - Vector(loc)
    e = d.to_track_quat('-Z', 'Y').to_euler('XYZ', cam.rotation_euler)
    if roll: e.rotate_axis('Z', math.radians(roll))
    cam.rotation_euler = e
    cam.keyframe_insert("location", frame=f); cam.keyframe_insert("rotation_euler", frame=f)
    cam.data.lens = lens; cam.data.keyframe_insert("lens", frame=f)
    if fstop: cam.data.dof.aperture_fstop = fstop; cam.data.keyframe_insert("dof.aperture_fstop", frame=f)
    foc = bpy.data.objects["CAM_FOCUS"]; foc.location = target; foc.keyframe_insert("location", frame=f)


def shot(t0, t1, a, b, lens=(35, 35), roll=(0, 0), snap=None, fstop=2.8):
    """a, b = (cam_loc, target) at shot start/end. snap=(t, lens_after) adds a hard zoom-in punch on a word."""
    f0, f1 = F(t0), F(t1) - 1
    CUTS.append(f0)
    cam_key(f0, a[0], a[1], lens[0], roll[0], fstop)
    if snap:
        ts, lz = snap
        fs = F(ts)
        # interpolate position along the move for the snap frames
        k = (fs - f0) / max(1, f1 - f0)
        loc = Vector(a[0]).lerp(Vector(b[0]), k); tgt = Vector(a[1]).lerp(Vector(b[1]), k)
        cam_key(fs - 1, loc, tgt, lens[0] + (lens[1] - lens[0]) * k, roll[0])
        cam_key(fs + 2, loc, tgt, lz, roll[1])
        cam_key(f1, b[0], b[1], lz + 4, roll[1])
    else:
        cam_key(f1, b[0], b[1], lens[1], roll[1])


def finalize_cuts():
    """CONSTANT interpolation on the last key before every cut (camera + rigs + props) so nothing slides across cuts,
    and smooth ease elsewhere."""
    cuts = sorted(set(CUTS))
    def shot_of(x):
        s = 0
        for i, c in enumerate(cuts):
            if x >= c - 0.01: s = i
        return s
    ids = [o for o in bpy.data.objects if o.animation_data and o.animation_data.action] + \
          [c for c in bpy.data.cameras if c.animation_data and c.animation_data.action]
    for idb in ids:
        for fc in fcurves(idb):
            if fc.data_path.startswith(('["face"]', 'hide_')):
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
                continue
            pts = sorted(fc.keyframe_points, key=lambda k: k.co.x)
            for i, k in enumerate(pts):
                if i + 1 < len(pts) and shot_of(pts[i + 1].co.x) != shot_of(k.co.x):
                    k.interpolation = 'CONSTANT'
                elif k.interpolation == 'CONSTANT':
                    pass
                elif k.interpolation != 'LINEAR':
                    k.interpolation = 'BEZIER'; k.handle_left_type = k.handle_right_type = 'AUTO_CLAMPED'
            fc.update()


# ------------------------------------------------------------------ props
def prop_coll():
    c = bpy.data.collections.get("FX_PROPS") or bpy.data.collections.new("FX_PROPS")
    if c.name not in bpy.context.scene.collection.children: bpy.context.scene.collection.children.link(c)
    return c


def attach(o, n, bone, offset=(0, 0, 0), rot=(0, 0, 0)):
    """parent object o to character n's bone with a local offset (bone space, metres)."""
    a = rig(n)
    o.parent = a; o.parent_type = 'BONE'; o.parent_bone = bone
    o.matrix_parent_inverse = Matrix.Identity(4)
    o.location = Vector(offset); o.rotation_euler = Euler([math.radians(v) for v in rot])


def emission_mat(name, col, strength=4.0, alpha=1.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength
    b.inputs["Alpha"].default_value = alpha
    return m
