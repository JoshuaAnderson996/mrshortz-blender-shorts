"""
scenes_whistle.py: "In this town, it's ILLEGAL to whistle" — every shot, timed to 10_whistle/audio/narration_words.json.
exec after: my_chars, world_my, world_whistle, anim_core, autocam2, scenes (helpers), scenes2 (helpers + poses).
build_whistle() -> REPORT
"""
import bpy, math, random
from mathutils import Vector, Matrix

END_T = 48.10
REPORT = []
ZL, ZW = 0.29, 0.14                      # home lawn top, sidewalk top
HILL0 = (-4.0, 84.0, -14.0)              # hill head sunk (reads as a hill)

KNEEL = {"Upperleg.R": (-10, 0, 0), "Lowerleg.R": (-95, 0, 0), "Upperleg.L": (-10, 0, 0), "Lowerleg.L": (-95, 0, 0)}
KNEEL_H = -0.515                          # hip so the knees rest on the ground (my rig: thigh 1, shin 1, knee block 0.5)
TOUCH = {**KNEEL, "Lowertorso": (22, 0, 0), "Uppertorso": (22, 0, 0), "Upperarm.R": (-10, 0, 6), "Lowerarm.R": (0, 0, 0), "Upperarm.L": (30, 0, 10), "Lowerarm.L": (40, 0, 0), "Head": (-20, 0, 0)}
RING_A = {"Upperarm.R": (100, 0, -25), "Lowerarm.R": (20, 0, 0), "Upperarm.L": (5, 0, 8)}
RING_B = {"Upperarm.R": (125, 0, -10), "Lowerarm.R": (35, 0, 0), "Upperarm.L": (5, 0, 8)}
MUG = {"Upperarm.R": (22, 0, 4), "Lowerarm.R": (72, 0, 0)}
SNIFF = {"Head": (-16, 0, 0), "Uppertorso": (-6, 0, 0), "Upperarm.R": (30, 0, 10), "Lowerarm.R": (95, 0, 0)}
WOBBLE_A = {**SHOCK2, "Uppertorso": (-6, 6, 0)}
WOBBLE_B = {**SHOCK2, "Uppertorso": (-6, -6, 0), "Head": (-4, 0, 8)}


def ob(n): return bpy.data.objects[n]


def bone_world(n, bone, f):
    bpy.context.scene.frame_set(f)
    a = rig(n); pb = a.pose.bones[bone]
    return a.matrix_world @ pb.head, (a.matrix_world @ pb.matrix).to_3x3()


def shake(t0, t1, amp=0.05, rot=0.6):
    """noise on the camera location/rotation between t0..t1 (restricted F-modifiers)."""
    f0, f1 = F(t0), F(t1) - 1
    for fc in fcurves(CAM):
        if fc.data_path not in ("location", "rotation_euler"): continue
        m = fc.modifiers.new('NOISE'); m.scale = 1.6; m.phase = random.random() * 50
        m.strength = amp * 2 if fc.data_path == "location" else math.radians(rot) * 2
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 1; m.blend_out = 1


# ---------------------------------------------------------------- hill / tail / tower / pups helpers
HP = {}


def hill_key(f, loc=None, rx=None, ears=None):
    r = ob("HILL_ROOT")
    if loc is not None: r.location = loc; r.keyframe_insert("location", frame=f)
    if rx is not None: r.rotation_euler = (math.radians(rx), 0, 0); r.keyframe_insert("rotation_euler", frame=f)
    if ears is not None:
        for side, sx in (("L", -1), ("R", 1)):
            e = ob(f"HILL_EarPiv{side}"); e.rotation_euler = (0, math.radians(sx * ears), 0); e.keyframe_insert("rotation_euler", frame=f)


def hill_features(f, on):
    for n in ("HILL_Nose", "HILL_Mouth", "HILL_LidL", "HILL_LidR", "HILL_BrowL", "HILL_BrowR"): key_vis(ob(n), f, on)


def pup_key(i, f, loc=None, yaw=None, sit=None, head=None, tail=None, step=None):
    p = f"PUP_{i}"
    if loc is not None or yaw is not None:
        r = ob(p)
        if loc is not None: r.location = loc; r.keyframe_insert("location", frame=f)
        if yaw is not None: r.rotation_euler = (0, 0, math.radians(yaw)); r.keyframe_insert("rotation_euler", frame=f)
    if sit is not None:
        key_obj(ob(p + "_HIP"), f, rot=(math.radians(34 * sit), 0, 0))
        for s in ("L", "R"):
            key_obj(ob(f"{p}_FLeg{s}"), f, rot=(math.radians(-34 * sit), 0, 0), scale=(1, 1, 1 + 0.75 * sit))
            key_obj(ob(f"{p}_BLeg{s}"), f, rot=(math.radians(70 * sit), 0, 0))
    if step is not None:
        for s, k in (("L", 1), ("R", -1)):
            key_obj(ob(f"{p}_FLeg{s}"), f, rot=(math.radians(28 * step * k), 0, 0), scale=(1, 1, 1))
            key_obj(ob(f"{p}_BLeg{s}"), f, rot=(math.radians(-28 * step * k), 0, 0))
    if head is not None: key_obj(ob(p + "_HEAD"), f, rot=(math.radians(head[0]), 0, math.radians(head[1])))
    if tail is not None: key_obj(ob(p + "_TAIL"), f, rot=(math.radians(tail), 0, 0))


