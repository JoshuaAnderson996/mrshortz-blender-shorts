"""
scenes_gremlin.py: "In this town, only my brother and I can see the GREMLIN" — every shot, timed to
11_gremlin/audio/narration_words.json.  exec after: my_chars, world_my, world_whistle, world_gremlin, anim_core,
autocam2, scenes, scenes2.   build_gremlin() -> REPORT
"""
import bpy, math, random
from mathutils import Vector, Matrix

END_T = 49.30
REPORT = []
ZL, ZW, ZP, ZR = 0.29, 0.14, 0.06, 0.02
X0 = -200.0
CROWD = ["Dad", "Teacher", "Coach", "Cashier", "Grandma", "Fire1", "Fire2", "Kid1", "Kid2", "Kid3", "Bully", "Sister"]
CROWD_AT = {"Dad": (3.0, -9.0), "Teacher": (-3.2, -9.6), "Coach": (5.6, -11.4), "Cashier": (-5.8, -11.0), "Grandma": (1.2, -12.2),
            "Fire1": (-1.6, -12.6), "Fire2": (7.6, -8.4), "Kid1": (-7.4, -8.0), "Kid2": (4.6, -14.6), "Kid3": (-4.2, -14.8),
            "Bully": (0.0, -16.4), "Sister": (-8.4, -13.6)}
KIDS_AT = {"Narrator": (-0.6, -3.0), "Brother": (0.6, -3.2)}
REVEAL_T = 35.26
SHOW_OVER_T = 44.38
SPOT_E = 90000.0
WASH_E = 700000.0
WORK_E = 2200.0

LOOK_UP = {"Head": (-28, 0, 0)}
YELL2 = {"Upperarm.R": (150, 0, -20), "Lowerarm.R": (10, 0, 0), "Upperarm.L": (40, 0, 30), "Lowerarm.L": (70, 0, 0), "Head": (-10, 0, 0), "Uppertorso": (-8, 0, 0)}
POINT_F = {"Upperarm.R": (92, 0, 4), "Lowerarm.R": (2, 0, 0), "Uppertorso": (0, 0, 4)}


def ob(n): return bpy.data.objects[n]


def P0(dx, dy, z=ZP): return (X0 + dx, dy, z)


def bone_world(n, bone, f):
    bpy.context.scene.frame_set(f)
    a = rig(n); pb = a.pose.bones[bone]
    return a.matrix_world @ pb.head


def shake(t0, t1, amp=0.05, rot=0.6):
    f0, f1 = F(t0), F(t1) - 1
    for fc in fcurves(CAM):
        if fc.data_path not in ("location", "rotation_euler"): continue
        m = fc.modifiers.new('NOISE'); m.scale = 1.6; m.phase = random.random() * 50
        m.strength = amp * 2 if fc.data_path == "location" else math.radians(rot) * 2
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 1; m.blend_out = 1


def vis_tree(o, f, on):
    for x in [o] + list(o.children_recursive):
        key_vis(x, f, on)


# ---------------------------------------------------------------- gremlin animation
GR = ("GR0", "GR1", "GR2")
D2R = math.radians


def gplace(n, f, loc, yaw):
    key_obj(ob(n), f, loc=loc, rot=(0, 0, D2R(yaw)))


def gpose(n, f, armL=(0, 0, 0), armR=(0, 0, 0), legL=0, legR=0, head=(0, 0, 0), lean=0, bob=0.0, ears=0):
    key_obj(ob(n + "_ARML"), f, rot=tuple(D2R(v) for v in armL))
    key_obj(ob(n + "_ARMR"), f, rot=tuple(D2R(v) for v in armR))
    key_obj(ob(n + "_LEGL"), f, rot=(D2R(legL), 0, 0)); key_obj(ob(n + "_LEGR"), f, rot=(D2R(legR), 0, 0))
    key_obj(ob(n + "_HEAD"), f, rot=tuple(D2R(v) for v in head))
    key_obj(ob(n + "_BODY"), f, loc=(0, 0, 0.20 + bob), rot=(D2R(lean), 0, 0))
    key_obj(ob(n + "_EARL"), f, rot=(0, D2R(18 + ears), 0)); key_obj(ob(n + "_EARR"), f, rot=(0, D2R(-18 - ears), 0))


def g_stage(t, places):
    f = F(t)
    for n in GR:
        if n in places:
            x, y, z, yaw = places[n]; gplace(n, f, (x, y, z), yaw)
        else:
            gplace(n, f, (0, 900, -50), 0)
        gpose(n, f)


def g_idle(n, f0, f1, every=7, amp=1.0, **base):
    r = random.Random(hash(n) % 1000 + f0); f = f0; k = 0
    while f < f1:
        b = dict(base)
        hx, hy, hz = b.get("head", (0, 0, 0))
        b["head"] = (hx + r.uniform(-5, 5) * amp, hy + r.uniform(-7, 7) * amp, hz + r.uniform(-8, 8) * amp)
        b["ears"] = b.get("ears", 0) + (8 if k % 2 else -4) * amp
        b["bob"] = b.get("bob", 0.0) + (0.006 if k % 2 else 0.0) * amp
        gpose(n, f, **b); f += every + r.randint(-1, 2); k += 1
    gpose(n, f1, **base)


def g_walk(n, t0, t1, p0, p1, step=3, head=(0, 0, 0), armL=None, armR=None):
    f0, f1 = F(t0), F(t1)
    d = Vector(p1) - Vector(p0); yaw = math.degrees(math.atan2(-d.x, d.y))
    gplace(n, f0, p0, yaw); gplace(n, f1, p1, yaw)
    for fc in fcurves(ob(n)):
        for k in fc.keyframe_points:
            if f0 <= k.co.x < f1: k.interpolation = 'LINEAR'
    f = f0; s = 1
    while f <= f1:
        gpose(n, f, armL=armL or (-30 * s, 0, 0), armR=armR or (30 * s, 0, 0), legL=38 * s, legR=-38 * s,
              head=head, bob=0.0, lean=6, ears=4 * s)
        if f + 1 <= f1: gpose(n, f + 1, armL=armL or (-10 * s, 0, 0), armR=armR or (10 * s, 0, 0), legL=10 * s, legR=-10 * s, head=head, bob=0.02, lean=6)
        f += step; s = -s
    return yaw


def yaw_face(src, dst):
    d = Vector(dst) - Vector(src)
    return math.degrees(math.atan2(-d.x, d.y))


# ---------------------------------------------------------------- set-state helpers
def bg(): return next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND')


def lights_key(f, reveal):
    """day (dusk sun + world) vs studio (black world, spots + shelf wash)."""
    b = bg(); b.inputs["Strength"].default_value = 0.0 if reveal else 1.0; b.inputs["Strength"].keyframe_insert("default_value", frame=f)
    s = ob("SUN").data; s.energy = 0.0 if reveal else 3.0; s.keyframe_insert("energy", frame=f)
    for i in range(6):
        L = ob(f"STU_Spot{i}").data; L.energy = SPOT_E if reveal else 0.0; L.keyframe_insert("energy", frame=f)
    for i in range(3):
        L = ob(f"STU_Wash{i}").data; L.energy = WASH_E if reveal else 0.0; L.keyframe_insert("energy", frame=f)


def spot_off(i, f):
    L = ob(f"STU_Spot{i}").data; L.energy = 0.0; L.keyframe_insert("energy", frame=f)
    m = bpy.data.materials[f"STU_LensMat{i}"].node_tree.nodes["Principled BSDF"]
    m.inputs["Emission Strength"].default_value = 0.0; m.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def kid_fill():
    o = bpy.data.objects.get("FX_KidFill")
    if not o:
        L = bpy.data.lights.new("FX_KidFill", 'AREA'); L.size = 2.5; L.color = (1.0, 0.86, 0.66)
        o = bpy.data.objects.new("FX_KidFill", L); bpy.context.scene.collection.objects.link(o)
    o.location = (X0 + 0.5, -7.5, 1.9)
    o.rotation_euler = (Vector((X0 + 0.5, -2.4, 0.7)) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_shadow = False
    return o


def work_key(f, on):
    L = ob("STU_Work").data; L.energy = WORK_E if on else 0.0; L.keyframe_insert("energy", frame=f)
    K = kid_fill().data; K.energy = 260.0 if on else 0.0; K.keyframe_insert("energy", frame=f)
    m = bpy.data.materials["STU_BulbMat"].node_tree.nodes["Principled BSDF"]
    m.inputs["Emission Strength"].default_value = 8.0 if on else 0.0; m.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)


def studio_vis(f, on):
    for cn in ("STUDIO", "SKYSHEET"):
        for o in list(bpy.data.collections[cn].all_objects):
            if o.name.startswith("STU_SRC_") or (o.name.startswith(("STU_H11", "STU_T11"))): continue
            key_vis(o, f, on)
    key_vis(ob("SQ_Studio"), f, on)


