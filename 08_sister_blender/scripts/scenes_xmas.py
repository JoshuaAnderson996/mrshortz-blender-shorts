"""
scenes_xmas.py: "In this town, everyone FORGETS Christmas every night... except me", timed to 15_xmas/audio/narration_words.json.
exec after: my_chars, world_* (my, whistle, gremlin, court, paw, snow, xmas), anim_core, autocam2, scenes, scenes2.
build_xmas() -> REPORT
Cast: Narrator = Max, Dad, Teacher = Mom, Grandma, Coach = Santa, Kid1-3 = town kids.
Twist: Max is the present. Santa boxes him every midnight; every morning Mom unwraps "a boy".
"""
import bpy, math, random
from mathutils import Vector, Euler

END_T = 42.70
REPORT = []
D2R = math.radians
ZL, ZW = 0.29, 0.14
ZS = 0.33
PARK = (0, 5000, -5000)
SOFA_X = 287.65
TX, TY = TREE_AT
BX, BY = BB_AT
FPY = -9.55                       # Santa standing on the hearth

ANTLERS = {"Upperarm.R": (150, 0, -38), "Lowerarm.R": (75, 0, 0), "Upperarm.L": (150, 0, 38), "Lowerarm.L": (75, 0, 0), "Head": (-6, 0, 0)}
WHISPER = {"Upperarm.R": (95, 0, 35), "Lowerarm.R": (115, 0, 0), "Uppertorso": (14, 0, 0), "Head": (8, 0, -12)}
OPEN_BOX = {"Upperarm.R": (60, 0, 12), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (60, 0, -12), "Lowerarm.L": (40, 0, 0), "Head": (12, 0, 0)}
KN_UP = {"Upperarm.R": (80, 0, 12), "Lowerarm.R": (45, 0, 0), "Upperarm.L": (50, 0, -15), "Lowerarm.L": (45, 0, 0), "Uppertorso": (10, 0, 0), "Head": (4, 0, 0)}
KN_DN = mix(KN_UP, {"Upperarm.R": (-22, 0, 0)})
THROW = {"Upperarm.R": (160, 0, -25), "Lowerarm.R": (35, 0, 0), "Upperarm.L": (70, 0, 35), "Uppertorso": (-10, 0, -15),
         "Upperleg.L": (35, 0, 0), "Lowerleg.L": (-15, 0, 0), "Upperleg.R": (-15, 0, 0)}
RUNF = {"Upperleg.R": (55, 0, 0), "Lowerleg.R": (-70, 0, 0), "Upperleg.L": (-30, 0, 0), "Lowerleg.L": (-20, 0, 0),
        "Upperarm.R": (-45, 0, 0), "Upperarm.L": (65, 0, 0), "Lowerarm.L": (40, 0, 0), "Uppertorso": (8, 0, 0)}
CATCH = {"Upperarm.R": (60, 0, -35), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (60, 0, 35), "Lowerarm.L": (30, 0, 0), "Head": (-28, 0, 0)}
HOLD_LID = {"Upperarm.R": (125, 0, -8), "Lowerarm.R": (25, 0, 0), "Upperarm.L": (125, 0, 8), "Lowerarm.L": (25, 0, 0), "Uppertorso": (14, 0, 0), "Head": (14, 0, 0)}
DUCK = {"Uppertorso": (38, 0, 0), "Head": (30, 0, 0), "Upperarm.R": (60, 0, -10), "Lowerarm.R": (80, 0, 0), "Upperarm.L": (60, 0, 10), "Lowerarm.L": (80, 0, 0)}
PEEK = {"Uppertorso": (0, 0, 0), "Lowertorso": (0, -14, 0), "Head": (0, -10, 0), "Upperarm.R": (70, 0, -20), "Lowerarm.R": (70, 0, 0)}
TADA = {"Upperarm.R": (150, 0, -35), "Lowerarm.R": (20, 0, 0), "Upperarm.L": (150, 0, 35), "Lowerarm.L": (20, 0, 0)}


def ob(n): return bpy.data.objects[n]


_walk_core = walk


def walk(arm, f0, f1, p0, p1, **kw):
    return _walk_core(arm, f0, f1 - 1, p0, p1, **kw)


def sc_of(n): return 0.27 * CAST[n]["scale"]


def face_cheat(src, dst, cam, k=0.45):
    return ang_lerp(yaw_to2(src, dst), yaw_to2(src, cam), k)


def look(src, cam):
    return yaw_to2(src, cam)


def shake(t0, t1, amp=0.05, rot=0.6, scale=1.6):
    f0, f1 = F(t0), F(t1) - 1
    for fc in fcurves(CAM):
        if fc.data_path not in ("location", "rotation_euler"): continue
        m = fc.modifiers.new('NOISE'); m.scale = scale; m.phase = random.random() * 50
        m.strength = amp * 2 if fc.data_path == "location" else math.radians(rot) * 2
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 1; m.blend_out = 1


def linear(o, f0, f1):
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if f0 <= k.co.x <= f1: k.interpolation = 'LINEAR'


def meshes(o, skip=()):
    return [c for c in [o] + list(o.children_recursive) if c.type == 'MESH' and not c.name.startswith(skip)]


def show(o, t0, t1=None):
    for m in meshes(o):
        key_vis(m, F(t0), True)
        if t1 is not None: key_vis(m, F(t1), False)


def hide(o, t0, t1=None):
    for m in meshes(o):
        key_vis(m, F(t0), False)
        if t1 is not None: key_vis(m, F(t1), True)


def coll_meshes(name):
    c = bpy.data.collections.get(name)
    return [o for o in c.all_objects if o.type == 'MESH'] if c else []


def park(o, f=1):
    key_obj(o, f, loc=PARK)


def seat(n, x, y, yaw=0, top=1.3):
    return (x, y, seat_z(n, x, y, top), yaw)


def sofa(n, y, cam):
    return (SOFA_X, y, seat_z(n, SOFA_X, y), face_cheat((SOFA_X, y), (SOFA_X + 3, y), cam, 0.55))


def head_world(n, t):
    sc = bpy.context.scene; sc.frame_set(F(t)); bpy.context.view_layer.update()
    a = rig(n); pb = a.pose.bones["Head.001"]
    M = a.matrix_world @ pb.matrix
    c = a.matrix_world @ pb.head
    fw = -(M.to_3x3() @ Vector((0, 1, 0))).normalized()
    return c, fw