def pups_stage(t, places, s=1.3):
    f = F(t)
    for i in range(5):
        r = ob(f"PUP_{i}")
        if i in places:
            x, y, z, yaw = places[i]
            key_obj(r, f, loc=(x, y, z), rot=(0, 0, math.radians(yaw)), scale=(s, s, s))
        else:
            key_obj(r, f, loc=(0, 900, -50), rot=(0, 0, 0))
        pup_key(i, f, sit=0, head=(0, 0), tail=-35)


def pup_trot(i, t0, t1, p0, p1, yaw):
    f0, f1 = F(t0), F(t1)
    pup_key(i, f0, loc=p0, yaw=yaw); pup_key(i, f1, loc=p1, yaw=yaw)
    f = f0; k = 1
    while f < f1:
        pup_key(i, f, step=k, tail=-35 + 25 * k); f += 3; k = -k
    pup_key(i, f1, step=0, tail=-35)


def pup_wag(i, t0, t1, every=3):
    f = F(t0); k = 1
    while f < F(t1):
        key_obj(ob(f"PUP_{i}_TAIL"), f, rot=(math.radians(-30), math.radians(28 * k), 0)); f += every; k = -k


def note_fx(name, t0, t1, n, rise=0.9):
    """a white musical note pops out of character n's mouth and floats up."""
    f0, f1 = F(t0), F(t1)
    hp, hm = bone_world(n, "Head", f0)
    fwd = -(hm @ Vector((0, 1, 0))).normalized(); fwd.z = 0; fwd.normalize()
    s = CAST[n]["scale"] * RIG_SCALE
    p0 = hp + fwd * (0.75 * s * 1.0) + Vector((0, 0, 0.55 * s * 1.0))
    o = show_prop("PR_Note", t0, t1, world=(tuple(p0), (0, 0, math.degrees(math.atan2(-fwd.x, fwd.y)))), copy_name=name)
    key_obj(o, f0, loc=tuple(p0), scale=(0.3, 0.3, 0.3))
    key_obj(o, f0 + 5, loc=tuple(p0 + Vector((0.08, 0, 0.25))), scale=(1.1, 1.1, 1.1))
    key_obj(o, f1, loc=tuple(p0 + Vector((0.25, 0, rise))), scale=(1.0, 1.0, 1.0))
    return o


def sign():
    o = bpy.data.objects.get("ST_NoWhistle")
    if o: return o
    C = coll("STREET")
    cyl(C, "ST_SignPost", 0.05, 2.3, (3.6, -27.5, 1.29), mat("#9aa3ad", 0.4, metal=0.6), n=10)
    o = plane(C, "ST_NoWhistle", 0.8, 1.0, (3.6, -27.56, 2.05), imgmat("sign_nowhistle.png"), rot=(90, 0, 0))
    box(C, "ST_SignBack", (0.84, 0.03, 1.04), (3.6, -27.53, 2.05), mat("#9aa3ad", 0.4, metal=0.6), 0.01)
    return o


# ====================================================================== SHOTS
def s_rule():
    sign()
    t0, t1 = 0.0, 1.96
    np_ = (1.9, -26.2)
    stage(t0, {"Narrator": (*np_, ZL, 168)})
    N = rig("Narrator"); set_face(N, F(t0), "Concerned")
    hold(N, F(t0), F(t1), HIDE_HANDS, amp=0.5)
    shot2(t0, t1, ["Narrator", "ST_NoWhistle"], az=-10, el=3, lens=26, fill=0.5, push=0.84, aim_z=0.8, report=REPORT)
    t0, t1 = 1.96, 2.88
    stage(t0, {"Narrator": (*np_, ZL, 175)})
    set_face(N, F(t0), "Skeptic"); hold(N, F(t0), F(t1), SHRUG, amp=0.6)
    shot2(t0, t1, ["Narrator"], az=8, el=2, lens=38, fill=0.74, push=0.88, report=REPORT)
    t0, t1 = 2.88, 3.68
    pl = {"Kid1": (6.9, -21.6, ZL, 182), "Kid2": (8.4, -22.4, ZL, 178), "Kid3": (9.9, -21.7, ZL, 176)}
    stage(t0, pl)
    for n, fc in (("Kid1", "Cheerful Grin"), ("Kid2", "Smiling Girl"), ("Kid3", "Super Happy Joy")):
        set_face(rig(n), F(t0), fc); hold(rig(n), F(t0), F(t1), REST2, amp=0.12)
    pups_stage(t0, {2: (7.6, -20.6, ZL, 180)})
    shot(t0, t1, ((8.4, -27.4, 1.15), (8.4, -21.8, 0.95)), ((8.4, -26.7, 1.12), (8.4, -21.8, 0.95)), lens=(26, 27), fstop=4.0)