def const_all():
    """lights / world / shape keys / materials -> CONSTANT except the sheet fall (linear)."""
    ids = [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT'] + \
          [bpy.data.materials[n].node_tree for n in [m.name for m in bpy.data.materials] if n.startswith(("STU_LensMat", "STU_BulbMat"))]
    for idb in ids:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def crowd_flat(f, flat):
    for n in CROWD:
        a = rig(n); s = a.get("s0")
        if s is None:
            s = tuple(a.scale); a["s0"] = s
        key_obj(a, f, scale=(s[0], s[1] * (0.06 if flat else 1.0), s[2]))


def cut_frames(): return sorted(set(CUTS))


# ====================================================================== SHOTS
def s_open():
    # 0.00-1.44  kids on the lawn
    t0, t1 = 0.0, 1.44
    np_, bp = (-1.0, -21.5), (0.2, -21.8)
    stage(t0, {"Narrator": (*np_, ZL, 186), "Brother": (*bp, ZL, 172)})
    g_stage(t0, {})
    N, B = rig("Narrator"), rig("Brother")
    set_face(N, F(t0), "Concerned"); set_face(B, F(t0), "Nervous")
    hold(N, F(t0), F(t1), HIDE_HANDS, amp=0.5); hold(B, F(t0), F(t1), HIDE_HANDS, amp=0.6)
    shot2(t0, t1, ["Narrator", "Brother"], az=0, el=4, lens=32, fill=0.62, push=0.86, report=REPORT)
    # 1.44-2.32  the gremlin on the mailbox, kids behind it
    t0, t1 = 1.44, 2.32
    stage(t0, {"Narrator": (-0.4, -23.9, ZL, 188), "Brother": (0.6, -24.1, ZL, 176)})
    set_face(N, F(t0), "Aghast"); set_face(B, F(t0), "Absolutely Shocked")
    hold(N, F(t0), F(t1), SHOCK2, amp=0.5); hold(B, F(t0), F(t1), SHOCK2, amp=0.5)
    g_stage(t0, {"GR0": (1.2, -26.38, 1.40, 186)})
    gpose("GR0", F(t0), legL=80, legR=80, armL=(20, 0, 30), armR=(20, 0, -30), head=(4, 0, 0))
    gpose("GR0", F(1.75), legL=70, legR=88, armL=(20, 0, 30), armR=(165, 0, -10), head=(8, 0, -6), ears=10)
    gpose("GR0", F(1.95), legL=88, legR=70, armL=(20, 0, 30), armR=(150, 0, -35), head=(8, 0, 6))
    gpose("GR0", F(2.15), legL=70, legR=88, armL=(20, 0, 30), armR=(165, 0, -10), head=(8, 0, -6), ears=10)
    shot(t0, t1, ((1.6, -28.3, 1.95), (1.0, -25.6, 1.42)), ((1.55, -28.0, 1.93), (1.0, -25.6, 1.42)), lens=(32, 34), fstop=2.8)


def s_monday():
    # 2.32-3.35  walks the sidewalk toward camera; Grandma behind, doesn't notice
    t0, t1 = 2.32, 3.35
    stage(t0, {"Grandma": (-9.2, -27.4, ZW, -90)})
    walk(rig("Grandma"), F(t0), F(t1), (-9.2, -27.4, ZW), (-6.6, -27.4, ZW))
    set_face(rig("Grandma"), F(t0), "Friendly Smile")
    g_stage(t0, {})
    g_walk("GR0", t0, t1, (-6.0, -27.9, ZW), (-3.6, -27.9, ZW), head=(4, 0, 0))
    shot(t0, t1, ((-1.9, -28.45, 0.6), (-4.9, -27.8, 0.62)), ((-2.0, -28.4, 0.58), (-4.2, -27.85, 0.55)), lens=(58, 62), fstop=4.0)
    # 3.35-3.82  knee-high next to Dad
    t0, t1 = 3.35, 3.82
    dp = (-2.2, -20.0)
    stage(t0, {"Dad": (*dp, 0.295, 182)})
    D = rig("Dad"); set_face(D, F(t0), "Man Face"); hold(D, F(t0), F(t1), HIDE_HANDS, amp=0.4)
    g_stage(t0, {"GR0": (-1.62, -20.35, 0.295, 186)})
    g_idle("GR0", F(t0), F(t1), armL=(10, 0, 40), armR=(10, 0, -40), head=(6, 0, 0))
    shot(t0, t1, ((-1.9, -23.9, 0.95), (-1.95, -20.1, 0.82)), ((-1.9, -23.6, 0.92), (-1.95, -20.1, 0.80)), lens=(36, 37), fstop=4.0)
    # 3.82-4.66  "Grey." face close-up
    t0, t1 = 3.82, 4.66
    stage(t0, {"Dad": (*dp, 0.295, 182)}); hold(D, F(t0), F(t1), HIDE_HANDS, amp=0.3)
    g_stage(t0, {"GR0": (-1.62, -20.35, 0.295, 186)})
    gpose("GR0", F(t0), armL=(10, 0, 40), armR=(10, 0, -40), head=(10, 0, 0))
    gpose("GR0", F(4.2), armL=(10, 0, 40), armR=(10, 0, -40), head=(14, 8, 10), ears=16)
    gpose("GR0", F(t1) - 1, armL=(10, 0, 40), armR=(10, 0, -40), head=(12, -4, -4), ears=4)
    shot(t0, t1, ((-1.52, -21.35, 0.74), (-1.6, -20.3, 0.70)), ((-1.53, -21.22, 0.735), (-1.6, -20.3, 0.70)), lens=(44, 46), fstop=2.0)
    # 4.66-5.90  the tool belt
    t0, t1 = 4.66, 5.90
    stage(t0, {"Dad": (*dp, 0.295, 182)}); hold(D, F(t0), F(t1), HIDE_HANDS, amp=0.3)
    g_stage(t0, {"GR0": (-1.62, -20.35, 0.295, 186)})
    for k, f in enumerate(range(F(t0), F(t1), 5)):
        gpose("GR0", f, armL=(10, 0, 40), armR=((28 if k % 2 else 14), 0, (-12 if k % 2 else -18)), head=(-14, 0, 0), lean=4)
    shot(t0, t1, ((-1.48, -21.2, 0.56), (-1.6, -20.33, 0.5)), ((-1.5, -21.1, 0.55), (-1.6, -20.33, 0.5)), lens=(40, 42), fstop=2.2)


def s_stop():
    # 5.90-7.32  folds the stop sign in half
    t0, t1 = 5.90, 7.32
    stage(t0, {})
    g_stage(t0, {"GR0": (-9.55, -27.78, ZW, -90)})
    h = ob("SS_HINGE")
    gpose("GR0", F(t0), armL=(150, 0, 10), armR=(150, 0, -10), legL=-10, legR=10, head=(10, 0, 0))
    gplace("GR0", F(6.12), (-9.3, -27.78, ZW + 0.55), -90)                     # jump, grab the pole
    gpose("GR0", F(6.12), armL=(175, 0, 0), armR=(175, 0, 0), legL=30, legR=-10, head=(18, 0, 0), ears=20)
    key_obj(h, F(6.20), rot=(0, 0, 0))
    key_obj(h, F(6.45), rot=(0, D2R(-40), 0))
    key_obj(h, F(6.72), rot=(0, D2R(-150), 0))
    key_obj(h, F(6.86), rot=(0, D2R(-168), 0)); key_obj(h, F(7.0), rot=(0, D2R(-160), 0)); key_obj(h, F(7.15), rot=(0, D2R(-163), 0))
    gplace("GR0", F(6.5), (-9.45, -27.78, ZW + 0.25), -90)
    gpose("GR0", F(6.5), armL=(150, 0, 20), armR=(150, 0, -20), legL=20, legR=0, head=(10, 0, 0))
    gplace("GR0", F(6.8), (-10.25, -27.9, ZW), -60)
    gpose("GR0", F(6.8), armL=(60, 0, 40), armR=(60, 0, -40), legL=-20, legR=20, head=(6, 0, 0))
    gplace("GR0", F(t1) - 1, (-10.25, -27.9, ZW), -40)
    gpose("GR0", F(t1) - 1, armL=(170, 0, 30), armR=(20, 0, -40), head=(10, 0, 10), ears=14)
    shot(t0, t1, ((-8.7, -30.5, 0.95), (-9.5, -27.7, 1.15)), ((-8.8, -30.2, 0.9), (-9.6, -27.7, 1.05)), lens=(38, 40), fstop=4.0)
    # 7.32-8.04  "Nobody looked." Coach + Cashier stroll past
    t0, t1 = 7.32, 8.04
    stage(t0, {"Coach": (-13.2, -27.55, ZW, -90), "Cashier": (-13.9, -28.25, ZW, -90)})
    walk(rig("Coach"), F(t0), F(t1), (-13.2, -27.55, ZW), (-11.6, -27.55, ZW))
    walk(rig("Cashier"), F(t0), F(t1), (-13.9, -28.25, ZW), (-12.3, -28.25, ZW))
    set_face(rig("Coach"), F(t0), "Cheerful Grin"); set_face(rig("Cashier"), F(t0), "Cheerful Grin")
    g_stage(t0, {"GR0": (-10.3, -28.1, ZW, -70)})
    g_idle("GR0", F(t0), F(t1), armL=(120, 0, 30), armR=(120, 0, -30), head=(10, 0, 0))
    shot(t0, t1, ((-8.6, -30.0, 0.95), (-10.9, -28.0, 0.85)), ((-8.75, -29.85, 0.93), (-10.9, -28.0, 0.85)), lens=(36, 38), fstop=5.6)


def s_swings():
    Y = 206.0
    # 8.04-9.74  rides the swing, rips it off, drags it toward camera
    t0, t1 = 8.04, 9.74
    stage(t0, {})
    sw = ob("SWING0"); p0 = Vector((10.6, Y, 2.55))
    g_stage(t0, {"GR0": (10.6, Y, 0.62, 180)})
    for k, f in enumerate(range(F(t0), F(8.62), 5)):
        a = 18 if k % 2 else -18
        key_obj(sw, f, loc=tuple(p0), rot=(D2R(a), 0, 0))
        gplace("GR0", f, (10.6, Y + 1.98 * math.sin(D2R(a)), 2.55 - 1.95 * math.cos(D2R(a))), 180)
        gpose("GR0", f, armL=(178, 0, -6), armR=(178, 0, 6), legL=10, legR=10, head=(6, 0, 0), lean=-a * 0.3)
    key_obj(sw, F(8.62), loc=tuple(p0), rot=(D2R(-8), 0, 0))
    key_obj(sw, F(8.74), loc=tuple(p0 + Vector((0, -0.2, 0.25))), rot=(D2R(-25), 0, 0))       # yank
    key_obj(sw, F(8.95), loc=(10.6, Y - 1.2, 2.05), rot=(D2R(-60), 0, 0))
    key_obj(sw, F(9.1), loc=(10.6, Y - 1.6, 2.05), rot=(D2R(-62), 0, 0))
    key_obj(sw, F(t1) - 1, loc=(10.9, Y - 3.6, 2.05), rot=(D2R(-62), 0, 0))
    gplace("GR0", F(8.62), (10.6, Y, 0.62), 180)
    gplace("GR0", F(8.8), (10.6, Y - 0.6, 0.4), 180)
    gplace("GR0", F(8.95), (10.6, Y - 1.0, 0.0), 180)
    gpose("GR0", F(8.62), armL=(178, 0, -6), armR=(178, 0, 6), legL=10, legR=10, head=(6, 0, 0))
    gpose("GR0", F(8.8), armL=(150, 0, 20), armR=(150, 0, -20), legL=40, legR=-20, head=(12, 0, 0), ears=20)
    g_walk("GR0", 8.95, t1, (10.6, Y - 1.0, 0.0), (10.9, Y - 3.0, 0.0), armL=(-150, 0, 0), armR=(-150, 0, 0), head=(4, 0, 0))
    key_obj(ob("SWING1"), F(t0), rot=(0, 0, 0))
    for k, f in enumerate(range(F(8.74), F(t1), 7)): key_obj(ob("SWING1"), f, rot=(D2R(16 if k % 2 else -16), 0, 0))
    shot(t0, t1, ((11.5, 202.3, 1.25), (10.75, 205.6, 1.05)), ((11.7, 201.2, 1.05), (11.0, 203.6, 0.55)), lens=(40, 42), fstop=4.0)
    # 9.74-10.98 the principal shrugs "Wind."
    t0, t1 = 9.74, 10.98
    tp, np_, bp = (12.9, 203.2), (10.9, 202.6), (11.9, 202.2)
    stage(t0, {"Teacher": (*tp, 0.0, cheat(tp, np_, 0, 0.55)), "Narrator": (*np_, 0.0, cheat(np_, tp, 0, 0.5)), "Brother": (*bp, 0.0, 190)})
    T, N, B = rig("Teacher"), rig("Narrator"), rig("Brother")
    set_face(T, F(t0), "Skeptic"); set_face(T, F(10.6), "Mildly Irritated Face")
    hold(T, F(t0), F(10.55), CROSS2, amp=0.4); pose(T, F(10.62), SHRUG); hold(T, F(10.65), F(t1), SHRUG, amp=0.5)
    set_face(N, F(t0), "Aghast"); set_face(B, F(t0), "Nervous")
    hold(N, F(t0), F(t1), mix(POINT_F, {"Upperarm.R": (30, 0, 0)}), amp=0.4)
    hold(B, F(t0), F(t1), BEG, amp=0.5)
    g_stage(t0, {"GR0": (12.0, Y - 0.15, 2.69, 180)})
    g_idle("GR0", F(t0), F(t1), legL=80, legR=80, armL=(160, 0, 20), armR=(20, 0, -30), head=(-6, 0, 0))
    shot2(t0, t1, ["Teacher", "Narrator", "Brother"], az=0, el=6, lens=30, fill=0.6, push=0.88, report=REPORT)


WT_PIV0 = (48.0, -63.0, 0.0)


def s_tower():
    # 10.98-11.38 a grinning donkey-kick into the tower leg
    t0, t1 = 10.98, 11.38
    stage(t0, {})
    gpos = (50.75, -56.42, 0.0)
    g_stage(t0, {"GR0": (*gpos, 8)})
    gpose("GR0", F(t0), armL=(10, 0, 40), armR=(10, 0, -40), head=(8, 0, 0))
    gpose("GR0", F(11.12), armL=(40, 0, 50), armR=(40, 0, -50), legR=30, head=(4, 0, 0), lean=-10)
    gpose("GR0", F(11.22), armL=(-20, 0, 50), armR=(-20, 0, -50), legR=-85, head=(12, 0, 0), lean=14, ears=22)
    gpose("GR0", F(t1) - 1, armL=(0, 0, 50), armR=(0, 0, -50), legR=-60, head=(16, 0, 0), lean=10, ears=14)
    w = ob("WT2_PIV")
    for tt, a in ((10.98, 0), (11.22, 0), (11.26, 1.0), (11.3, -0.6), (11.45, 6), (11.7, 24), (11.95, 58), (12.1, 84), (12.18, 80), (12.27, 82)):
        key_obj(w, F(tt), loc=WT_PIV0, rot=(D2R(a), 0, 0))
    shot(t0, t1, ((50.55, -54.55, 0.42), (50.85, -56.9, 0.62)), ((50.55, -54.75, 0.42), (50.85, -56.9, 0.62)), lens=(24, 25), fstop=4.0)
    shake(11.22, 11.38, amp=0.03, rot=0.6)
    # 11.38-12.28 wide: it topples, away from town
    t0, t1 = 11.38, 12.28
    g_stage(t0, {"GR0": (*gpos, 160)})
    g_idle("GR0", F(t0), F(t1), armL=(150, 0, 30), armR=(150, 0, -30), head=(20, 0, 0))
    key_vis(ob("WT2_Bottom"), F(12.1), False); key_vis(ob("WT2_Band"), F(12.1), False)
    shot(t0, t1, ((72.0, -50.0, 3.0), (48.0, -70.0, 9.0)), ((71.0, -50.6, 3.0), (48.0, -70.5, 8.0)), lens=(18, 18), fstop=11)
    shake(12.08, 12.28, amp=0.08, rot=0.8)
    # 12.28-13.42 look into the open end: hollow plywood shell
    t0, t1 = 12.28, 13.42
    # analytic: pivot rotated +82 deg about X; tank axis = pivot-local Z, open bottom at local z 14, legs below it
    Mp = Matrix.Translation(Vector(WT_PIV0)) @ Matrix.Rotation(D2R(82), 4, 'X')
    axis = (Mp.to_3x3() @ Vector((0, 0, 1))).normalized()
    mid = Mp @ Vector((0, 3.0, 17.5))
    a0 = Mp @ Vector((0.4, 3.5, 10.4)); a1 = Mp @ Vector((0.2, 3.2, 12.6))
    print("TANKCAM", tuple(round(v, 2) for v in a0), tuple(round(v, 2) for v in mid))
    shot(t0, t1, (tuple(a0), tuple(Mp @ Vector((0.0, 3.0, 20.5)))), (tuple(a1), tuple(Mp @ Vector((0.0, 2.9, 20.5)))), lens=(18, 19), fstop=8.0)
    L = ob("FX_TankLight") if bpy.data.objects.get("FX_TankLight") else None
    if not L:
        L = bpy.data.objects.new("FX_TankLight", bpy.data.lights.new("FX_TankLight", 'POINT')); bpy.context.scene.collection.objects.link(L)
    L.location = tuple(mid - axis * 2.0); L.data.color = (1.0, 0.85, 0.6); L.data.shadow_soft_size = 1.0
    L.data.energy = 0.0; L.data.keyframe_insert("energy", frame=1)
    L.data.energy = 2500.0; L.data.keyframe_insert("energy", frame=F(t0))
    L.data.energy = 0.0; L.data.keyframe_insert("energy", frame=F(t1))
    g_stage(t0, {})
    # 13.42-13.98 "Nobody saw." firefighters stroll past the fallen tower
    t0, t1 = 13.42, 13.98
    stage(t0, {"Fire1": (40.6, -80.0, 0.0, 0), "Fire2": (41.7, -80.6, 0.0, 0)})
    walk(rig("Fire1"), F(t0), F(t1), (40.6, -80.0, 0.0), (40.6, -78.6, 0.0))
    walk(rig("Fire2"), F(t0), F(t1), (41.7, -80.6, 0.0), (41.7, -79.2, 0.0))
    set_face(rig("Fire1"), F(t0), "Cheerful Grin"); set_face(rig("Fire2"), F(t0), "Default Roblox Face")
    shot(t0, t1, ((39.0, -75.0, 1.45), (42.4, -79.6, 1.75)), ((39.1, -75.3, 1.45), (42.4, -79.6, 1.8)), lens=(24, 25), fstop=5.6)


def s_believe():
    # 13.98-14.78 "Nobody believed us."
    t0, t1 = 13.98, 14.78
    dp, tp, np_, bp = (-2.4, -19.6), (-3.3, -20.0), (-1.5, -21.0), (-0.7, -20.8)
    stage(t0, {"Dad": (*dp, 0.295, cheat(dp, np_, 0, 0.5)), "Teacher": (*tp, ZL, cheat(tp, np_, 0, 0.5)),
               "Narrator": (*np_, 0.295, cheat(np_, dp, 0, 0.45)), "Brother": (*bp, ZL, cheat(bp, dp, 0, 0.45))})
    g_stage(t0, {})
    D, T, N, B = rig("Dad"), rig("Teacher"), rig("Narrator"), rig("Brother")
    set_face(D, F(t0), "Skeptic"); set_face(T, F(t0), "Disbelief"); set_face(N, F(t0), "Concerned"); set_face(B, F(t0), "Crying")
    hold(D, F(t0), F(t1), CROSS2, amp=0.4); hold(T, F(t0), F(t1), CROSS2, amp=0.4)
    gest(N, F(t0), F(t1), [BEG, mix(BEG, {"Upperarm.R": (20, 0, 0)})], every=5); hold(B, F(t0), F(t1), BEG, amp=0.8)
    shot2(t0, t1, ["Dad", "Teacher", "Narrator", "Brother"], az=0, el=5, lens=30, fill=0.86, push=0.9, report=REPORT)


def s_clipboard():
    # 14.78-15.70 walks down the middle of the road toward camera, long lens
    t0, t1 = 14.78, 15.70
    stage(t0, {})
    g_stage(t0, {})
    g_walk("GR0", t0, t1, (-6.5, -32.3, ZR), (-3.0, -32.3, ZR), head=(4, 0, 0))
    shot(t0, t1, ((0.6, -32.3, 0.42), (-5.0, -32.3, 0.38)), ((0.3, -32.3, 0.42), (-3.2, -32.3, 0.36)), lens=(120, 125), fstop=2.8)
    # 15.70-16.48 "Street by street," high wide: folded sign, gremlin on the road
    t0, t1 = 15.70, 16.48
    g_walk("GR0", t0, t1, (-3.0, -32.3, ZR), (-1.6, -32.3, ZR), head=(4, 0, 0))
    shot(t0, t1, ((2.0, -47.0, 9.5), (-4.5, -29.0, 0.0)), ((1.6, -46.0, 9.2), (-4.3, -29.0, 0.0)), lens=(26, 27), fstop=11)
    # 16.48-17.18 "it ticked things off" MCU with the clipboard
    t0, t1 = 16.48, 17.18
    g_stage(t0, {"GR0": (-1.6, -32.3, ZR, 180)})
    vis_tree(ob("GR0_CLIP"), F(t0), True); vis_tree(ob("GR0_PENCIL"), F(t0), True)
    for k, f in enumerate(range(F(t0), F(t1), 3)):
        gpose("GR0", f, armL=(42, 0, -28), armR=((48 if k % 2 else 40), 0, (14 if k % 2 else 22)), head=(-9, 0, 0), ears=(6 if k % 2 else 0))
    shot(t0, t1, ((-1.48, -33.45, 0.66), (-1.6, -32.3, 0.48)), ((-1.5, -33.3, 0.64), (-1.6, -32.3, 0.48)), lens=(36, 38), fstop=2.2)
    vis_tree(ob("GR0_CLIP"), F(t1), False); vis_tree(ob("GR0_PENCIL"), F(t1), False)
    # 17.18-17.74 insert: top of the list, ticks the water tower
    t0, t1 = 17.18, 17.74
    stage(t0, {}); g_stage(t0, {})
    ins_hand(t0, t1, line=2, tick_t=17.42)
    shot(t0, t1, ((599.985, -1.02, 1.0), (599.985, 0.0, 1.0)), ((599.985, -0.95, 1.01), (599.985, 0.0, 1.01)), lens=(40, 41), fstop=5.6)


def tick_pos(i):
    ypx = 150 + i * 86 + 31
    return Vector((600.0 + (59 / 600 - 0.5) * 0.6, 0.0, 1.0 + (0.5 - ypx / 820) * 0.82))


def ins_hand(t0, t1, line, tick_t=None):
    """hand + pencil over the paper: hovers, then a quick tick stroke on `line` at tick_t."""
    h = ob("INS_Hand"); p = tick_pos(line)
    pc = ob("INS_Pencil"); pc.scale = (0.75, 0.75, 0.75)
    bpy.context.view_layer.update()
    tp = ob("INS_Pencil_Tip").matrix_world @ Vector((0, 0, -0.011 * 3))
    tip_off = h.matrix_world.to_translation() - tp      # hand origin relative to pencil tip
    key_obj(h, F(t0), loc=tuple(p + tip_off + Vector((0.05, -0.02, 0.06))))
    if tick_t:
        key_obj(h, F(tick_t) - 3, loc=tuple(p + tip_off + Vector((-0.01, 0.0, 0.01))))
        key_obj(h, F(tick_t), loc=tuple(p + tip_off + Vector((0.0, 0.0, -0.015))))
        key_obj(h, F(tick_t) + 3, loc=tuple(p + tip_off + Vector((0.03, -0.01, 0.03))))
        key_vis(ob(f"TK{line}"), F(tick_t), True)
    key_obj(h, F(t1) - 1, loc=tuple(p + tip_off + Vector((0.05, -0.03, 0.05))))


def s_dad():
    dp = (-2.0, -18.0)
    # 17.74-18.94 Dad at the front walk, kids heading out
    t0, t1 = 17.74, 18.94
    stage(t0, {"Dad": (*dp, 0.295, 182), "Narrator": (-2.5, -19.6, 0.295, 186), "Brother": (-1.4, -19.9, 0.295, 176)})
    g_stage(t0, {})
    D, N, B = rig("Dad"), rig("Narrator"), rig("Brother")
    set_face(D, F(t0), "Friendly Grin"); set_face(N, F(t0), "Skeptic"); set_face(B, F(t0), "Nervous")
    gest(D, F(t0), F(t1), [WAVE_A, WAVE_B], every=6)
    walk(N, F(t0), F(t1), (-2.5, -19.6, 0.295), (-2.5, -22.2, 0.295)); walk(B, F(t0), F(t1), (-1.4, -19.9, 0.295), (-1.4, -22.5, 0.295))
    shot(t0, t1, ((-1.9, -24.9, 1.2), (-2.0, -19.6, 1.05)), ((-1.9, -24.5, 1.18), (-2.0, -19.6, 1.05)), lens=(28, 29), fstop=5.6)
    # 18.94-19.90 "Big day, kids."  and 19.90-20.50 "Same wave." (identical take)
    for (t0, t1) in ((18.94, 19.90), (19.90, 20.50)):
        stage(t0, {"Dad": (*dp, 0.295, 182)})
        f0 = F(t0)
        gest(D, f0, F(t1), [WAVE_A, WAVE_B], every=6)
        set_face(D, f0, "Friendly Grin")
        if t0 < 19.5:
            for k, f in enumerate(range(F(18.94), F(19.55), 3)): set_face(D, f, "Joyous Surprise" if k % 2 == 0 else "Friendly Grin")
            set_face(D, F(19.55), "Friendly Grin")
        shot(t0, t1, ((-1.85, -21.1, 1.62), (-2.0, -18.0, 1.38)), ((-1.85, -20.95, 1.62), (-2.0, -18.0, 1.38)), lens=(36, 37), fstop=2.8)
    # 20.50-21.20 "Same smile." frozen grin push-in
    t0, t1 = 20.50, 21.20
    stage(t0, {"Dad": (*dp, 0.295, 182)}); pose(D, F(t0), REST); pose(D, F(t1), REST)
    set_face(D, F(t0), "Friendly Grin")
    hp = bone_world("Dad", "Head", F(t0))
    shot(t0, t1, ((hp.x + 0.05, hp.y - 1.35, hp.z + 0.22), (hp.x, hp.y, hp.z + 0.2)), ((hp.x + 0.05, hp.y - 1.0, hp.z + 0.22), (hp.x, hp.y, hp.z + 0.2)), lens=(50, 54), fstop=2.0)


def s_pigeons():
    # 21.20-22.40 three pigeons that never move
    t0, t1 = 21.20, 22.40
    stage(t0, {}); g_stage(t0, {})
    shot(t0, t1, ((-5.2, -31.2, 7.2), (-5.4, -25.9, 8.25)), ((-5.25, -30.4, 7.3), (-5.4, -25.9, 8.25)), lens=(42, 46), fstop=4.0)
    # 22.40-23.42 kids look up at them
    t0, t1 = 22.40, 23.42
    np_, bp = (-5.9, -25.1), (-4.8, -24.9)
    stage(t0, {"Narrator": (*np_, ZL, 176), "Brother": (*bp, ZL, 184)})
    N, B = rig("Narrator"), rig("Brother")
    set_face(N, F(t0), "Skeptic"); set_face(B, F(t0), "Nervous")
    hold(N, F(t0), F(t1), mix(LOOK_UP, CROSS2), amp=0.3); hold(B, F(t0), F(t1), mix(LOOK_UP, HIDE_HANDS), amp=0.3)
    shot(t0, t1, ((-5.3, -29.6, 0.7), (-5.4, -25.4, 3.3)), ((-5.3, -29.2, 0.7), (-5.4, -25.4, 3.4)), lens=(22, 23), fstop=8.0)


def crowd_stage(t, yaws=None, face="Cheerful Grin"):
    pl = {}
    for i, n in enumerate(CROWD):
        dx, dy = CROWD_AT[n]
        yaw = yaws[n] if yaws else ((90 if i % 2 else -90) + (i * 17) % 40 - 20)
        pl[n] = (X0 + dx, dy, ZP, yaw)
    return pl


def kids_yaw(n): return yaw_face(CROWD_AT[n], (0.0, -3.1))


def s_square():
    pre = crowd_stage(0)
    # 23.42-24.98 Friday: Main Street wide; gremlin strolls in from the road toward camera
    t0, t1 = 23.42, 24.98
    stage(t0, dict(pre, **{"Narrator": (X0 - 0.6, -3.0, ZP, 0), "Brother": (X0 + 0.6, -3.2, ZP, 0)}))
    for i, n in enumerate(CROWD):
        set_face(rig(n), F(t0), ["Cheerful Grin", "Default Roblox Face", "Friendly Grin"][i % 3]); idle(rig(n), F(t0), F(t1), REST, amp=0.6, seed=i)
    for n in ("Narrator", "Brother"): set_face(rig(n), F(t0), "Concerned"); idle(rig(n), F(t0), F(t1), HIDE_HANDS, amp=0.5)
    g_stage(t0, {})
    g_walk("GR0", t0, t1, (X0 + 2.0, -22.0, ZP), (X0 + 0.6, -15.8, ZP), head=(6, 0, 0))
    shot(t0, t1, ((X0 - 5.5, 7.5, 6.5), (X0 + 1.0, -14.0, 1.0)), ((X0 - 5.0, 6.5, 6.2), (X0 + 1.0, -14.0, 1.0)), lens=(22, 23), fstop=11)
    # 24.98-26.40 "So we stood in the square, pointed," (gremlin is behind camera at the tower step)
    t0, t1 = 24.98, 26.40
    stage(t0, dict(pre, **{"Narrator": (X0 - 0.6, -3.0, ZP, 2), "Brother": (X0 + 0.6, -3.2, ZP, -4)}))
    N, B = rig("Narrator"), rig("Brother")
    set_face(N, F(t0), "Concerned"); set_face(B, F(t0), "Nervous"); set_face(N, F(25.9), "Absolutely Shocked"); set_face(B, F(25.9), "Aghast")
    hold(N, F(t0), F(25.86), HIDE_HANDS, amp=0.4); pose(N, F(25.92), POINT_F); hold(N, F(25.95), F(t1), POINT_F, amp=0.3)
    hold(B, F(t0), F(25.9), HIDE_HANDS, amp=0.4); pose(B, F(25.98), POINT_F); hold(B, F(26.0), F(t1), POINT_F, amp=0.3)
    for i, n in enumerate(CROWD): idle(rig(n), F(t0), F(t1), REST, amp=0.6, seed=i + 20)
    g_stage(t0, {"GR0": (X0 + 0.4, 7.0, ZP, 180)})
    g_idle("GR0", F(t0), F(t1), armL=(10, 0, 30), armR=(10, 0, -30))
    shot2(t0, t1, ["Narrator", "Brother"], az=180, el=4, lens=30, fill=0.6, push=0.86, report=REPORT)
    # 26.40-27.44 "and yelled, Look!"
    t0, t1 = 26.40, 27.44
    stage(t0, dict(pre, **{"Narrator": (X0 - 0.6, -3.0, ZP, 6), "Brother": (X0 + 0.6, -3.2, ZP, -6)}))
    set_face(N, F(t0), "Absolutely Shocked"); set_face(B, F(t0), "Aghast")
    hold(N, F(t0), F(26.9), POINT_F, amp=0.3); pose(N, F(26.98), YELL2); hold(N, F(27.0), F(t1), YELL2, amp=0.5)
    hold(B, F(t0), F(t1), POINT_F, amp=0.4)
    for i, n in enumerate(CROWD): idle(rig(n), F(t0), F(t1), REST, amp=0.6, seed=i + 40)
    shot2(t0, t1, ["Narrator", "Brother"], az=172, el=2, lens=40, fill=0.78, push=0.9, snap=(26.96, "Narrator", 0.62), report=REPORT)
    # 27.44-28.34 "Every head turned." — the crowd snaps round to face the kids (= the camera)
    t0, t1 = 27.44, 28.34
    turned = {n: kids_yaw(n) for n in CROWD}
    stage(t0, dict(pre, **{"Narrator": (X0 - 0.6, -3.0, ZP, 6), "Brother": (X0 + 0.6, -3.2, ZP, -6)}))
    for i, n in enumerate(CROWD):
        a = rig(n); fturn = F(27.62) + (i % 4)
        key_obj(a, fturn - 1, rot=(0, 0, D2R(pre[n][3])))
        key_obj(a, fturn + 2, rot=(0, 0, D2R(turned[n])))
        pose(a, F(t0), REST); pose(a, fturn, mix(REST, {"Head": (0, 0, 25)})); pose(a, fturn + 3, REST); pose(a, F(t1), REST)
        set_face(a, F(t0), "Default Roblox Face"); set_face(a, fturn + 2, "Friendly Grin")
    shot(t0, t1, ((X0 + 0.0, -3.9, 1.3), (X0 + 0.6, -12.5, 1.2)), ((X0 + 0.0, -4.4, 1.28), (X0 + 0.6, -12.5, 1.2)), lens=(40, 42), fstop=8.0)
    # 28.34-29.14 "Not to the gremlin." — it owl-turns its head to us; the crowd stares past it
    t0, t1 = 28.34, 29.14
    post = crowd_stage(0, yaws=turned)
    stage(t0, dict(post, **{"Narrator": (X0 - 0.6, -3.0, ZP, 6), "Brother": (X0 + 0.6, -3.2, ZP, -6)}))
    for n in CROWD: pose(rig(n), F(t0), REST); pose(rig(n), F(t1), REST); set_face(rig(n), F(t0), "Friendly Grin")
    set_face(N, F(t0), "Aghast"); set_face(B, F(t0), "Absolutely Shocked")
    hold(N, F(t0), F(t1), SHOCK2, amp=0.4); hold(B, F(t0), F(t1), SHOCK2, amp=0.4)
    g_stage(t0, {"GR0": (X0 + 0.5, 7.0, ZP, 180)})
    gpose("GR0", F(t0), armL=(120, 0, 40), armR=(120, 0, -40), head=(0, 0, 0))
    gpose("GR0", F(28.5), armL=(150, 0, 30), armR=(150, 0, -30), head=(0, 0, 0))
    gpose("GR0", F(28.72), armL=(60, 0, 60), armR=(60, 0, -60), head=(10, 0, 180), ears=16)
    gpose("GR0", F(t1) - 1, armL=(60, 0, 66), armR=(60, 0, -66), head=(12, 8, 176), ears=12)
    shot(t0, t1, ((X0 + 0.6, 8.35, 0.95), (X0 + 0.2, -6.0, 0.75)), ((X0 + 0.6, 8.2, 0.93), (X0 + 0.2, -6.0, 0.75)), lens=(22, 23), fstop=4.0)
    # 29.14-29.48 "To us." push on the kids
    t0, t1 = 29.14, 29.48
    stage(t0, dict(post, **{"Narrator": (X0 - 0.6, -3.0, ZP, 180), "Brother": (X0 + 0.6, -3.2, ZP, 178)}))
    g_stage(t0, {})
    set_face(N, F(t0), "Absolutely Shocked"); set_face(B, F(t0), "Aghast")
    pose(N, F(t0), SHOCK2); pose(B, F(t0), SHOCK2); pose(N, F(t1), SHOCK2); pose(B, F(t1), SHOCK2)
    for n in CROWD: pose(rig(n), F(t0), REST); set_face(rig(n), F(t0), "Friendly Grin")
    shot2(t0, t1, ["Narrator", "Brother"], az=0, el=3, lens=44, fill=0.82, push=0.86, report=REPORT)
    # 29.48-31.24 the whole town, same grin
    t0, t1 = 29.48, 31.24
    stage(t0, dict(post, **{"Narrator": (X0 - 0.6, -3.0, ZP, 180), "Brother": (X0 + 0.6, -3.2, ZP, 178)}))
    for n in CROWD: pose(rig(n), F(t0), REST); pose(rig(n), F(t1), REST); set_face(rig(n), F(t0), "Friendly Grin")
    shot(t0, t1, ((X0 + 0.1, -3.8, 1.35), (X0 + 0.4, -12.0, 1.15)), ((X0 + 0.1, -5.0, 1.32), (X0 + 0.4, -12.0, 1.15)), lens=(38, 42), fstop=8.0)
    # 31.24-32.20 "Big day, kids." — every hand waves at once
    t0, t1 = 31.24, 32.20
    stage(t0, dict(post, **{"Narrator": (X0 - 0.6, -3.0, ZP, 180), "Brother": (X0 + 0.6, -3.2, ZP, 178)}))
    for n in CROWD:
        a = rig(n); gest(a, F(t0), F(t1), [WAVE_A, WAVE_B], every=6)
        for k, f in enumerate(range(F(t0), F(31.95), 3)): set_face(a, f, "Joyous Surprise" if k % 2 == 0 else "Friendly Grin")
        set_face(a, F(31.95), "Friendly Grin")
    shot(t0, t1, ((X0 + 1.0, -5.6, 1.15), (X0 + 2.6, -10.2, 1.4)), ((X0 + 1.1, -6.0, 1.15), (X0 + 2.6, -10.2, 1.4)), lens=(26, 27), fstop=8.0)
    return turned


def peel_fx(t0, t1, hand="GR0_HandR", D=40.0, every=2, w0=None, w1=None):
    """the corner of the sky peels like a sticker: hole (black) + flap (canvas back) in CAMERA space,
    flap tip pinned to the projection of the gremlin's hand. Shape keys sample the motion every `every` frames."""
    sc = bpy.context.scene; f0, f1 = F(t0), F(t1) - 1
    frames = list(range(f0, f1 + 1, every))
    if frames[-1] != f1: frames.append(f1)
    data = []
    for f in frames:
        sc.frame_set(f)
        cm = CAM.matrix_world.copy(); L = CAM.data.lens
        dg = bpy.context.evaluated_depsgraph_get()
        hp = ob(hand).evaluated_get(dg).matrix_world.to_translation()
        cm = CAM.evaluated_get(dg).matrix_world.copy()
        pc = cm.inverted() @ hp
        q = pc * (D / max(0.01, -pc.z))
        hh = D * 18.0 / L * 1.04; hw = hh * 9 / 16 * 1.04
        c = Vector((-hw, hh)); tip = Vector((q.x, q.y))
        if w0 is not None:
            w = min(1.0, max(0.0, (f - F(w0)) / max(1, F(w1) - F(w0)))); w = w * w * (3 - 2 * w)
            tip = c.lerp(tip, w)
        if (tip - c).length < 0.12 * hw: tip = c + Vector((0.12 * hw, -0.12 * hw))
        m = (c + tip) / 2; d = (tip - c); n = Vector((-d.y, d.x))
        # fold line m + s*n ; A on top edge (y = hh), B on left edge (x = -hw)
        A = m + n * ((hh - m.y) / n.y) if abs(n.y) > 1e-6 else Vector((hw, hh))
        B = m + n * ((-hw - m.x) / n.x) if abs(n.x) > 1e-6 else Vector((-hw, -hh))
        data.append([Vector((c.x, c.y, -D)), Vector((A.x, A.y, -D)), Vector((B.x, B.y, -D)),
                     Vector((A.x, A.y, -D + 0.05)), Vector((B.x, B.y, -D + 0.05)), Vector((tip.x, tip.y, -D + 0.05))])
    me = bpy.data.meshes.new("FX_Peel")
    me.from_pydata([tuple(v) for v in data[0]], [], [(0, 1, 2), (3, 4, 5)])
    hole = bpy.data.materials.get("FX_HoleMat") or bpy.data.materials.new("FX_HoleMat")
    hole.use_nodes = True; hb = hole.node_tree.nodes["Principled BSDF"]
    hb.inputs["Base Color"].default_value = (0, 0, 0, 1); hb.inputs["Roughness"].default_value = 1.0; hb.inputs["Specular IOR Level"].default_value = 0.0
    flap = mat("#d9cbaa", 0.9, emit=0.35)
    me.materials.append(hole); me.materials.append(flap)
    me.polygons[0].material_index = 0; me.polygons[1].material_index = 1
    o = bpy.data.objects.new("FX_Peel", me); prop_coll().objects.link(o)
    o.parent = CAM; o.matrix_parent_inverse = Matrix.Identity(4); o.location = (0, 0, 0); o.rotation_euler = (0, 0, 0)
    o.visible_shadow = False
    o.shape_key_add(name="Basis")
    keys = []
    for k, vs in enumerate(data):
        sk = o.shape_key_add(name=f"P{k}")
        for i, v in enumerate(vs): sk.data[i].co = v
        keys.append(sk)
    for k, (f, sk) in enumerate(zip(frames, keys)):
        for g, sk2 in enumerate(keys):
            if abs(g - k) <= 1:
                sk2.value = 1.0 if g == k else 0.0; sk2.keyframe_insert("value", frame=f)
    for fc in fcurves(me.shape_keys):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    key_vis(o, 1, False); key_vis(o, f0, True); key_vis(o, f1 + 1, False)
    return o


def s_sky(turned):
    post = crowd_stage(0, yaws=turned)
    kids = {"Narrator": (X0 - 0.6, -3.0, ZP, 0), "Brother": (X0 + 0.6, -3.2, ZP, 0)}
    N, B = rig("Narrator"), rig("Brother")
    # 32.20-33.54 climbs the clock tower, owl-turns to grin at us
    t0, t1 = 32.20, 33.54
    stage(t0, {})
    g_stage(t0, {})
    f0, f1 = F(t0), F(t1)
    gx, gy = X0 + 2.0, 12.22
    for k, f in enumerate(range(f0, f1 + 1, 4)):
        z = 7.2 + (f - f0) / (f1 - f0) * 5.6
        gplace("GR0", f, (gx, gy, z), 0)
        s = 1 if k % 2 else -1
        gpose("GR0", f, armL=(160 + 14 * s, 0, 6), armR=(160 - 14 * s, 0, -6), legL=40 * s, legR=-40 * s,
              head=(10, 0, -135 if f > f0 + 8 else -40), lean=12, ears=6 * s)
    shot(t0, t1, ((X0 + 3.1, 10.2, 6.6), (X0 + 2.0, 12.2, 7.8)), ((X0 + 3.1, 10.2, 12.0), (X0 + 2.0, 12.2, 13.4)), lens=(32, 33), fstop=5.6)
    # 33.54-35.26 on top: grabs the corner of the sky and pulls it down (camera-space peel)
    t0, t1 = 33.54, 35.26
    gp = (X0 - 2.0, 12.1, 20.72)
    cam_loc = Vector((X0 - 0.55, 10.25, 20.25))
    g_stage(t0, {"GR0": (*gp, yaw_face(gp[:2], cam_loc.xy))})
    gpose("GR0", F(t0), armR=(40, 0, -30), armL=(20, 0, 30), head=(16, 0, 0))
    gpose("GR0", F(33.9), armR=(155, 35, 0), armL=(30, 0, 30), head=(30, 0, -18), lean=6, ears=10)
    gpose("GR0", F(34.25), armR=(160, 38, 0), armL=(150, -30, 0), head=(30, 0, -20), lean=8, ears=14)
    gpose("GR0", F(34.62), armR=(158, 36, 0), armL=(150, -28, 0), head=(26, 0, -18), lean=8)
    gpose("GR0", F(34.95), armR=(70, 30, 0), armL=(70, -30, 0), head=(4, 0, -10), lean=26, ears=24)
    gpose("GR0", F(t1) - 1, armR=(45, 25, 0), armL=(45, -25, 0), head=(0, 0, -10), lean=32, ears=26)
    shot(t0, t1, (tuple(cam_loc), (X0 - 2.2, 12.35, 21.25)), (tuple(cam_loc + Vector((0.05, -0.15, -0.05))), (X0 - 2.2, 12.35, 21.2)), lens=(52, 52), fstop=8.0)
    peel_fx(t0, t1, D=20.0, w0=34.2, w1=35.2)
    # REVEAL: the world goes dark, the studio appears
    fR = F(REVEAL_T)
    lights_key(fR, True); studio_vis(fR, True)
    # 35.26-36.44 "It came down like paper." — the sky sheet falls back
    t0, t1 = 35.26, 36.44
    stage(t0, dict(post, **kids)); g_stage(t0, {"GR0": (X0 - 2.0, 12.1, 20.72, 180)})
    for n in CROWD: pose(rig(n), F(t0), REST); set_face(rig(n), F(t0), "Friendly Grin")
    for n in ("Narrator", "Brother"): set_face(rig(n), F(t0), "Aghast"); hold(rig(n), F(t0), F(t1), mix(LOOK_UP, SHOCK2), amp=0.4)
    g_idle("GR0", F(t0), F(t1), armL=(150, 0, 30), armR=(150, 0, -30), head=(-10, 0, 0))
    sk = ob("SKY_SHEET").data.shape_keys.key_blocks
    for nm, seq in (("K1", ((35.26, 0), (35.62, 1), (35.98, 0))), ("K2", ((35.62, 0), (35.98, 1), (36.36, 0))), ("K3", ((35.98, 0), (36.36, 1)))):
        for tt, v in seq: sk[nm].value = v; sk[nm].keyframe_insert("value", frame=F(tt))
    for fc in fcurves(ob("SKY_SHEET").data.shape_keys):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    shot(t0, t1, ((X0 + 0.5, -17.0, 1.7), (X0 + 0.5, 40.0, 21.0)), ((X0 + 0.5, -18.0, 1.6), (X0 + 0.5, 40.0, 24.0)), lens=(20, 20), fstop=11)
    shake(36.2, 36.44, amp=0.05, rot=0.5)
    # 36.44-38.18 "Behind it, a giant, dark room." high wide from the south
    t0, t1 = 36.44, 38.18
    stage(t0, dict(post, **kids)); g_stage(t0, {})
    for n in CROWD + ["Narrator", "Brother"]: pose(rig(n), F(t0), REST)
    shot(t0, t1, ((X0 + 8, -128.0, 46.0), (X0, 110.0, 52.0)), ((X0 + 6, -118.0, 48.0), (X0, 110.0, 54.0)), lens=(20, 21), fstop=16)
    # 38.18-39.58 "Shelves of tiny towns."
    t0, t1 = 38.18, 39.58
    shot(t0, t1, ((X0 + 95, 118.0, 62.0), (X0 - 20, 200.0, 56.0)), ((X0 + 70, 124.0, 64.0), (X0 - 45, 200.0, 56.0)), lens=(30, 31), fstop=16)
    return post


def s_unreal(turned):
    post = crowd_stage(0, yaws=turned)
    kids = {"Narrator": (X0 - 0.6, -3.0, ZP, 180), "Brother": (X0 + 0.6, -3.2, ZP, 178)}
    N, B = rig("Narrator"), rig("Brother")
    # 39.58-40.76 "Nobody else could see the gremlin," — frozen crowd, same grin, dead still
    t0, t1 = 39.58, 40.76
    crowd_flat(F(t0) - 1, False); crowd_flat(F(t0), True)
    stage(t0, dict(post, **kids)); g_stage(t0, {})
    for n in CROWD:
        a = rig(n); pose(a, F(t0), WAVE_A); pose(a, F(t1), WAVE_A); set_face(a, F(t0), "Friendly Grin")
    set_face(N, F(t0), "Aghast"); set_face(B, F(t0), "Nervous"); hold(N, F(t0), F(t1), HIDE_HANDS, amp=0.4); hold(B, F(t0), F(t1), HIDE_HANDS, amp=0.4)
    shot(t0, t1, ((X0 - 2.5, -5.8, 1.4), (X0 - 1.5, -10.5, 1.25)), ((X0 + 1.6, -6.0, 1.4), (X0 + 1.5, -10.5, 1.25)), lens=(28, 28), fstop=5.6)
    # 40.76-42.28 "because nobody else was real." — orbit Dad: he is a flat cardboard cut-out on a brace
    t0, t1 = 40.76, 42.28
    dx, dy = CROWD_AT["Dad"]; d = Vector((X0 + dx, dy, ZP)); yaw = turned["Dad"]
    stage(t0, dict(post, **kids))
    pose(rig("Dad"), F(t0), WAVE_A); pose(rig("Dad"), F(t1), WAVE_A); set_face(rig("Dad"), F(t0), "Friendly Grin")
    for n in CROWD:
        if n != "Dad": pose(rig(n), F(t0), WAVE_A)
    fw = Vector((-math.sin(D2R(yaw)), math.cos(D2R(yaw)), 0)); rt = Vector((fw.y, -fw.x, 0))
    br = bpy.data.objects.get("FX_DadBrace")
    if not br:
        C = prop_coll()
        br = bpy.data.objects.new("FX_DadBrace", None); C.objects.link(br)
        ply = mat("#b08a5a", 0.85)
        b1 = box(C, "FX_DadBrace1", (0.06, 0.9, 1.3), (0, -0.42, 0.62), ply, 0.01); b1.rotation_euler = (D2R(-28), 0, 0); b1.parent = br
        b2 = box(C, "FX_DadBrace2", (0.5, 0.06, 0.06), (0, -0.78, 0.04), ply, 0.01); b2.parent = br
        b3 = box(C, "FX_DadStand", (0.7, 0.3, 0.04), (0, 0.0, 0.02), ply, 0.01); b3.parent = br
    br.location = tuple(d); br.rotation_euler = (0, 0, D2R(yaw))
    vis_tree(br, 1, False); vis_tree(br, F(39.58), True)
    c0 = d + fw * 2.6 + rt * 1.0 + Vector((0, 0, 1.35)); c1 = d + rt * 2.7 - fw * 0.25 + Vector((0, 0, 1.25))
    mid = d + fw * 1.4 + rt * 2.6 + Vector((0, 0, 1.32))
    f0, f1 = F(t0), F(t1) - 1; CUTS.append(f0)
    tg = d + Vector((0, 0, 1.0))
    cam_key(f0, tuple(c0), tuple(tg), 32, 0, 4.0); cam_key((f0 + f1) // 2, tuple(mid), tuple(tg), 32); cam_key(f1, tuple(c1), tuple(tg), 32)
    # 42.28-43.28 "The town was a set." high top-down: a platform on a studio floor
    t0, t1 = 42.28, 43.28
    stage(t0, dict(post, **kids))
    shot(t0, t1, ((X0 + 60, -150.0, 135.0), (X0, -12.0, 0.0)), ((X0 + 56, -142.0, 128.0), (X0, -12.0, 0.0)), lens=(28, 29), fstop=16)
    # 43.28-44.38 "The gremlin was the crew." crew gremlins carry a bench off; GR0 ticks the list
    t0, t1 = 43.28, 44.38
    stage(t0, dict(post, **kids))
    bench = ob("SQ_Bench2"); b0 = Vector(bench.location)
    key_obj(bench, 1, loc=tuple(b0), rot=(0, 0, D2R(90)))
    key_obj(bench, F(t0), loc=tuple(b0 + Vector((0, 0, 0.42))), rot=(0, 0, D2R(90)))
    key_obj(bench, F(t1), loc=tuple(b0 + Vector((0, -2.2, 0.42))), rot=(0, 0, D2R(90)))
    g_stage(t0, {"GR0": (X0 - 11.7, -17.2, ZP, 200)})
    g_walk("GR1", t0, t1, (X0 - 13.0, -15.85, ZP), (X0 - 13.0, -18.05, ZP), armL=(178, 0, 0), armR=(178, 0, 0), head=(0, 0, 0))
    g_walk("GR2", t0, t1, (X0 - 13.0, -14.15, ZP), (X0 - 13.0, -16.35, ZP), armL=(178, 0, 0), armR=(178, 0, 0), head=(0, 0, 0))
    vis_tree(ob("GR0_CLIP"), F(t0), True); vis_tree(ob("GR0_PENCIL"), F(t0), True)
    for k, f in enumerate(range(F(t0), F(t1), 4)):
        gpose("GR0", f, armL=(42, 0, -28), armR=((48 if k % 2 else 40), 0, (14 if k % 2 else 22)), head=(-8, 0, 30 if k > 3 else 0), ears=(6 if k % 2 else 0))
    shot(t0, t1, ((X0 - 11.9, -21.3, 0.36), (X0 - 12.4, -16.6, 0.5)), ((X0 - 11.9, -21.5, 0.35), (X0 - 12.4, -16.9, 0.5)), lens=(44, 45), fstop=5.6)
    # 44.38-44.94 the show is over: the spots go out one by one (wide from the studio)
    t0, t1 = 44.38, 44.94
    stage(t0, dict(post, **{"Narrator": (X0 - 0.6, -3.0, ZP, 180), "Brother": (X0 + 0.6, -3.2, ZP, 178)}))
    g_stage(t0, {})
    for i, tt in enumerate((44.46, 44.56, 44.66, 44.76, 44.84, 44.90)): spot_off(i, F(tt))
    for i in range(3):
        L = ob(f"STU_Wash{i}").data; L.energy = 0.0; L.keyframe_insert("energy", frame=F(44.9))
    work_key(F(44.9), True)
    shot(t0, t1, ((X0 + 36.0, -110.0, 36.0), (X0 - 4.0, -8.0, 30.0)), ((X0 + 34.0, -106.0, 36.0), (X0 - 4.0, -8.0, 30.0)), lens=(22, 22), fstop=16)
    # 44.94-45.50 the kids alone under the work lamp, looking up
    t0, t1 = 44.94, 45.50
    stage(t0, {"Narrator": (X0 - 0.6, -3.0, ZP, 186), "Brother": (X0 + 0.6, -3.2, ZP, 172)})
    set_face(N, F(t0), "Nervous"); set_face(B, F(t0), "Crying")
    hold(N, F(t0), F(t1), mix(LOOK_UP, HIDE_HANDS), amp=0.4); hold(B, F(t0), F(t1), mix(LOOK_UP, SHOCK2), amp=0.4)
    shot2(t0, t1, ["Narrator", "Brother"], az=0, el=-8, lens=28, fill=0.6, push=0.9, report=REPORT)


def s_end():
    kids = {"Narrator": (X0 - 0.6, -3.0, ZP, 160), "Brother": (X0 + 0.6, -3.2, ZP, 150)}
    N, B = rig("Narrator"), rig("Brother")
    gp = (X0 + 1.7, -1.2, ZP)
    # 45.50-46.34 "It checked its clipboard."
    t0, t1 = 45.50, 46.34
    stage(t0, kids)
    for n in ("Narrator", "Brother"): set_face(rig(n), F(t0), "Nervous"); hold(rig(n), F(t0), F(t1), HIDE_HANDS, amp=0.3)
    g_stage(t0, {"GR0": (*gp, 186)})
    for k, f in enumerate(range(F(t0), F(t1), 4)):
        gpose("GR0", f, armL=(42, 0, -28), armR=((46 if k % 2 else 40), 0, 18), head=(-9, 0, 0), ears=(5 if k % 2 else 0))
    shot(t0, t1, ((gp[0] + 0.12, gp[1] - 1.15, 0.66), (gp[0], gp[1], 0.48)), ((gp[0] + 0.12, gp[1] - 1.0, 0.64), (gp[0], gp[1], 0.48)), lens=(36, 38), fstop=2.2)
    # 46.34-47.30 "One line left." insert: everything ticked but the last line
    t0, t1 = 46.34, 47.30
    for i in (3, 4, 5): key_vis(ob(f"TK{i}"), F(t0), True)
    ins_hand(t0, t1, line=6)
    shot(t0, t1, ((599.985, -0.98, 0.96), (599.985, 0.0, 0.96)), ((599.97, -0.72, 0.8), (599.97, 0.0, 0.8)), lens=(40, 42), fstop=5.6)
    # 47.30-48.14 "Main characters." it looks over at the kids
    t0, t1 = 47.30, 48.14
    stage(t0, {"Narrator": (X0 - 0.6, -3.0, ZP, cheat((-0.6, -3.0), (1.7, -1.2), 0, 0.35)), "Brother": (X0 + 0.6, -3.2, ZP, cheat((0.6, -3.2), (1.7, -1.2), 0, 0.35))})
    set_face(N, F(t0), "Aghast"); set_face(B, F(t0), "Absolutely Shocked")
    hold(N, F(t0), F(t1), SHOCK2, amp=0.4); hold(B, F(t0), F(t1), SHOCK2, amp=0.4)
    yk = yaw_face(gp[:2], (X0 + 0.0, -3.1))
    g_stage(t0, {"GR0": (*gp, 186)})
    gpose("GR0", F(t0), armL=(42, 0, -28), armR=(20, 0, -20), head=(-9, 0, 0))
    gpose("GR0", F(47.6), armL=(60, 0, -18), armR=(20, 0, -20), head=(4, 0, yk - 186), ears=14)
    gpose("GR0", F(t1) - 1, armL=(60, 0, -18), armR=(20, 0, -20), head=(6, 6, yk - 186), ears=10)
    shot(t0, t1, ((X0 + 2.9, -4.9, 0.75), (X0 + 0.7, -2.2, 0.75)), ((X0 + 2.8, -4.7, 0.75), (X0 + 0.7, -2.2, 0.75)), lens=(28, 29), fstop=4.0)
    # 48.14-END "Next town." it turns to us and grins; the work lamp clicks off, only its eyes remain
    t0, t1 = 48.14, END_T
    stage(t0, kids)
    g_stage(t0, {"GR0": (*gp, 186)})
    gpose("GR0", F(t0), armL=(60, 0, -18), armR=(20, 0, -20), head=(6, 0, -40), ears=6)
    gpose("GR0", F(48.4), armL=(60, 0, -18), armR=(20, 0, -20), head=(8, 0, 0), ears=18)
    gpose("GR0", F(t1), armL=(60, 0, -18), armR=(20, 0, -20), head=(10, -6, 4), ears=20)
    work_key(F(48.98), False)
    shot(t0, t1, ((gp[0] + 0.1, gp[1] - 1.1, 0.72), (gp[0], gp[1], 0.68)), ((gp[0] + 0.08, gp[1] - 0.82, 0.71), (gp[0], gp[1], 0.68)), lens=(40, 44), fstop=2.0)


# ====================================================================== build
def gremlin_init():
    f = 1
    for n in GR: gplace(n, f, (0, 900, -50), 0); gpose(n, f)
    vis_tree(ob("GR0_CLIP"), f, False); vis_tree(ob("GR0_PENCIL"), f, False)
    key_obj(ob("SS_HINGE"), f, rot=(0, 0, 0))
    key_obj(ob("WT2_PIV"), f, loc=WT_PIV0, rot=(0, 0, 0)); key_vis(ob("WT2_Bottom"), f, True); key_vis(ob("WT2_Band"), f, True)
    key_obj(ob("SWING0"), f, loc=(10.6, 206.0, 2.55), rot=(0, 0, 0)); key_obj(ob("SWING1"), f, rot=(0, 0, 0))
    sk = ob("SKY_SHEET").data.shape_keys.key_blocks
    for nm in ("K1", "K2", "K3"): sk[nm].value = 0.0; sk[nm].keyframe_insert("value", frame=f)
    studio_vis(f, False); lights_key(f, False); work_key(f, False)
    for i in range(6):
        m = bpy.data.materials[f"STU_LensMat{i}"].node_tree.nodes["Principled BSDF"]
        m.inputs["Emission Strength"].default_value = 6.0; m.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    for i in range(7): key_vis(ob(f"TK{i}"), f, i < 2)
    crowd_flat(f, False)
    key_obj(ob("INS_Hand"), f, loc=(600.3, -0.1, 0.8))


def build_gremlin():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for o in list(bpy.data.objects):
        if o.name.startswith(("GR0", "GR1", "GR2", "SS_", "WT2_", "SWING", "INS_", "TK", "SQ_Bench", "STU_", "SKY_")) and o.animation_data:
            o.animation_data_clear()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); gremlin_init()
    s_open(); s_monday(); s_stop(); s_swings(); s_tower(); s_believe(); s_clipboard(); s_dad(); s_pigeons()
    turned = s_square()
    s_sky(turned); s_unreal(turned); s_end()
    finalize_cuts(); const_all()
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