def body_meshes(a):
    """the rig's own meshes (not props attached to it under an empty)"""
    out = []
    for c in a.children_recursive:
        if c.type != 'MESH': continue
        p, ok = c.parent, True
        while p and p is not a:
            if p.type == 'EMPTY': ok = False; break
            p = p.parent
        if ok: out.append(c)
    return out


def bow_parts():
    return [o for o in bpy.data.objects if o.name.startswith("BOW_")]


def place(o, t, loc, rot=(0, 0, 0)):
    key_obj(o, F(t), loc=loc, rot=tuple(D2R(a) for a in rot))


def flakes(t, loc=None):
    key_obj(ob("FLAKES"), F(t), loc=loc or PARK, rot=(0, 0, 0))


def still(t, loc=None):
    key_obj(ob("FLAKES_STILL"), F(t), loc=loc or PARK, rot=(0, 0, 0))


def key_energy(n, f, e):
    L = ob(n).data; L.energy = e; L.keyframe_insert("energy", frame=f)


def win_glow(f, s):
    b = bpy.data.materials["XM_LivWin"].node_tree.nodes["Principled BSDF"]
    b.inputs["Emission Strength"].default_value = s; b.inputs["Emission Strength"].keyframe_insert("default_value", frame=f)
    b.inputs["Base Color"].default_value = (0.05, 0.08, 0.2, 1) if s < 0.5 else (0.62, 0.83, 0.96, 1)
    b.inputs["Base Color"].keyframe_insert("default_value", frame=f)


def mood(t, night):
    """sky + interior lights: night = dim room lit by the tree, fire out; morning = bright, fire on"""
    f = F(t)
    set_night(f, night)
    for n, d, nn in (("LT_LivA", 110, 8), ("LT_LivB", 45, 4), ("LT_KitA", 30, 4), ("LT_KitB", 18, 2), ("LT_BedA", None, None), ("LT_BedB", None, None)):
        o = bpy.data.objects.get(n)
        if not o: continue
        if d is None:
            if "e0" not in o: o["e0"] = o.data.energy
            d = o["e0"]; nn = d * 0.3
        key_energy(n, f, nn if night else d)
    key_energy("XT_Glow", f, 80 if night else 40)
    key_energy("FIRE_L", f, 0 if night else 120)
    for m in meshes(ob("FIRE")): key_vis(m, f, not night)
    win_glow(f, 0.15 if night else 0.8)