def s_kettle():
    t0, t1 = 3.68, 4.80
    dp = (100.55, -1.4)
    stage(t0, {"Dad": (*dp, 0.0, 14)})
    pups_stage(t0, {})
    D = rig("Dad"); set_face(D, F(t0), "Man Face"); hold(D, F(t0), F(t1), SHRUG, amp=0.6)
    shot2(t0, t1, ["Dad", "KE_Body"], az=180, el=8, lens=30, fill=0.62, push=0.88, report=REPORT)
    t0, t1 = 4.80, 5.64
    stage(t0, {})
    gm = bpy.data.materials["KE_GlowMat"]; b = gm.node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Color"].default_value = (1.0, 0.45, 0.1, 1)
    for f, e in ((1, 0.0), (F(4.95), 0.0), (F(5.4), 2.6)):
        b.inputs["Emission Strength"].default_value = e; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    shot(t0, t1, ((99.92, -0.95, 1.32), (99.6, -1.82, 1.06)), ((99.85, -1.12, 1.27), (99.6, -1.82, 1.06)), lens=(38, 42), fstop=2.0)


def s_ref():
    t0, t1 = 5.64, 6.90
    pl = {"Coach": (100.0, 97.3, 0.2, 180), "Kid1": (98.4, 98.6, 0.2, 160), "Kid2": (101.7, 98.8, 0.2, 200)}
    stage(t0, pl)
    C = rig("Coach"); set_face(C, F(t0), "Drill Sergeant")
    gest(C, F(t0), F(t1), [RING_A, RING_B], every=3)
    show_prop("PR_Bell", t0, t1, parent="Coach", bone="Hand.R", offset=(0, 0.95, 0), rot=(90, 0, 0), copy_name="PR_Bell_C")
    set_face(rig("Kid1"), F(t0), "Joyous Surprise"); set_face(rig("Kid2"), F(t0), "Smiling Girl")
    for n in ("Kid1", "Kid2"): hold(rig(n), F(t0), F(t1), HIDE_HANDS, amp=0.5)
    shot2(t0, t1, ["Coach", "Kid1", "Kid2"], az=0, el=5, lens=30, fill=0.62, push=0.88, snap=(6.1, "Coach", 0.8), report=REPORT)


def s_birds():
    t0, t1 = 6.90, 8.12
    stage(t0, {})
    shot(t0, t1, ((-6.6, -22.2, 7.5), (-7.4, -25.9, 8.25)), ((-6.6, -22.9, 7.6), (-7.4, -25.9, 8.25)), lens=(20, 22), fstop=4.0)
    t0, t1 = 8.12, 10.44
    shot(t0, t1, ((-5.0, -34.5, 8.4), (-4.0, 60.0, 17.0)), ((-5.0, -31.0, 8.7), (-4.0, 70.0, 19.0)), lens=(30, 36), fstop=8.0)


def s_warm():
    t0, t1 = 10.44, 11.86
    np_ = (-4.0, -23.4)
    stage(t0, {"Narrator": (*np_, ZL, 200)})
    N = rig("Narrator"); set_face(N, F(t0), "Nervous")
    pose(N, F(t0), TOUCH, hip=(0, 0, KNEEL_H)); pose(N, F(t1) - 1, mix(TOUCH, {"Head": (4, 0, 6)}), hip=(0, 0, KNEEL_H))
    shot2(t0, t1, ["Narrator"], az=40, el=6, lens=30, fill=0.6, push=0.88, report=REPORT)


def s_night():
    set_night(F(11.86), True)
    t0, t1 = 11.86, 13.68
    stage(t0, {})
    hill_key(F(t0), loc=HILL0); hill_key(F(12.4), loc=HILL0); hill_key(F(13.68), loc=(HILL0[0], HILL0[1], HILL0[2] + 3.2))
    shot(t0, t1, ((-2.0, -35.2, 1.6), (-3.0, 40.0, 11.0)), ((-2.0, -33.6, 1.7), (-3.0, 40.0, 12.0)), lens=(22, 24), fstop=11)
    t0, t1 = 13.68, 14.56
    np_ = (-2.4, -24.6)
    stage(t0, {"Narrator": (*np_, ZL, 182)})
    N = rig("Narrator"); set_face(N, F(t0), "Aghast"); hold(N, F(t0), F(t1), SHOCK2, amp=0.6)
    hill_key(F(t0), loc=(HILL0[0], HILL0[1], HILL0[2] + 3.2)); hill_key(F(14.45), loc=HILL0)
    shot2(t0, t1, ["Narrator"], az=0, el=-6, lens=24, fill=0.5, push=0.9, aim_z=0.9, report=REPORT)
    t0, t1 = 14.56, 15.76
    stage(t0, {})
    hill_key(F(t0), loc=HILL0); hill_key(F(14.78), loc=(HILL0[0], HILL0[1], HILL0[2] + 2.6)); hill_key(F(15.45), loc=HILL0)
    shot(t0, t1, ((-21.0, -34.6, 2.4), (-4.0, 60.0, 11.0)), ((-20.0, -33.4, 2.5), (-4.0, 60.0, 11.0)), lens=(24, 25), fstop=11)
    t0, t1 = 15.76, 17.12
    dp, np2 = (-3.0, -17.4), (-1.3, -17.9)
    stage(t0, {"Dad": (*dp, ZL, cheat(dp, np2, 0, 0.6)), "Narrator": (*np2, ZL, cheat(np2, dp, 0, 0.55))})
    D = rig("Dad"); set_face(D, F(t0), "Friendly Grin"); hold(D, F(t0), F(t1), SHRUG, amp=0.8)
    set_face(N, F(t0), "Skeptic"); hold(N, F(t0), F(t1), CROSS2, amp=0.5)
    shot2(t0, t1, ["Dad", "Narrator"], az=4, el=4, lens=30, fill=0.62, push=0.88, report=REPORT)
    t0, t1 = 17.12, 18.54
    stage(t0, {"Dad": (*dp, ZL, cheat(dp, np2, 0, 0.75)), "Narrator": (*np2, ZL, cheat(np2, dp, 0, 0.7))})
    set_face(N, F(t0), "Mildly Irritated Face"); set_face(D, F(t0), "Nervous")
    hold(N, F(t0), F(t1), SNIFF, amp=0.5); hold(D, F(t0), F(t1), mix(SNIFF, {"Upperarm.R": (0, 0, 0), "Lowerarm.R": (0, 0, 0)}), amp=0.6)
    shot2(t0, t1, ["Dad", "Narrator"], az=12, el=3, lens=38, fill=0.74, push=0.9, report=REPORT)
    set_night(F(18.54), False)


def s_brother():
    Y0 = 205.0
    t0, t1 = 18.54, 20.70
    bp = (0.0, Y0)
    stage(t0, {"Brother": (*bp, 0.0, 180)})
    pups_stage(t0, {})
    B = rig("Brother"); set_face(B, F(t0), "Know It All Grin"); set_face(B, F(19.95), "Joyous Surprise")
    hold(B, F(t0), F(19.9), PROUD, amp=0.8); pose(B, F(20.0), HIPS); hold(B, F(20.05), F(t1), HIPS, amp=0.5)
    shot2(t0, t1, ["Brother"], az=0, el=-5, lens=30, fill=0.62, push=0.84, report=REPORT)
    note_fx("FX_Note1", 20.0, 20.69, "Brother", rise=0.7)
    t0, t1 = 20.70, 21.78
    pl = {"Brother": (*bp, 0.0, 186), "Kid1": (-2.2, 203.4, 0.0, 150), "Kid2": (2.2, 206.4, 0.0, 200), "Kid3": (2.6, 203.2, 0.0, 190)}
    stage(t0, pl)
    set_face(B, F(t0), "Laughing Fun Face"); idle(B, F(t0), F(t1), PROUD)
    walk(rig("Kid1"), F(t0), F(t1), (-2.2, 203.4, 0.0), (-1.4, 201.6, 0.0), run=True)
    walk(rig("Kid2"), F(t0), F(t1), (2.2, 206.4, 0.0), (1.4, 204.6, 0.0), run=True)
    for n, fc in (("Kid1", "Laughing Fun Face"), ("Kid2", "Laughing Fun Face"), ("Kid3", "Super Happy Joy")): set_face(rig(n), F(t0), fc)
    gest(rig("Kid3"), F(t0), F(t1), [WAVE_A, WAVE_B], every=6)
    for i in (0, 1):
        sw = ob(f"SWING{i}")
        for k, f in enumerate(range(F(t0), F(t1) + 1, 9)): key_obj(sw, f, rot=(math.radians((14 if k % 2 else -14) * (1 if i else -1)), 0, 0))
    shot(t0, t1, ((0.3, 197.2, 1.3), (0.3, 204.0, 0.85)), ((0.3, 197.8, 1.28), (0.3, 204.0, 0.85)), lens=(28, 29), fstop=5.6)
    t0, t1 = 21.78, 22.86
    stage(t0, {"Brother": (*bp, 0.0, 182)})
    set_face(B, F(t0), "Joyous Surprise"); hold(B, F(t0), F(t1), mix(HIPS, {"Head": (-10, 0, 0)}), amp=0.3)
    note_fx("FX_Note2", 21.86, 22.85, "Brother", rise=1.0)
    shot2(t0, t1, ["Brother"], az=0, el=2, lens=40, fill=0.8, push=0.9, report=REPORT)