def const_lights():
    ids = [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT'] + [bpy.data.materials["XM_LivWin"].node_tree]
    for idb in ids:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def lie(n, t, x, y, yaw=0.0, roll=0.0):
    """on her back on the floor: feet at (x, y), head toward local -Y"""
    a = rig(n); z = 0.5 * sc_of(n) + 0.01
    key_obj(a, F(t), loc=(x, y, z), rot=(D2R(90), D2R(roll), D2R(yaw)))


# ====================================================================== SHOTS
def s_open():
    N = rig("Narrator")
    # 0.00-0.98 "In this town," snowy Christmas morning, high over the street
    t0, t1 = 0.0, 0.98
    mood(t0, False); stage(t0, {})
    flakes(t0, (-4, -30, 0))
    shot(t0, t1, ((-15, -52, 14), (-2, -18, 2.0)), ((-14, -49, 13), (-2, -18, 2.0)), lens=(24, 25), fstop=8.0)
    # 0.98-1.96 "everyone forgets Christmas every night." the same street at night, every house lit
    t0, t1 = 0.98, 1.96
    mood(t0, True); stage(t0, {})
    flakes(t0, (2, -30, 0))
    shot(t0, t1, ((9.0, -40.5, 3.2), (-5.0, -12.0, 3.2)), ((8.4, -39.2, 3.25), (-5.0, -12.0, 3.2)), lens=(20, 21), fstop=5.6)
    # 1.96-2.86 "Except me." Max sitting up in bed, wide awake
    t0, t1 = 1.96, 2.86
    flakes(t0)
    bp = (298.2, 99.6); bcam = (300.3, 98.45)
    stage(t0, {"Narrator": (*bp, 0.0, look(bp, bcam))})
    pose(N, F(t0), CROSS); hold(N, F(t0) + 1, F(t1), mix(CROSS, {"Head": (-4, 0, 0)}), amp=0.3)
    set_face(N, F(t0), "Skeptic"); set_face(N, F(2.34), "Concerned")
    shot(t0, t1, ((bcam[0], bcam[1], 1.2), (298.2, 99.6, 1.0)), ((bcam[0] - 0.2, bcam[1] + 0.1, 1.18), (298.2, 99.6, 1.0)), lens=(24, 26), fstop=2.8)


def s_morning():
    D, T, Gm, N = rig("Dad"), rig("Teacher"), rig("Grandma"), rig("Narrator")
    cam = (291.2, -4.5)
    # 2.86-4.80 "Every morning, Dad opens the same present." on the sofa, tree behind
    t0, t1 = 2.86, 4.80
    mood(t0, False)
    stage(t0, {"Dad": sofa("Dad", -6.4, cam)})
    pose(D, F(t0), mix(SIT, OPEN_BOX)); hold(D, F(t0) + 1, F(t1), mix(SIT, OPEN_BOX), amp=0.4)
    set_face(D, F(t0), "Friendly Grin")
    shot(t0, t1, ((cam[0], cam[1], 1.35), (288.2, -7.0, 0.85)), ((cam[0] - 0.3, cam[1] - 0.15, 1.3), (288.2, -7.0, 0.85)), lens=(22, 24), fstop=4.0)
    # 4.80-6.10 "Socks! Just what I wanted!" socks overhead
    t0, t1 = 4.80, 6.10
    stage(t0, {"Dad": sofa("Dad", -6.4, (289.6, -5.6))})
    SOX = mix(SIT, HOLD_UP, {"Head": (-8, 0, 0)})
    pose(D, F(t0), mix(SIT, OPEN_BOX)); pose(D, F(4.92), SOX); hold(D, F(4.96), F(t1), SOX, amp=0.6)
    set_face(D, F(t0), "Joyous Surprise")
    hc = Vector((SOFA_X + 0.05, -6.4, 1.05))
    shot(t0, t1, ((289.65, -5.55, 1.2), tuple(hc)), ((289.45, -5.65, 1.22), tuple(hc)), lens=(26, 28), snap=(4.88, 32), fstop=2.8)
    # 6.10-7.45 "Mom burns the same turkey." smoking black turkey in her hands
    t0, t1 = 6.10, 7.45
    mp = (100.45, -0.85)
    stage(t0, {"Teacher": (*mp, 0.0, face_cheat(mp, (100.45, 2.0), (101.0, 1.9), 0.3))})
    HT = mix(HOLD, {"Head": (10, 0, 0)})
    pose(T, F(t0), HT); hold(T, F(t0) + 1, F(t1), HT, amp=0.4)
    set_face(T, F(t0), "Aghast")
    place(ob("TURKEY_B"), t0, (100.45, -0.42, 0.86)); park(ob("TURKEY_B"), F(t1))
    sk = ob("TURKEY_B_SMOKE"); key_obj(sk, F(t0), loc=(0.32, 0.05, 0.12), scale=(0.55, 0.55, 0.5)); key_obj(sk, F(t1) - 1, loc=(0.5, 0.05, 0.3), scale=(0.8, 0.8, 0.75))
    shot(t0, t1, ((100.95, 1.85, 1.45), (100.45, -0.6, 1.05)), ((100.9, 1.6, 1.42), (100.45, -0.6, 1.05)), lens=(24, 26), fstop=2.8)
    # 7.45-9.00 "Grandma tells the same reindeer joke." antler hands
    t0, t1 = 7.45, 9.00
    cam = (290.9, -5.0)
    stage(t0, {"Grandma": sofa("Grandma", -6.0, cam)})
    gest(Gm, F(t0), F(t1), [mix(SIT, ANTLERS), mix(SIT, ANTLERS, {"Head": (0, 0, 14), "Uppertorso": (0, 0, 6)})], every=8)
    set_face(Gm, F(t0), "Laughing Fun Face")
    shot(t0, t1, ((cam[0], cam[1], 1.2), (SOFA_X + 0.2, -6.0, 1.0)), ((cam[0] - 0.3, cam[1] - 0.1, 1.18), (SOFA_X + 0.2, -6.0, 1.0)), lens=(26, 28), fstop=2.8)
    # 9.00-10.45 "I've heard it four hundred times." Max beside the sofa, dead-eyed; Grandma still laughing
    t0, t1 = 9.00, 10.45
    cam = (291.3, -3.9)
    mp = (289.6, -5.9)
    stage(t0, {"Grandma": sofa("Grandma", -6.0, cam), "Narrator": (*mp, 0.0, look(mp, cam))})
    gest(Gm, F(t0), F(t1), [mix(SIT, LAUGH), mix(SIT, LAUGH, {"Uppertorso": (10, 0, 0)})], every=5)
    set_face(Gm, F(t0), "Laughing Fun Face")
    pose(N, F(t0), CROSS); hold(N, F(t0) + 1, F(t1), CROSS, amp=0.3)
    set_face(N, F(t0), "Mildly Irritated Face")
    shot(t0, t1, ((cam[0], cam[1], 1.3), (288.8, -5.8, 0.95)), ((cam[0] - 0.25, cam[1] - 0.2, 1.28), (288.8, -5.8, 0.95)), lens=(22, 24), fstop=4.0)
    # 10.45-11.25 "Still not funny." close
    t0, t1 = 10.45, 11.25
    gest(Gm, F(t0), F(t1), [mix(SIT, LAUGH), mix(SIT, LAUGH, {"Uppertorso": (10, 0, 0)})], every=5)
    pose(N, F(t0), CROSS); hold(N, F(t0) + 1, F(t1), CROSS, amp=0.2)
    set_face(N, F(t0), "Skeptic")
    hc = Vector((mp[0], mp[1], 1.12)); fw = (Vector(cam + (0,)) - Vector(mp + (0,))).normalized()
    c0 = hc + fw * 1.25 + Vector((0, 0, 0.05))
    shot(t0, t1, (tuple(c0), tuple(hc)), (tuple(hc + fw * 1.1 + Vector((0, 0, 0.05))), tuple(hc)), lens=(32, 34), fstop=2.0)


def s_tests():
    D, T, Gm, N = rig("Dad"), rig("Teacher"), rig("Grandma"), rig("Narrator")
    # 11.25-12.42 "So I tested it." Max at his tally board
    t0, t1 = 11.25, 12.42
    mp = (303.4, 98.25); cam = (300.2, 98.3)
    stage(t0, {"Narrator": (*mp, 0.0, face_cheat(mp, (304, 99.6), cam, 0.6))})
    pose(N, F(t0), mix(POINT, {"Upperarm.R": (30, 0, 0)})); hold(N, F(t0) + 1, F(t1), mix(POINT, {"Upperarm.R": (30, 0, 0)}), amp=0.3)
    set_face(N, F(t0), "Daring")
    shot(t0, t1, ((cam[0], cam[1], 1.55), (303.5, 99.1, 1.35)), ((cam[0] + 0.25, cam[1] + 0.05, 1.52), (303.5, 99.1, 1.35)), lens=(20, 21), fstop=4.0)
    # 12.42-13.85 "Day ninety, I hid the turkey." tiptoeing out of the kitchen with it
    t0, t1 = 12.42, 13.85
    mood(t0, False)
    cam = (99.4, 3.6)
    p0, p1 = (100.6, 0.2), (98.6, 0.9)
    stage(t0, {"Narrator": (*p0, 0.0, face_cheat(p0, p1, cam, 0.55))})
    key_obj(N, F(t1) - 1, loc=(*p1, 0.0), rot=(0, 0, D2R(face_cheat(p1, (97.6, 1.2), cam, 0.55))))
    TIP_A = mix(HOLD, {"Upperleg.R": (30, 0, 0), "Lowerleg.R": (-40, 0, 0), "Uppertorso": (10, 0, 0)})
    TIP_B = mix(HOLD, {"Upperleg.L": (30, 0, 0), "Lowerleg.L": (-40, 0, 0), "Uppertorso": (10, 0, 0)})
    gest(N, F(t0), F(t1), [TIP_A, TIP_B], every=6)
    set_face(N, F(t0), "Mischievous")
    tk = ob("TURKEY")
    for tt, pp in ((t0, p0), (t1 - 1 / FPS, p1)):
        d = (Vector(cam) - Vector(pp)).normalized() * 0.32
        key_obj(tk, F(tt), loc=(pp[0] + d.x, pp[1] + d.y, 0.62))
    linear(tk, F(t0), F(t1))
    shot(t0, t1, ((cam[0], cam[1], 1.35), (99.8, 0.5, 0.85)), ((cam[0] - 0.4, cam[1], 1.33), (99.2, 0.7, 0.85)), lens=(24, 25), fstop=2.8)
    # 13.85-14.62 "Nobody noticed." at the table, smiling, a pillow on the platter
    t0, t1 = 13.85, 14.62
    cam = (102.95, 5.0)
    stage(t0, {"Teacher": seat("Teacher", 103.35, 1.5, face_cheat((103.35, 1.5), (103.0, 2.5), cam, 0.6), top=1.0),
               "Grandma": (101.75, 2.45, 0.0, face_cheat((101.75, 2.45), (103.0, 2.5), cam, 0.55))})
    pose(T, F(t0), mix(SIT, {"Upperarm.R": (40, 0, 0), "Upperarm.L": (40, 0, 0)})); hold(T, F(t0) + 1, F(t1), mix(SIT, {"Upperarm.R": (40, 0, 0), "Upperarm.L": (40, 0, 0)}), amp=0.3)
    pose(Gm, F(t0), HOLD); hold(Gm, F(t0) + 1, F(t1), HOLD, amp=0.3)
    set_face(T, F(t0), "Cheerful Grin"); set_face(Gm, F(t0), "Optimist")
    place(ob("PILLOW_T"), t0, (102.85, 2.55, 0.76))
    shot(t0, t1, ((cam[0], cam[1], 1.5), (102.6, 2.2, 0.95)), ((cam[0], cam[1] - 0.25, 1.48), (102.6, 2.2, 0.95)), lens=(22, 23), fstop=4.0)
    # 14.62-15.65 "Dad carved a pillow." feathers everywhere
    t0, t1 = 14.62, 15.65
    cam = (102.7, 4.25)
    stage(t0, {"Dad": seat("Dad", 102.65, 1.5, 0, top=1.0), "Teacher": seat("Teacher", 103.35, 1.5, 0, top=1.0)})
    gest(D, F(t0), F(t1), [mix(SIT, KN_UP), mix(SIT, KN_DN)], every=4)
    pose(T, F(t0), mix(SIT, {"Upperarm.R": (40, 0, 0), "Upperarm.L": (40, 0, 0)}))
    set_face(D, F(t0), "Super Happy Joy"); set_face(T, F(t0), "Cheerful Grin")
    fe = ob("FEATHERS"); key_obj(fe, F(t0), loc=(102.85, 2.55, 0.8), scale=(0.3, 0.3, 0.2)); key_obj(fe, F(t1) - 1, loc=(102.85, 2.55, 0.85), scale=(1.2, 1.2, 1.1))
    park(fe, F(t1))
    shot(t0, t1, ((cam[0], cam[1], 1.35), (102.8, 2.1, 1.0)), ((cam[0] + 0.05, cam[1] - 0.25, 1.33), (102.8, 2.1, 1.0)), lens=(26, 28), fstop=2.8)
    park(ob("PILLOW_T"), F(t1))
    # 15.65-17.40 "Day two hundred, I told Dad it was socks." whisper on the sofa
    t0, t1 = 15.65, 17.40
    cam = (291.1, -5.0)
    mp = (288.5, -6.95)
    stage(t0, {"Dad": sofa("Dad", -6.4, cam), "Narrator": (*mp, 0.0, face_cheat(mp, (SOFA_X, -6.4), cam, 0.45))})
    pose(D, F(t0), mix(SIT, OPEN_BOX)); hold(D, F(t0) + 1, F(t1), mix(SIT, OPEN_BOX), amp=0.4)
    set_face(D, F(t0), "Friendly Grin")
    pose(N, F(t0), WHISPER); hold(N, F(t0) + 1, F(t1), WHISPER, amp=0.3)
    set_face(N, F(t0), "Sly Guy Face")
    shot(t0, t1, ((cam[0], cam[1], 1.25), (288.1, -6.75, 0.95)), ((cam[0] - 0.3, cam[1] - 0.1, 1.23), (288.1, -6.75, 0.95)), lens=(24, 26), fstop=2.8)
    # 17.40-19.00 "He still screamed, Socks!" leaps up; Max deadpan
    t0, t1 = 17.40, 19.00
    cam = (291.4, -4.8)
    dp = (288.5, -6.15)
    mp = (289.25, -7.25)
    stage(t0, {"Dad": sofa("Dad", -6.4, cam), "Narrator": (*mp, 0.0, look(mp, cam))})
    pose(D, F(t0), mix(SIT, OPEN_BOX)); hold(D, F(t0) + 1, F(18.5), mix(SIT, OPEN_BOX), amp=0.4)
    key_obj(D, F(18.5), loc=(SOFA_X, -6.4, seat_z("Dad", SOFA_X, -6.4)), rot=(0, 0, D2R(face_cheat((SOFA_X, -6.4), (290, -6.4), cam, 0.55))))
    key_obj(D, F(18.66), loc=(*dp, 0.35), rot=(0, 0, D2R(look(dp, cam))))
    key_obj(D, F(18.8), loc=(*dp, 0.0), rot=(0, 0, D2R(look(dp, cam))))
    pose(D, F(18.62), mix(HOLD_UP, {"Upperleg.R": (30, 0, 0), "Lowerleg.R": (-50, 0, 0)})); pose(D, F(18.8), HOLD_UP)
    hold(D, F(18.82), F(t1), HOLD_UP, amp=0.6)
    set_face(D, F(t0), "Friendly Grin"); set_face(D, F(18.6), "Joyous Surprise")
    pose(N, F(t0), CROSS); hold(N, F(t0) + 1, F(t1), CROSS, amp=0.3)
    set_face(N, F(t0), "Default Roblox Face"); set_face(N, F(18.7), "Mildly Irritated Face")
    shot(t0, t1, ((cam[0], cam[1], 1.35), (288.8, -6.7, 1.05)), ((cam[0] - 0.2, cam[1] - 0.1, 1.38), (288.8, -6.7, 1.15)), lens=(22, 23), snap=(18.62, 26), fstop=4.0)
    # 19.00-20.85 "Day four hundred, I told Grandma's joke first." Max does the antlers
    t0, t1 = 19.00, 20.85
    cam = (291.1, -4.1)
    mp = (289.05, -6.55)
    stage(t0, {"Grandma": sofa("Grandma", -5.7, cam), "Narrator": (*mp, 0.0, face_cheat(mp, (SOFA_X, -5.7), cam, 0.55))})
    gest(N, F(t0), F(t1), [ANTLERS, mix(ANTLERS, {"Head": (0, 0, 12)})], every=7)
    set_face(N, F(t0), "Know It All Grin")
    pose(Gm, F(t0), SIT); hold(Gm, F(t0) + 1, F(20.2), SIT, amp=0.3); pose(Gm, F(20.3), mix(SIT, LAUGH)); hold(Gm, F(20.32), F(t1), mix(SIT, LAUGH), amp=0.8)
    set_face(Gm, F(t0), "Optimist"); set_face(Gm, F(20.3), "Laughing Fun Face")
    shot(t0, t1, ((cam[0], cam[1], 1.25), (288.4, -6.2, 0.95)), ((cam[0] - 0.3, cam[1] - 0.15, 1.23), (288.4, -6.2, 0.95)), lens=(22, 24), fstop=4.0)
    # 20.85-22.20 "She fell off the couch laughing." rolling on the rug, kicking
    t0, t1 = 20.85, 22.20
    stage(t0, {"Grandma": (288.75, -5.05, 0.15, 0)})
    for i, f in enumerate(range(F(t0), F(t1), 5)):
        lie("Grandma", (f - 1) / FPS, 288.75, -5.05, 0, 14 if i % 2 else -14)
    gest(Gm, F(t0), F(t1), [mix(LAUGH, {"Upperleg.R": (70, 0, 0), "Upperleg.L": (20, 0, 0)}), mix(LAUGH, {"Upperleg.L": (70, 0, 0), "Upperleg.R": (20, 0, 0)})], every=5)
    set_face(Gm, F(t0), "Laughing Fun Face")
    shot(t0, t1, ((290.75, -5.85, 1.7), (288.75, -5.75, 0.2)), ((290.6, -5.85, 1.62), (288.75, -5.75, 0.2)), lens=(22, 24), fstop=4.0)
    shake(t0, t1, amp=0.01, rot=0.6, scale=0.6)


def s_weird():
    N = rig("Narrator")
    # 22.20-23.25 "But some things were weird." evening, Max by the tree
    t0, t1 = 22.20, 23.25
    mood(t0, True)
    cam = (291.4, -6.4)
    mp = (289.55, -8.35)
    stage(t0, {"Narrator": (*mp, 0.0, look(mp, cam))})
    pose(N, F(t0), {"Head": (16, 0, 0)}); hold(N, F(t0) + 1, F(t1), {"Head": (18, 0, 0), "Upperarm.R": (20, 0, 0)}, amp=0.3)
    set_face(N, F(t0), "Concerned")
    shot(t0, t1, ((cam[0], cam[1], 1.35), (288.9, -8.9, 0.95)), ((cam[0] - 0.25, cam[1] - 0.1, 1.32), (288.9, -8.9, 0.95)), lens=(20, 21), fstop=4.0)
    # 23.25-24.95 "There's never a present with my name on it." tags slide past
    t0, t1 = 23.25, 24.95
    stage(t0, {})
    shot(t0, t1, ((289.85, -10.75, 0.42), (288.85, -10.25, 0.17)), ((289.85, -8.55, 0.42), (288.85, -8.25, 0.15)), lens=(30, 30), fstop=2.8)
    # 24.95-26.25 "I'm not in a single family photo." Max beside the photo wall
    t0, t1 = 24.95, 26.25
    cam = (289.3, -3.6)
    mp = (286.65, -3.0)
    stage(t0, {"Narrator": (*mp, 0.0, face_cheat(mp, (285.8, -3.9), cam, 0.7))})
    pose(N, F(t0), mix(POINT, {"Upperarm.R": (10, 0, 30)})); hold(N, F(t0) + 1, F(t1), mix(POINT, {"Upperarm.R": (10, 0, 30)}), amp=0.3)
    set_face(N, F(t0), "Disbelief")
    shot(t0, t1, ((cam[0], cam[1], 1.5), (285.9, -3.6, 1.5)), ((cam[0] - 0.3, cam[1] + 0.1, 1.5), (285.9, -3.5, 1.5)), lens=(20, 21), fstop=5.6)


def s_midnight():
    N, K1, K2, K3 = rig("Narrator"), rig("Kid1"), rig("Kid2"), rig("Kid3")
    # 26.25-27.00 "And at midnight," the clock clicks onto twelve
    t0, t1 = 26.25, 27.00
    stage(t0, {})
    shot(t0, t1, ((293.2, 1.6, 2.3), (293.2, 2.98, 2.35)), ((293.2, 1.75, 2.32), (293.2, 2.98, 2.35)), lens=(38, 42), fstop=4.0)
    # 27.00-28.10 "the whole town freezes." kids frozen mid-snowball fight, snow hanging in the air
    t0, t1 = 27.00, 28.10
    cam = (-1.0, -27.4)
    p1, p2 = (-2.05, -23.3), (0.05, -22.7)
    stage(t0, {"Kid1": (*p1, ZS, face_cheat(p1, p2, cam, 0.55)), "Kid2": (*p2, ZS + 0.12, face_cheat(p2, (3, -21), cam, 0.6))})
    pose(K1, F(t0), THROW); pose(K2, F(t0), RUNF)
    set_face(K1, F(t0), "Laughing Fun Face"); set_face(K2, F(t0), "Joyous Surprise")
    place(ob("SNOWBALL"), t0, (-1.0, -23.55, 1.7)); park(ob("SNOWBALL"), F(t1))
    still(t0, (-1.0, -26.0, 0.3)); still(t1)
    shot(t0, t1, ((cam[0], cam[1], 1.35), (-1.0, -23.0, 1.0)), ((cam[0], cam[1] + 0.35, 1.35), (-1.0, -23.0, 1.0)), lens=(22, 23), fstop=5.6)
    # 28.10-29.66 "So last night, I hid behind the tree." peeking out, lit by the tree
    t0, t1 = 28.10, 29.66
    cam = (288.55, -7.35)
    mp = (286.45, -8.95)
    stage(t0, {"Narrator": (*mp, 0.0, look(mp, cam))})
    pose(N, F(t0), PEEK); hold(N, F(t0) + 1, F(t1), PEEK, amp=0.3)
    set_face(N, F(t0), "Nervous")
    shot(t0, t1, ((cam[0], cam[1], 1.15), (286.55, -8.95, 1.1)), ((cam[0] - 0.25, cam[1] - 0.2, 1.13), (286.55, -8.95, 1.1)), lens=(26, 28), fstop=2.8)
    # 29.66-30.70 "The clock stopped." second hand stuck
    t0, t1 = 29.66, 30.70
    stage(t0, {})
    shot(t0, t1, ((293.05, 1.95, 2.25), (293.2, 2.98, 2.35)), ((293.1, 2.05, 2.27), (293.2, 2.98, 2.35)), lens=(36, 38), fstop=2.8)
    # 30.70-31.88 "The snow stopped in mid air." a kid frozen catching flakes on her tongue
    t0, t1 = 30.70, 31.88
    kp = (4.0, -22.6)
    stage(t0, {"Kid3": (*kp, ZS, 180)})
    pose(K3, F(t0), CATCH); set_face(K3, F(t0), "Joyous Surprise")
    still(t0, (4.0, -24.0, 0.3)); still(t1)
    shot(t0, t1, ((4.05, -24.55, 1.3), (4.0, -22.6, 1.35)), ((4.05, -24.4, 1.3), (4.0, -22.6, 1.35)), lens=(28, 30), fstop=2.8)


def s_santa():
    N, S = rig("Narrator"), rig("Coach")
    fz = 0.1
    # 31.88-33.15 "Big boots came down the chimney." boots drop into the fireplace
    t0, t1 = 31.88, 33.15
    stage(t0, {"Coach": (FP_X, -10.62, 1.55, 0)})
    key_obj(S, F(t0), loc=(FP_X, -10.62, 1.55)); key_obj(S, F(32.75), loc=(FP_X, -10.62, 0.03)); key_obj(S, F(32.85), loc=(FP_X, -10.62, 0.0))
    pose(S, F(t0), {"Upperleg.R": (-10, 0, 0)}); pose(S, F(32.75), {"Upperleg.R": (-10, 0, 0)}); pose(S, F(32.85), {})
    set_face(S, F(t0), "Daring Beard")
    key_energy("FIRE_L", F(t0), 45); key_energy("FIRE_L", F(t1), 0)
    shot(t0, t1, ((FP_X + 0.1, -8.6, 0.5), (FP_X, -10.6, 0.3)), ((FP_X + 0.1, -8.8, 0.48), (FP_X, -10.6, 0.28)), lens=(34, 36), fstop=2.8)
    shake(32.75, 32.95, amp=0.02, rot=0.5, scale=0.4)
    # 33.15-34.20 "Santa looked right at me." from behind the tree, he turns to us
    t0, t1 = 33.15, 34.20
    sp = (FP_X - 0.3, FPY)
    cam = Vector((288.45, -8.2, 1.25))
    y0 = face_cheat(sp, (FP_X, -7), (cam.x, cam.y), 0.45)
    stage(t0, {"Coach": (*sp, fz, y0)})
    key_obj(S, F(33.6), rot=(0, 0, D2R(y0))); key_obj(S, F(33.85), rot=(0, 0, D2R(look(sp, (cam.x, cam.y)))))
    pose(S, F(t0), {}); hold(S, F(t0) + 1, F(t1), {"Head": (4, 0, 0)}, amp=0.3)
    set_face(S, F(t0), "Daring Beard"); set_face(S, F(33.86), "Sly Guy Face")
    tg = Vector((sp[0], sp[1], 1.55))
    shot(t0, t1, (tuple(cam), tuple(tg)), (tuple(cam + (tg - cam) * 0.08), tuple(tg)), lens=(36, 38), fstop=2.8)
    # 34.20-35.30 "Oh. You got out again." close, hands on hips
    t0, t1 = 34.20, 35.30
    sp = (290.3, -8.9); cam = (288.45, -7.9)
    stage(t0, {"Coach": (*sp, 0.0, look(sp, cam))})
    pose(S, F(t0), HIPS); hold(S, F(t0) + 1, F(t1), mix(HIPS, {"Head": (6, 0, -6)}), amp=0.4)
    set_face(S, F(t0), "Know It All Grin"); set_face(S, F(34.6), "Smug")
    hc = Vector((sp[0], sp[1], 1.62)); fw = (Vector(cam + (0,)) - Vector(sp + (0,))).normalized()
    shot(t0, t1, (tuple(hc + fw * 1.9 + Vector((0, 0, -0.15))), tuple(hc)), (tuple(hc + fw * 1.65 + Vector((0, 0, -0.12))), tuple(hc)), lens=(28, 30), fstop=2.0)
    # 35.30-36.80 "He put me in a box and tied a bow." Max in the box, Santa behind it brings the lid down
    t0, t1 = 35.30, 36.80
    cam = (289.95, -6.85)
    zin = 0.04 - THIGH * CAST["Narrator"]["scale"] + 0.012
    sp = (289.5, -10.45)
    stage(t0, {"Narrator": (BX, BY, 0.04, look((BX, BY), cam)), "Coach": (*sp, 0.0, look(sp, cam))})
    key_obj(N, F(35.92), loc=(BX, BY, 0.04)); key_obj(N, F(36.04), loc=(BX, BY - 0.2, zin))
    show(ob("BIGBOX"), t0)
    lid = ob("BIGBOX_LID")
    key_obj(lid, F(t0), loc=(BX, BY - 0.8, 2.3), rot=(D2R(6), 0, 0)); key_obj(lid, F(35.85), loc=(BX, BY - 0.35, 1.75), rot=(D2R(4), 0, 0))
    key_obj(lid, F(36.08), loc=(BX, BY, BB_H), rot=(0, 0, 0))
    UP_LID = mix(HOLD_LID, {"Upperarm.R": (165, 0, -8), "Upperarm.L": (165, 0, 8), "Head": (-6, 0, 0), "Uppertorso": (0, 0, 0)})
    pose(S, F(t0), UP_LID); pose(S, F(35.85), mix(HOLD_LID, {"Head": (0, 0, 0)}))
    DN_LID = mix(HOLD_LID, {"Upperarm.R": (85, 0, 0), "Upperarm.L": (85, 0, 0), "Uppertorso": (10, 0, 0), "Head": (-4, 0, 0)})
    pose(S, F(36.08), DN_LID); hold(S, F(36.1), F(t1), DN_LID, amp=0.3)
    set_face(S, F(t0), "Cheerful Grin")
    pose(N, F(t0), SHOCK); hold(N, F(t0) + 1, F(35.88), SHOCK, amp=0.5); pose(N, F(35.92), mix(SIT, DUCK, {"Uppertorso": (22, 0, 0)}))
    set_face(N, F(t0), "Aghast")
    show(ob("BIGBOX_LID"), t0)
    for o in bow_parts(): key_vis(o, F(36.36), True)
    for m in body_meshes(N): key_vis(m, 1, True); key_vis(m, F(35.93), False); key_vis(m, F(38.62), True)
    shot(t0, t1, ((cam[0], cam[1], 1.7), (BX, BY - 0.4, 1.3)), ((cam[0] - 0.1, cam[1] - 0.2, 1.68), (BX, BY - 0.4, 1.25)), lens=(30, 31), snap=(36.36, 34), fstop=4.0)


def s_morning2():
    N, T, D, Gm = rig("Narrator"), rig("Teacher"), rig("Dad"), rig("Grandma")
    lid = ob("BIGBOX_LID")
    zin = 0.04 - THIGH * CAST["Narrator"]["scale"] + 0.012
    mp = (290.3, -10.05)                     # Mom behind the box's far corner, facing us across it
    # 36.80-38.55 "This morning, Mom opened the biggest present." daylight, fire on, Mom lifts the lid
    t0, t1 = 36.80, 38.55
    mood(t0, False)
    cam = (289.2, -6.75)
    stage(t0, {"Teacher": (*mp, 0.0, face_cheat(mp, (BX, BY), cam, 0.6)), "Narrator": (BX, BY - 0.2, zin, look((BX, BY), cam))})
    pose(N, F(t0), mix(SIT, DUCK, {"Uppertorso": (22, 0, 0)}))
    pose(T, F(t0), OPEN_BOX); pose(T, F(37.9), OPEN_BOX); pose(T, F(38.35), mix(HOLD_LID, {"Head": (0, 0, 0)})); hold(T, F(38.37), F(t1), mix(HOLD_LID, {"Head": (0, 0, 0)}), amp=0.3)
    set_face(T, F(t0), "Joyous Surprise")
    key_obj(lid, F(t0), loc=(BX, BY, BB_H), rot=(0, 0, 0)); key_obj(lid, F(37.9), loc=(BX, BY, BB_H), rot=(0, 0, 0))
    key_obj(lid, F(38.4), loc=(BX + 0.45, BY - 0.55, 1.85), rot=(D2R(10), 0, 0))
    shot(t0, t1, ((cam[0], cam[1], 1.55), (289.75, -9.6, 1.0)), ((cam[0] + 0.1, cam[1] - 0.2, 1.52), (289.75, -9.6, 1.0)), lens=(22, 23), fstop=5.6)
    # 38.55-40.00 "A boy! Just what I wanted!" Max pops up wearing the bow
    t0, t1 = 38.55, 40.00
    cam = (289.15, -7.1)
    stage(t0, {"Teacher": (*mp, 0.0, look(mp, cam)), "Narrator": (BX, BY - 0.2, zin, look((BX, BY), cam))})
    park(lid, F(t0))
    key_obj(N, F(38.62), loc=(BX, BY, 0.04))
    pose(N, F(t0), mix(SIT, DUCK, {"Uppertorso": (22, 0, 0)})); pose(N, F(38.62), TADA); hold(N, F(38.66), F(t1), TADA, amp=0.4)
    set_face(N, F(t0), "Awkward Grin")
    pose(T, F(t0), HANDS_UP); hold(T, F(t0) + 1, F(t1), HANDS_UP, amp=0.8)
    set_face(T, F(t0), "Joyous Surprise"); set_face(T, F(39.3), "Super Happy Joy")
    shot(t0, t1, ((cam[0], cam[1], 1.45), (289.85, -9.6, 1.2)), ((cam[0] + 0.1, cam[1] - 0.15, 1.45), (289.85, -9.6, 1.2)), lens=(24, 25), snap=(38.72, 28), fstop=4.0)
    # 40.00-41.05 "They don't forget Christmas." the whole family crowds round behind the box, beaming
    t0, t1 = 40.00, 41.05
    cam = (289.55, -6.35)
    dp, gp = (290.65, -9.15), (288.95, -10.4)
    stage(t0, {"Teacher": (*mp, 0.0, look(mp, cam)), "Narrator": (BX, BY, 0.04, look((BX, BY), cam)),
               "Dad": (*dp, 0.0, look(dp, cam)), "Grandma": (*gp, 0.0, look(gp, cam))})
    pose(N, F(t0), {}); hold(N, F(t0) + 1, F(t1), {"Head": (4, 0, 0)}, amp=0.3)
    set_face(N, F(t0), "Awkward Grin")
    pose(T, F(t0), HANDS_UP); hold(T, F(t0) + 1, F(t1), HANDS_UP, amp=0.6)
    pose(D, F(t0), HOLD_UP); hold(D, F(t0) + 1, F(t1), HOLD_UP, amp=0.6)
    pose(Gm, F(t0), LAUGH); hold(Gm, F(t0) + 1, F(t1), LAUGH, amp=0.5)
    set_face(T, F(t0), "Super Happy Joy"); set_face(D, F(t0), "Joyous Surprise"); set_face(Gm, F(t0), "Friendly Smile")
    shot(t0, t1, ((cam[0], cam[1], 1.55), (289.6, -9.6, 1.2)), ((cam[0], cam[1] - 0.2, 1.53), (289.6, -9.6, 1.2)), lens=(21, 22), fstop=5.6)
    # 41.05-END "They forget me." slow push into Max's face; the family a blur of smiles behind
    t0, t1 = 41.05, END_T
    stage(t0, {"Teacher": (*mp, 0.0, look(mp, cam)), "Narrator": (BX, BY, 0.04, look((BX, BY), cam)),
               "Dad": (*dp, 0.0, look(dp, cam)), "Grandma": (*gp, 0.0, look(gp, cam))})
    pose(N, F(t0), {}); hold(N, F(t0) + 1, F(t1), {"Head": (6, 0, 0)}, amp=0.2)
    set_face(N, F(t0), "Awkward Grin"); set_face(N, F(41.6), "Nervous")
    for a in (T, D, Gm): pose(a, F(t0), HANDS_UP if a is T else LAUGH); hold(a, F(t0) + 1, F(t1), HANDS_UP if a is T else LAUGH, amp=0.4)
    hc = Vector((BX, BY, 0.04 + 4.75 * sc_of("Narrator")))
    fw = (Vector(cam + (0,)) - Vector((BX, BY, 0))).normalized()
    shot(t0, t1, (tuple(hc + fw * 1.35 + Vector((0, 0, 0.02))), tuple(hc)), (tuple(hc + fw * 0.95 + Vector((0, 0, 0.02))), tuple(hc)), lens=(30, 32), fstop=2.0)


# ====================================================================== build
def xmas_init():
    f = 1
    for cn in ("PARTY_K", "PAWPROPS", "PAW_STREET", "PAW_FX", "PAW_MAIL", "INSERT_PAW", "SET_Junk", "SET_Class", "SET_School", "YARD",
               "SET_Court", "SET_Store", "PIGEON_A", "PIGEON_B", "PROPS", "CLIMB", "GLOBE", "GIANT_ROOM"):
        for m in coll_meshes(cn): key_vis(m, f, False)
    for m in coll_meshes("SNOWPROPS"):
        top = m
        while top.parent: top = top.parent
        if top.name != "CLOCK": key_vis(m, f, False)
    for nm in ("SN_Disc", "BIGFLAKES_M", "LV_LampPole", "LV_LampShade", "LV_Plant", "LV_Bowl", "Coach_Acc_607702162", "CL_Rain", "MAIL_Puddle"):
        if bpy.data.objects.get(nm): key_vis(ob(nm), f, False)
    for o in list(bpy.data.objects):
        if o.name.startswith(("BD_Desk", "BD_Chair")) and not o.name == "BD_Desk": key_vis(o, f, False)
        if o.name.startswith("BD_DLeg"): pass
    if bpy.data.objects.get("CLOUD_ROOT"):
        for m in meshes(ob("CLOUD_ROOT")): key_vis(m, f, False)
    for nm in ("SN_Ground", "SN_Lawn", "SN_PorchRoof"): key_vis(ob(nm), f, True)
    hide(ob("BIGBOX"), 0.0); hide(ob("BIGBOX_LID"), 0.0)
    for o in bow_parts(): key_vis(o, f, False)
    for nm in ("TURKEY_B", "PILLOW_T", "FEATHERS", "SNOWBALL", "BIGBOX_LID"): park(ob(nm), f)
    park(ob("FLAKES"), f); park(ob("FLAKES_STILL"), f)
    cy = ob("FLAKES_Cyc"); key_obj(cy, 1, loc=(0, 0, 0)); key_obj(cy, 401, loc=(0, 0, -20))
    for fc in fcurves(cy):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    # the clock: 11:59:56 ... ticks to 12:00 on "midnight", then the second hand never moves again
    h, m, s = ob("CLOCK_H"), ob("CLOCK_M"), ob("CLOCK_S")
    key_obj(h, 1, rot=(0, D2R(359.5), 0)); key_obj(m, 1, rot=(0, D2R(354), 0)); key_obj(s, 1, rot=(0, D2R(330), 0))
    for i, tt in enumerate((26.25, 26.4, 26.54)):
        key_obj(s, F(tt), rot=(0, D2R(342 + 6 * i), 0)); key_obj(s, F(tt) + 1, rot=(0, D2R(342 + 6 * i), 0))
    key_obj(h, F(26.54) - 1, rot=(0, D2R(359.5), 0)); key_obj(m, F(26.54) - 1, rot=(0, D2R(354), 0))
    key_obj(h, F(26.54), rot=(0, D2R(360), 0)); key_obj(m, F(26.54), rot=(0, D2R(360), 0))
    for o in (h, m, s):
        for fc in fcurves(o):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    # attachments
    def att(o, n, bone, off, rot=(0, 0, 0), metres=True):
        attach(o, n, bone, off, rot)
        k = 1 / sc_of(n) if metres else 1.0; o.scale = (k, k, k)
    att(ob("SANTA_HAT"), "Coach", "Head", (0, 0, 1.4), metres=False)
    att(ob("BEARD"), "Coach", "Head", (0, -1.02, 0.3), metres=False)
    att(ob("BELT"), "Coach", "Lowertorso", (0, 0, -0.08), metres=False)
    att(ob("BOW_HEAD"), "Narrator", "Head", (0, 0, 1.45), (0, 0, 0), metres=False)
    for mm in meshes(ob("BOW_HEAD")): key_vis(mm, f, False)
    show(ob("BOW_HEAD"), 38.55)
    hs = ob("BOW_HEAD"); hs.scale = (3.2, 3.2, 3.2)
    place(ob("PRESENT_S"), 2.86, (288.25, -6.35, 0.75))
    for mm in meshes(ob("PRESENT_S")): key_vis(mm, f, False)
    show(ob("PRESENT_S"), 2.86, 4.86); show(ob("PRESENT_S"), 15.65, 18.55)
    att(ob("SOCKS"), "Dad", "Hand.R", (0, 0.42, 0.05), (-90, 0, 0))
    for mm in meshes(ob("SOCKS")): key_vis(mm, f, False)
    show(ob("SOCKS"), 4.92, 6.10); show(ob("SOCKS"), 18.6, 19.0); show(ob("SOCKS"), 40.0)
    att(ob("KNIFE"), "Dad", "Hand.R", (0, 0.42, 0.05), (90, 0, 0))
    for mm in meshes(ob("KNIFE")): key_vis(mm, f, False)
    show(ob("KNIFE"), 14.62, 15.65)
    att(ob("MARKER"), "Narrator", "Hand.R", (0, 0.42, 0.05), (-90, 0, 0))
    for mm in meshes(ob("MARKER")): key_vis(mm, f, False)
    show(ob("MARKER"), 11.25, 12.42)
    for mm in meshes(ob("TURKEY")): key_vis(mm, f, False)
    show(ob("TURKEY"), 12.42, 13.85)
    ob("XT_Glow").location = (1.0, 0.5, 1.2)
    rig("Coach")["face"] = 0


def build_xmas():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); CAM.data.clip_end = 900
    xmas_init()
    s_open(); s_morning(); s_tests(); s_weird(); s_midnight(); s_santa(); s_morning2()
    finalize_cuts(); const_lights()
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