def s_dogs():
    t0, t1 = 22.86, 24.24
    stage(t0, {})
    pups_stage(t0, {0: (-4.0, -20.6, ZL, -90), 1: (4.0, -21.2, ZL, 90), 3: (1.4, -19.2, ZL, 140), 4: (-1.0, -23.8, ZL, -60)})
    pup_trot(0, t0, 23.45, (-4.0, -20.6, ZL), (-2.4, -20.6, ZL), -90)
    pup_trot(1, t0, 23.45, (4.0, -21.2, ZL), (2.5, -21.4, ZL), 90)
    pup_trot(3, t0, 23.45, (1.4, -19.2, ZL), (0.5, -20.3, ZL), 140)
    pup_trot(4, t0, 23.45, (-1.0, -23.8, ZL), (0.2, -23.1, ZL), -60)
    for i in (0, 1, 3, 4): pup_key(i, F(23.45) + 1, head=(-10, 0))
    shot2(t0, t1, ["PUP_0_Body", "PUP_1_Body", "PUP_3_Body", "PUP_4_Body"], az=0, el=7, lens=30, fill=0.7, push=0.92, report=REPORT)
    t0, t1 = 24.24, 24.76
    pups_stage(t0, {0: (-4.8, -20.6, ZL, 196)}, s=1.3)
    pup_key(0, F(t0), sit=0); pup_key(0, F(24.42), sit=1, head=(-8, 0))
    shot2(t0, t1, ["PUP_0_Body", "PUP_0_Skull"], az=12, el=2, lens=40, fill=0.48, push=0.92, report=REPORT)
    t0, t1 = 24.76, 26.24
    row = {0: (-3.0, -20.6, ZL, -90), 1: (-1.6, -21.3, ZL, -90), 3: (-0.2, -20.5, ZL, -90), 4: (1.2, -21.2, ZL, -90)}
    pups_stage(t0, row)
    for i in row:
        pup_key(i, F(t0), sit=1, head=(0, 0))
        pup_key(i, F(25.0) + i * 2, head=(0, 0)); pup_key(i, F(25.35) + i * 2, head=(-12, 88))
    shot(t0, t1, ((3.2, -23.5, 0.5), (-0.9, -20.9, 0.55)), ((2.9, -23.3, 0.52), (-0.9, -20.9, 0.62)), lens=(30, 31), fstop=5.6)


def s_principal():
    Y0 = 205.0
    t0, t1 = 26.24, 27.44
    tp = (1.5, 203.4)
    stage(t0, {"Teacher": (*tp, 0.0, 186), "Brother": (-1.4, 206.2, 0.0, 160)})
    pups_stage(t0, {})
    T = rig("Teacher"); set_face(T, F(t0), "Skeptic"); set_face(T, F(26.7), "Absolutely Shocked")
    hold(T, F(t0), F(26.72), MUG, amp=0.4); pose(T, F(26.8), SHOCK2); hold(T, F(26.85), F(t1), SHOCK2, amp=1.0)
    set_face(rig("Brother"), F(t0), "Mischievous"); hold(rig("Brother"), F(t0), F(t1), HIPS, amp=0.4)
    show_prop("PR_Mug", t0, 26.78, parent="Teacher", bone="Hand.R", offset=(0, 0.55, 0.45), copy_name="PR_Mug_T")
    hp, hm = bone_world("Teacher", "Hand.R", F(26.76))
    src = ob("PR_Mug"); s = CAST["Teacher"]["scale"] * RIG_SCALE
    m = show_prop("PR_Mug", 26.78, t1, world=(tuple(hp), (0, 0, 0)), copy_name="PR_Mug_F")
    m.scale = (s, s, s)
    key_obj(m, F(26.78), loc=tuple(hp + Vector((0, 0, 0.08))), rot=(0, 0, 0))
    key_obj(m, F(27.05), loc=(hp.x, hp.y - 0.15, 0.12), rot=(math.radians(-80), 0, math.radians(20)))
    key_obj(m, F(27.4), loc=(hp.x, hp.y - 0.25, 0.1), rot=(math.radians(-90), 0, math.radians(25)))
    shot2(t0, t1, ["Teacher"], az=0, el=4, lens=34, fill=0.66, push=0.88, report=REPORT)


def s_shake():
    t0, t1 = 27.44, 28.60
    pl = {"Teacher": (1.2, 203.6, 0.0, 190), "Brother": (-0.6, 203.0, 0.0, 172), "Kid1": (-2.3, 203.8, 0.0, 162), "Kid2": (2.9, 204.4, 0.0, 196)}
    stage(t0, pl)
    for n, fc in (("Teacher", "Absolutely Shocked"), ("Brother", "Aghast"), ("Kid1", "Aghast"), ("Kid2", "Aghast")):
        set_face(rig(n), F(t0), fc); gest(rig(n), F(t0), F(t1), [WOBBLE_A, WOBBLE_B], every=4)
    shot(t0, t1, ((0.3, 197.6, 1.4), (0.3, 203.6, 1.1)), ((0.3, 198.2, 1.4), (0.3, 203.6, 1.1)), lens=(22, 23), fstop=5.6)
    shake(t0, t1, 0.07, 0.9)
    t0, t1 = 28.60, 30.34
    stage(t0, {"Kid3": (10.9, 203.0, 0.0, 176)})
    set_face(rig("Kid3"), F(t0), "Aghast"); gest(rig("Kid3"), F(t0), F(t1), [WOBBLE_A, WOBBLE_B], every=4)
    for i in (0, 1):
        sw = ob(f"SWING{i}")
        for k, f in enumerate(range(F(t0), F(t1) + 1, 6)):
            a = (52 if k % 2 else -48) * (1 if i else -1) * min(1.0, 0.45 + k * 0.12)
            key_obj(sw, f, rot=(math.radians(a), 0, 0))
    shot(t0, t1, ((12.0, 199.4, 1.25), (12.0, 206.0, 1.45)), ((12.0, 200.0, 1.25), (12.0, 206.0, 1.45)), lens=(22, 23), fstop=5.6)
    shake(t0, t1, 0.06, 0.8)
    t0, t1 = 30.34, 31.42
    stage(t0, {})
    wins = [o for o in bpy.data.objects if o.name.startswith(("SC_WinG", "SC_WinF"))]
    for o in wins:
        base = Vector(o.location); r = random.Random(o.name)
        key_obj(o, F(t0) - 1, loc=tuple(base))
        for f in range(F(t0), F(t1), 2):
            key_obj(o, f, loc=tuple(base + Vector((r.uniform(-0.05, 0.05), r.uniform(-0.03, 0.03), r.uniform(-0.04, 0.04)))))
        key_obj(o, F(t1), loc=tuple(base))
    shot(t0, t1, ((-3.0, 209.0, 3.0), (-7.0, 218.4, 4.6)), ((-3.3, 210.0, 3.1), (-7.0, 218.4, 4.7)), lens=(30, 32), fstop=5.6)
    shake(t0, t1, 0.05, 0.8)


def s_run():
    t0, t1 = 31.42, 32.98
    stage(t0, {"Dad": (-2.0, -13.5, 0.95, 180), "Narrator": (-0.9, -13.9, 0.95, 180), "Brother": (-3.1, -13.9, 0.95, 180)})
    for n, fc in (("Dad", "Absolutely Shocked"), ("Narrator", "Aghast"), ("Brother", "Absolutely Shocked")): set_face(rig(n), F(t0), fc)
    walk(rig("Dad"), F(t0), F(t1), (-2.0, -13.5, 0.95), (-2.0, -22.5, ZL), run=True)
    walk(rig("Narrator"), F(t0), F(t1), (-0.9, -13.9, 0.95), (-0.6, -23.2, ZL), run=True)
    walk(rig("Brother"), F(t0), F(t1), (-3.1, -13.9, 0.95), (-3.4, -23.2, ZL), run=True)
    shot2(t0, t1, ["Dad", "Narrator", "Brother"], az=0, el=5, lens=30, fill=0.62, push=0.95, report=REPORT)
    shake(t0, t1, 0.03, 0.4)
    t0, t1 = 32.98, 33.88
    pl = {"Dad": (-2.0, -27.4, ZW, 180), "Narrator": (-0.8, -27.9, ZW, 186), "Brother": (-3.2, -27.9, ZW, 174)}
    stage(t0, pl)
    for n in pl: hold(rig(n), F(t0), F(t1), SHOCK2, amp=1.0)
    r = random.Random(3)
    for f in range(F(t0), F(t1) + 1, 2):
        hill_key(f, loc=(HILL0[0] + r.uniform(-0.5, 0.5), HILL0[1], HILL0[2] + r.uniform(-0.4, 0.6)))
    shot2(t0, t1, list(pl), az=0, el=-8, lens=22, fill=0.36, push=0.95, aim_z=5.0, report=REPORT)
    shake(t0, t1, 0.05, 0.6)


def s_reveal():
    t0, t1 = 33.88, 34.70
    stage(t0, {})
    hill_features(F(t0), True)
    hill_key(F(t0), loc=HILL0, rx=0); hill_key(F(34.55), loc=(-4.0, 84.0, 3.0), rx=-8)
    shot(t0, t1, ((-4.0, -30.4, 0.9), (-4.0, 60.0, 16.0)), ((-4.0, -31.4, 0.85), (-4.0, 60.0, 21.0)), lens=(20, 20), fstop=11)
    shake(t0, t1, 0.05, 0.5)
    t0, t1 = 34.70, 35.76
    hill_key(F(t0), loc=(-4.0, 84.0, 3.0), rx=-8, ears=100); hill_key(F(35.05), ears=8); hill_key(F(35.2), ears=14)
    shot(t0, t1, ((-4.0, -6.0, 46.0), (-4.0, 70.0, 38.0)), ((-4.0, -3.0, 46.5), (-4.0, 70.0, 39.0)), lens=(20, 20), fstop=11)
    t0, t1 = 35.76, 37.68
    pl = {"Dad": (-2.0, -24.4, ZL, 180), "Narrator": (-0.7, -24.9, ZL, 188), "Brother": (-3.3, -24.9, ZL, 172)}
    stage(t0, pl)
    for n, fc in (("Dad", "Aghast"), ("Narrator", "Absolutely Shocked"), ("Brother", "Aghast")):
        set_face(rig(n), F(t0), fc); hold(rig(n), F(t0), F(t1), SHOCK2, amp=0.8)
    hill_key(F(t0), loc=(-4.0, 84.0, 3.0), rx=-8); hill_key(F(36.9), loc=(-4.0, 66.0, -2.0), rx=6)
    shot(t0, t1, ((-1.6, -33.5, 1.2), (-2.0, 0.0, 7.0)), ((-1.6, -32.0, 1.2), (-2.0, 0.0, 7.6)), lens=(22, 23), fstop=11)


def s_tail():
    t0, t1 = 37.68, 40.76
    stage(t0, {})
    tp = ob("TAIL_PIV"); base = Vector((62.0, -80.0, -6.0))
    def tk(t, yaw, rx, z): key_obj(tp, F(t), loc=(base.x, base.y, z), rot=(math.radians(rx), 0, math.radians(yaw)))
    tk(t0, -90, 0, -6.0); tk(37.95, -80, -8, 0.0)
    for t, yaw in ((38.35, -100), (38.8, -74), (39.4, -108), (39.9, -76), (40.35, -102), (40.76, -84)):
        tk(t, yaw, -12, 2.0)
    wt = ob("WT_PIV")
    key_obj(wt, F(39.38), rot=(0, 0, 0)); key_obj(wt, F(39.6), rot=(math.radians(-14), math.radians(4), 0))
    key_obj(wt, F(40.25), rot=(math.radians(-86), math.radians(8), 0))
    shot(t0, t1, ((4.0, -19.5, 2.2), (14.0, -70.0, 9.0)), ((4.4, -21.0, 2.4), (14.0, -70.0, 10.0)), lens=(22, 22), fstop=11)
    shake(39.4, t1, 0.05, 0.5)


def s_dio():
    root = ob("DIO_ROOT"); body = ob("DIO_BODY"); dt = ob("DIOT_PIV")
    X0 = -800.0
    for k, f in enumerate(range(F(40.76), F(44.94) + 1, 16)):          # slow breathing
        key_obj(body, f, scale=(1, 1, 1.0 + (0.012 if k % 2 else 0)))
    for k, f in enumerate(range(F(40.76), F(44.94) + 1, 7)):           # lazy wag
        key_obj(dt, f, rot=(math.radians(35), 0, math.radians(-90 + (22 if k % 2 else -22))))
    t0, t1 = 40.76, 42.24
    stage(t0, {})
    shot(t0, t1, ((X0 + 140, -150.0, 70.0), (X0 + 20, 0.0, 30.0)), ((X0 + 200, -250.0, 95.0), (X0 + 15, 0.0, 28.0)), lens=(30, 30), fstop=16)
    t0, t1 = 42.24, 43.28
    shot(t0, t1, ((X0 - 20, -330.0, 80.0), (X0 + 10, 0.0, 26.0)), ((X0 - 18, -315.0, 80.0), (X0 + 10, 0.0, 26.0)), lens=(36, 37), fstop=16)
    t0, t1 = 43.28, 44.94
    h = ob("DIOH_ROOT")
    for k, f in enumerate(range(F(t0), F(t1) + 1, 14)):
        key_obj(h, f, loc=(86, 0, 26 + (0.6 if k % 2 else 0)))
    shot(t0, t1, ((X0 + 168, -58.0, 42.0), (X0 + 102, -10.0, 40.0)), ((X0 + 160, -52.0, 42.0), (X0 + 102, -10.0, 40.0)), lens=(34, 36), fstop=16)


def s_end():
    t0, t1 = 44.94, 47.28
    bp, dp, np_ = (-2.0, -22.3), (-3.5, -21.6), (-0.6, -21.7)
    stage(t0, {"Brother": (*bp, ZL, 182), "Dad": (*dp, ZL, cheat(dp, bp, 0, 0.5)), "Narrator": (*np_, ZL, cheat(np_, bp, 0, 0.5))})
    B, D, N = rig("Brother"), rig("Dad"), rig("Narrator")
    set_face(B, F(t0), "Mischievous"); set_face(B, F(46.55), "Joyous Surprise")
    set_face(D, F(t0), "Nervous"); set_face(N, F(t0), "Concerned"); set_face(D, F(46.6), "Absolutely Shocked"); set_face(N, F(46.6), "Aghast")
    hold(B, F(t0), F(t1), HIPS, amp=0.5); hold(D, F(t0), F(46.6), HIDE_HANDS, amp=0.5); hold(N, F(t0), F(46.6), HIDE_HANDS, amp=0.5)
    pose(D, F(46.7), SHOCK2); pose(N, F(46.7), SHOCK2)
    note_fx("FX_Note3", 46.6, 47.27, "Brother", rise=0.8)
    shot2(t0, t1, ["Brother", "Dad", "Narrator"], az=0, el=3, lens=30, fill=0.62, push=0.86, report=REPORT)
    t0, t1 = 47.28, END_T
    stage(t0, {})
    H = {"lidL": ob("HILL_LidL"), "lidR": ob("HILL_LidR"),
         "eyeL": (ob("HILL_EyeWL"), ob("HILL_EyePL"), ob("HILL_EyeSL")), "eyeR": (ob("HILL_EyeWR"), ob("HILL_EyePR"), ob("HILL_EyeSR"))}
    eyes_open(H, F(t0), True); key_vis(ob("HILL_Tongue"), F(t0), True)
    hill_key(F(t0), loc=(-4.0, 66.0, -2.0), rx=6, ears=14); hill_key(F(47.45), loc=(-4.0, 66.0, -0.5), rx=-2, ears=2)
    shot(t0, t1, ((-3.0, -14.0, 27.0), (-4.0, 40.0, 22.0)), ((-3.0, -12.0, 27.0), (-4.0, 40.0, 22.5)), lens=(20, 21), fstop=11)


# ====================================================================== build
def whistle_init():
    """frame-1 state of every non-character thing."""
    f = 1
    set_night(f, False)
    H = {"lidL": ob("HILL_LidL"), "lidR": ob("HILL_LidR"),
         "eyeL": (ob("HILL_EyeWL"), ob("HILL_EyePL"), ob("HILL_EyeSL")), "eyeR": (ob("HILL_EyeWR"), ob("HILL_EyePR"), ob("HILL_EyeSR"))}
    eyes_open(H, f, False); hill_features(f, False)
    for n in ("HILL_Tongue", "HILL_EyeWL", "HILL_EyePL", "HILL_EyeSL", "HILL_EyeWR", "HILL_EyePR", "HILL_EyeSR"): key_vis(ob(n), f, False)
    hill_key(f, loc=HILL0, rx=0, ears=100)
    D = {"lidL": ob("DIOH_LidL"), "lidR": ob("DIOH_LidR"),
         "eyeL": (ob("DIOH_EyeWL"), ob("DIOH_EyePL"), ob("DIOH_EyeSL")), "eyeR": (ob("DIOH_EyeWR"), ob("DIOH_EyePR"), ob("DIOH_EyeSR"))}
    eyes_open(D, f, False); key_vis(ob("DIOH_Tongue"), f, False)
    key_obj(ob("TAIL_PIV"), f, loc=(62.0, -80.0, -6.0), rot=(0, 0, math.radians(-90)))
    key_obj(ob("WT_PIV"), f, rot=(0, 0, 0))
    for i in (0, 1): key_obj(ob(f"SWING{i}"), f, rot=(0, 0, 0))
    for i in range(5): key_obj(ob(f"PUP_{i}"), f, loc=(0, 900, -50))
    gm = bpy.data.materials["KE_GlowMat"].node_tree.nodes["Principled BSDF"]
    gm.inputs["Emission Strength"].default_value = 0.0


def build_whistle():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T) + 1
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); whistle_init()
    for fn in (s_rule, s_kettle, s_ref, s_birds, s_warm, s_night, s_brother, s_dogs, s_principal, s_shake, s_run, s_reveal, s_tail, s_dio, s_end):
        fn()
    finalize_cuts()
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
