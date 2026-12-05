"""
scenes_court.py: "In this town, everyone gets invited out... except ME" — every shot, timed to
12_court/audio/narration_words.json.  exec after: my_chars, world_my, world_whistle, world_gremlin, world_court,
anim_core, autocam2, scenes, scenes2.   build_court() -> REPORT
Cast: Narrator = Max (the loser), Kid1 = Jaylen, Bully = their captain, Brother = the new kid.
"""
import bpy, math, random
from mathutils import Vector, Matrix

END_T = 45.20
REPORT = []
D2R = math.radians
ZC, ZL, ZW, ZR, ZY = 0.20, 0.29, 0.14, 0.02, 0.005
J = "Kid1"
LAMP_E, FILL_E, PARTY_E = 2600.0, 320.0, 1600.0

SIT_P = {"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0), "Upperleg.L": (90, 0, 0), "Lowerleg.L": (-90, 0, 0)}
LEAN = {"Upperarm.R": (18, 0, 26), "Lowerarm.R": (95, 0, 0), "Upperarm.L": (18, 0, -26), "Lowerarm.L": (95, 0, 0),
        "Upperleg.R": (8, 0, -8), "Upperleg.L": (-4, 0, 6), "Uppertorso": (-4, 0, 0), "Head": (4, 0, 0)}
DRIB_A = {"Upperarm.R": (32, 0, -6), "Lowerarm.R": (40, 0, 0), "Uppertorso": (10, 0, 0), "Lowertorso": (6, 0, 0), "Head": (2, 0, 0),
          "Upperleg.R": (20, 0, 0), "Lowerleg.R": (-30, 0, 0), "Upperleg.L": (24, 0, 0), "Lowerleg.L": (-34, 0, 0)}
DRIB_B = dict(DRIB_A, **{"Lowerarm.R": (20, 0, 0)})
SET_P = {"Upperarm.R": (125, 0, -12), "Lowerarm.R": (95, 0, 0), "Upperarm.L": (115, 0, 14), "Lowerarm.L": (95, 0, 0), "Head": (-6, 0, 0),
         "Upperleg.R": (18, 0, 0), "Lowerleg.R": (-30, 0, 0), "Upperleg.L": (18, 0, 0), "Lowerleg.L": (-30, 0, 0)}
SHOOT_P = {"Upperarm.R": (172, 0, -6), "Lowerarm.R": (8, 0, 0), "Upperarm.L": (150, 0, 10), "Lowerarm.L": (30, 0, 0), "Head": (-12, 0, 0)}
HOLDB = {"Upperarm.R": (50, 0, 22), "Lowerarm.R": (55, 0, 0), "Upperarm.L": (50, 0, -22), "Lowerarm.L": (55, 0, 0)}
CARRY = {"Upperarm.R": (12, 0, -8), "Lowerarm.R": (30, 0, 0)}
DANCE = [{"Upperarm.R": (165, 0, -20), "Upperarm.L": (165, 0, 20), "Head": (-10, 0, 8), "Uppertorso": (0, 6, 0)},
         {"Upperarm.R": (120, 0, -50), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (60, 0, 40), "Lowerarm.L": (60, 0, 0), "Head": (4, 0, -8), "Uppertorso": (0, -6, 0)},
         {"Upperarm.R": (160, 0, -10), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (20, 0, 30), "Head": (-6, 0, 10)},
         {"Upperarm.R": (40, 0, -40), "Lowerarm.R": (90, 0, 0), "Upperarm.L": (150, 0, 30), "Lowerarm.L": (20, 0, 0), "Head": (0, 0, -10)}]
CHEER = [{"Upperarm.R": (170, 0, -25), "Upperarm.L": (170, 0, 25), "Head": (-12, 0, 0)},
         {"Upperarm.R": (150, 0, -45), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (150, 0, 45), "Lowerarm.L": (30, 0, 0), "Head": (-6, 0, 0)}]


def ob(n): return bpy.data.objects[n]


_walk_core = walk


def walk(arm, f0, f1, p0, p1, **kw):
    """anim_core.walk, ending one frame early so the end key never sits on the next cut."""
    return _walk_core(arm, f0, f1 - 1, p0, p1, **kw)


def sc_of(n): return 0.27 * CAST[n]["scale"]


def fwd(yaw): return Vector((-math.sin(D2R(yaw)), math.cos(D2R(yaw)), 0))


def rgt(yaw): return Vector((math.cos(D2R(yaw)), math.sin(D2R(yaw)), 0))


def shake(t0, t1, amp=0.05, rot=0.6):
    f0, f1 = F(t0), F(t1) - 1
    for fc in fcurves(CAM):
        if fc.data_path not in ("location", "rotation_euler"): continue
        m = fc.modifiers.new('NOISE'); m.scale = 1.6; m.phase = random.random() * 50
        m.strength = amp * 2 if fc.data_path == "location" else math.radians(rot) * 2
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 1; m.blend_out = 1


def linear(o, f0, f1):
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if f0 <= k.co.x <= f1: k.interpolation = 'LINEAR'


# ---------------------------------------------------------------- lighting state
def bg(): return next(n for n in bpy.context.scene.world.node_tree.nodes if n.type == 'BACKGROUND')


def state(t, night=True, party=False, lamp=False, rain=False):
    f = F(t)
    set_night(f, night)
    for i in range(3):
        L = ob(f"PT_L{i}").data; L.energy = PARTY_E if party else 0.0; L.keyframe_insert("energy", frame=f)
    for n, e in (("CT_Lamp", LAMP_E), ("CT_Fill", FILL_E), ("CT_Fill2", 220.0)):
        L = ob(n).data; L.energy = e if lamp else 0.0; L.keyframe_insert("energy", frame=f)
    key_vis(ob("RAIN_Drops"), f, rain)


def const_lights():
    ids = [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT']
    for idb in ids:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


# ---------------------------------------------------------------- props
def ball_at(o, f, p): key_obj(o, f, loc=tuple(p))


def ball_off(o, t): key_obj(o, F(t), loc=(0, 900, -50))


def ball_arc(o, t0, t1, p0, p1, apex):
    """parabola p0 -> p1 peaking at z=apex; keyed every frame, linear."""
    f0, f1 = F(t0), F(t1); p0, p1 = Vector(p0), Vector(p1)
    a = max(apex, p0.z + 0.05, p1.z + 0.05)
    # z(u) quadratic through p0.z, apex at u*, p1.z
    h0, h1 = a - p0.z, a - p1.z
    us = math.sqrt(h0) / (math.sqrt(h0) + math.sqrt(h1))
    for f in range(f0, f1 + 1):
        u = (f - f0) / max(1, f1 - f0)
        xy = p0.lerp(p1, u)
        z = a - h0 * ((u - us) / us) ** 2 if u <= us else a - h1 * ((u - us) / (1 - us)) ** 2
        key_obj(o, f, loc=(xy.x, xy.y, z), rot=(D2R(u * 540), D2R(u * 120), 0))
    linear(o, f0, f1)


def bounces(o, t0, p, d, floor, n=3, h=0.5, step=0.3, every=7):
    """a few decaying bounces starting at p, travelling along d (xy vector per bounce)."""
    p = Vector(p); t = t0
    for i in range(n):
        q = p + Vector((d[0], d[1], 0)); q.z = floor
        ball_arc(o, t, t + every / 24, p, q, floor + h)
        p = q; t += every / 24; h *= 0.45; every = max(3, int(every * 0.75))
    return t


def dribble(o, n, t0, t1, root, yaw, period=0.42, top=None, low=False):
    """ball between the right hand and the floor; rig pose alternates DRIB_A/B."""
    s = CAST[n]["scale"]; f0, f1 = F(t0), F(t1)
    r = Vector(root); side = rgt(yaw) * 0.37 * s / 0.95 + fwd(yaw) * 0.30 * s / 0.95
    zt = (top or 0.50 * s / 0.95) if not low else 0.27
    zf = r.z + 0.12
    half = period * 24 / 2; f = f0; up = True; k = 0
    while f <= f1:
        z = r.z + zt if up else zf
        key_obj(o, int(f), loc=tuple(r + side + Vector((0, 0, z - r.z))), rot=(D2R(k * 40), 0, 0),
                scale=(1, 1, 1) if up else ((1.12, 1.12, 0.78) if low else (1.05, 1.05, 0.92)))
        pose(rig(n), int(f), DRIB_A if up else DRIB_B)
        f += half; up = not up; k += 1
    for fc in fcurves(o):
        for kp in fc.keyframe_points:
            if f0 <= kp.co.x <= f1: kp.interpolation = 'SINE' if fc.data_path == "location" else 'LINEAR'


def hand_card(n, t0, t1, tag, offset=(0, 0.35, 0.25)):
    src = ob("IC_Card0"); o = bpy.data.objects.get("ICX_" + tag)
    if not o:
        o = src.copy(); o.name = "ICX_" + tag; prop_coll().objects.link(o)
    attach(o, n, "Hand.R", offset, (0, 0, 180)); k = 1 / sc_of(n); o.scale = (k, k, k)
    key_vis(o, 1, False); key_vis(o, F(t0), True); key_vis(o, F(t1), False)
    return o


def hat_on(n, t0, t1, tag):
    src = ob("HAT_J"); o = bpy.data.objects.get("HATX_" + tag)
    if not o:
        o = src.copy(); o.name = "HATX_" + tag; prop_coll().objects.link(o)
        p = ob("HAT_J_Pom").copy(); p.name = "HATX_" + tag + "_Pom"; prop_coll().objects.link(p); p.parent = o
    attach(o, n, "Head", (0, -0.5, 1.45), (0, 0, 0)); k = 1 / sc_of(n); o.scale = (k, k, k)
    for x in (o, o.children[0]):
        key_vis(x, 1, False); key_vis(x, F(t0), True); key_vis(x, F(t1), False)
    return o


def carry_ball(n, t0, t1, tag):
    o = bpy.data.objects.get("BALLX_" + tag)
    if not o:
        o = ob("BALL").copy(); o.name = "BALLX_" + tag; prop_coll().objects.link(o)
    attach(o, n, "Hand.R", (0, 0.42, 0.1)); k = 1 / sc_of(n); o.scale = (k, k, k)
    key_vis(o, 1, False); key_vis(o, F(t0), True); key_vis(o, F(t1), False)
    return o


def dance(n, t0, t1, seed=0, face=None):
    a = rig(n); r = random.Random(seed)
    poses = DANCE[seed % 4:] + DANCE[:seed % 4]
    gest(a, F(t0), F(t1), poses, every=5 + r.randint(0, 2), hip=0.05)
    if face: set_face(a, F(t0), face)


def seat(n, x, y, yaw=0):
    return (x, y, seat_z(n, x, y), yaw)


# ---------------------------------------------------------------- places
PARTY_AT = {"Kid2": (-1.6, -22.4, 180), "Kid3": (1.0, -22.9, 172), "Sister": (-0.2, -21.3, 190), "Cashier": (2.4, -21.4, 165),
            "Bully": (-3.6, -21.6, 200), J: (0.5, -19.8, 180)}
FENCE = (91.38, 99.5)


def party_stage(t, extra=None, skip=()):
    pl = {n: (x, y, ZL, yw) for n, (x, y, yw) in PARTY_AT.items() if n not in skip}
    if extra: pl.update(extra)
    stage(t, pl)


# ====================================================================== SHOTS
def s_open():
    N = rig("Narrator")
    # 0.00-0.95 the party, wide from the street
    t0, t1 = 0.0, 0.95
    state(t0, night=True, party=True)
    party_stage(t0)
    for i, n in enumerate(PARTY_AT): dance(n, t0, 1.80, seed=i, face=["Super Happy Joy", "Laughing Fun Face", "Joyous Surprise"][i % 3])
    hat_on(J, 0.0, 7.0, "party")
    shot(t0, t1, ((0.6, -31.8, 2.6), (0.0, -21.0, 1.6)), ((0.5, -30.6, 2.4), (0.0, -21.0, 1.5)), lens=(30, 31), fstop=8.0)
    # 0.95-1.80 into the dancers
    t0, t1 = 0.95, 1.80
    shot(t0, t1, ((-0.3, -26.2, 1.25), (0.0, -21.6, 1.15)), ((-0.25, -25.6, 1.22), (0.0, -21.6, 1.15)), lens=(30, 31), fstop=4.0)
    # 1.80-2.34 "Except me." across the street on the curb, lit by the party
    t0, t1 = 1.80, 2.34
    np_ = (0.5, -36.75)
    stage(t0, {"Narrator": seat("Narrator", *np_, 0)})
    pose(N, F(t0), mix(SIT_P, HOLDB)); pose(N, F(4.22), mix(SIT_P, HOLDB))
    set_face(N, F(t0), "Sad")
    b = ob("BALL"); ball_at(b, F(t0), (0.5, -36.38, 0.42))
    shot(t0, t1, ((0.85, -34.3, 0.95), (0.5, -36.75, 0.6)), ((0.82, -34.5, 0.93), (0.5, -36.75, 0.6)), lens=(32, 33), fstop=2.8)
    # 2.34-3.22 "Because I'm a loser."
    t0, t1 = 2.34, 3.22
    set_face(N, F(t0), "Sad")
    shot(t0, t1, ((0.64, -35.6, 0.97), (0.5, -36.75, 0.84)), ((0.62, -35.72, 0.96), (0.5, -36.75, 0.84)), lens=(38, 40), fstop=2.0)
    # 3.22-4.22 "So are you." points straight at us — "Anyway." back to sulking
    t0, t1 = 3.22, 4.22
    pose(N, F(t0), mix(SIT_P, HOLDB)); pose(N, F(3.34), mix(SIT_P, {"Upperarm.R": (88, 0, 0), "Lowerarm.R": (2, 0, 0), "Uppertorso": (-4, 0, 0), "Head": (-4, 0, 0)}))
    pose(N, F(3.9), mix(SIT_P, {"Upperarm.R": (90, 0, 2), "Lowerarm.R": (0, 0, 0), "Uppertorso": (-4, 0, 0), "Head": (-4, 0, 6)}))
    pose(N, F(4.04), mix(SIT_P, HOLDB, {"Head": (6, 0, 0)}))
    set_face(N, F(t0), "Know It All Grin"); set_face(N, F(4.0), "Sad")
    shot(t0, t1, ((0.55, -35.55, 0.92), (0.5, -36.75, 0.82)), ((0.54, -35.62, 0.92), (0.5, -36.75, 0.82)), lens=(30, 30), fstop=2.0)
    ball_off(b, 4.22)


def s_parties():
    # 4.22-4.94 "Pool parties."
    t0, t1 = 4.22, 4.94
    state(t0, night=True, party=True)
    pool = {"Kid2": (8.2, -20.9, ZL, 190), "Kid3": (9.9, -20.3, ZL, 160), "Sister": (9.1, -21.6, ZL, 180)}
    party_stage(t0, extra=pool, skip=("Kid2", "Kid3", "Sister", "Bully", "Cashier"))
    stage(t0, dict(pool, **{J: (6.4, -22.6, ZL, 150)}))
    for i, n in enumerate(pool): dance(n, t0, t1, seed=i + 3, face="Super Happy Joy")
    dance(J, t0, t1, seed=1, face="Laughing Fun Face")
    shot(t0, t1, ((8.5, -26.2, 1.55), (8.9, -21.0, 0.85)), ((8.55, -25.9, 1.52), (8.9, -21.0, 0.85)), lens=(54, 56), fstop=4.0)
    # 4.94-5.70 "Pizza parties."
    t0, t1 = 4.94, 5.70
    pz = {"Cashier": (-10.3, -19.9, ZL, 186), "Bully": (-8.7, -19.95, ZL, 176), J: (-9.5, -19.7, ZL, 180)}
    stage(t0, pz)
    for i, n in enumerate(pz):
        a = rig(n); gest(a, F(t0), F(t1), [{"Upperarm.R": (100, 0, 10), "Lowerarm.R": (80, 0, 0), "Head": (-4, 0, 0)},
                                           {"Upperarm.R": (70, 0, 10), "Lowerarm.R": (60, 0, 0), "Head": (4, 0, 0)}], every=5 + i)
        set_face(a, F(t0), ["Super Happy Joy", "Laughing Fun Face", "Joyous Surprise"][i])
    shot(t0, t1, ((-9.4, -23.7, 1.55), (-9.5, -20.6, 1.05)), ((-9.42, -23.4, 1.52), (-9.5, -20.6, 1.05)), lens=(30, 31), fstop=4.0)
    # 5.70-6.52 "Birthday parties."
    t0, t1 = 5.70, 6.52
    bd = {"Sister": (3.2, -22.6, ZL, 180), "Kid2": (2.2, -22.9, ZL, 160), "Kid3": (4.3, -22.8, ZL, 200), J: (1.4, -23.4, ZL, 150)}
    stage(t0, bd)
    for i, n in enumerate(bd): dance(n, t0, t1, seed=i + 5, face=["Super Happy Joy", "Joyous Surprise", "Laughing Fun Face", "Cheerful Grin"][i])
    shot(t0, t1, ((3.0, -26.6, 1.5), (3.1, -23.0, 1.2)), ((3.0, -26.2, 1.48), (3.1, -23.0, 1.2)), lens=(30, 31), fstop=4.0)


def s_invites():
    N = rig("Narrator")
    # 6.52-7.74 "Every invite came from Jaylen." school yard, day
    t0, t1 = 6.52, 7.74
    state(t0, night=False)
    jp, k2, k3 = (0.0, 203.0), (-0.95, 202.0), (0.95, 201.9)
    stage(t0, {J: (*jp, ZY, 180), "Kid2": (*k2, ZY, cheat(k2, jp, 0, 0.5)), "Kid3": (*k3, ZY, cheat(k3, jp, 0, 0.5))})
    A = rig(J); set_face(A, F(t0), "Smug")
    pose(A, F(t0), {"Upperarm.R": (70, 0, -10), "Lowerarm.R": (30, 0, 0)}); pose(A, F(6.95), {"Upperarm.R": (80, 0, -30), "Lowerarm.R": (10, 0, 0)})
    pose(A, F(7.25), {"Upperarm.R": (80, 0, 20), "Lowerarm.R": (10, 0, 0)}); pose(A, F(t1), {"Upperarm.R": (60, 0, 0), "Lowerarm.R": (30, 0, 0)})
    hand_card(J, t0, 7.0, "j1"); hand_card(J, t0, 7.3, "j2", (0.15, 0.35, 0.3))
    for n, tg, tc in (("Kid2", "k2", 6.98), ("Kid3", "k3", 7.28)):
        a = rig(n); set_face(a, F(t0), "Joyous Surprise"); set_face(a, F(tc), "Super Happy Joy")
        pose(a, F(t0), REST); pose(a, F(tc) - 3, {"Upperarm.R": (80, 0, 0)}); pose(a, F(tc) + 4, {"Upperarm.R": (165, 0, -20), "Lowerarm.R": (10, 0, 0)})
        pose(a, F(t1), {"Upperarm.R": (160, 0, -10), "Lowerarm.R": (20, 0, 0)})
        hand_card(n, tc, 8.82, tg)
    shot(t0, t1, ((0.25, 199.4, 1.25), (0.0, 202.4, 0.95)), ((0.22, 199.75, 1.22), (0.0, 202.4, 0.95)), lens=(30, 31), fstop=4.0)
    # 7.74-8.82 "None of them came to me." hand out; Jaylen walks past
    t0, t1 = 7.74, 8.82
    np_ = (0.0, 200.8)
    stage(t0, {"Narrator": (*np_, ZY, 180), J: (1.7, 201.6, ZY, 90), "Kid2": (-1.2, 202.2, ZY, 200), "Kid3": (1.1, 202.5, ZY, 160)})
    set_face(N, F(t0), "Awkward Grin"); set_face(N, F(8.25), "Sad")
    pose(N, F(t0), REST); pose(N, F(7.9), {"Upperarm.R": (75, 0, -4), "Lowerarm.R": (10, 0, 0)}); hold(N, F(7.95), F(8.3), {"Upperarm.R": (75, 0, -4), "Lowerarm.R": (10, 0, 0)}, amp=0.2)
    pose(N, F(8.5), {"Upperarm.R": (20, 0, 0), "Head": (14, 0, 0)}); pose(N, F(t1), {"Upperarm.R": (6, 0, 0), "Head": (16, 0, 0)})
    walk(rig(J), F(t0), F(t1), (1.7, 201.6, ZY), (-1.9, 201.6, ZY)); set_face(rig(J), F(t0), "Smug")
    for n in ("Kid2", "Kid3"): gest(rig(n), F(t0), F(t1), CHEER, every=6); set_face(rig(n), F(t0), "Super Happy Joy")
    shot(t0, t1, ((0.15, 197.9, 1.1), (0.0, 200.8, 0.95)), ((0.12, 198.15, 1.08), (0.0, 200.8, 0.95)), lens=(30, 31), fstop=2.8)


def s_court_alone():
    N = rig("Narrator"); b = ob("BALL")
    # 8.82-10.58 "So every night, while the whole town partied," walking the far sidewalk, party lights behind
    t0, t1 = 8.82, 10.58
    state(t0, night=True, party=True)
    party_stage(t0)
    for i, n in enumerate(PARTY_AT): dance(n, t0, t1, seed=i + 2)
    stage(t0, dict({n: (x, y, ZL, yw) for n, (x, y, yw) in PARTY_AT.items()}, **{"Narrator": (6.0, -37.0, ZW, 90)}))
    walk(N, F(t0), F(t1), (6.0, -37.0, ZW), (0.4, -37.2, ZW)); set_face(N, F(t0), "Sad")
    carry_ball("Narrator", t0, t1, "walk")
    shot(t0, t1, ((3.3, -39.5, 1.0), (5.3, -37.0, 1.0)), ((-1.5, -39.7, 1.0), (0.9, -37.2, 1.0)), lens=(34, 35), fstop=4.0)
    # 10.58-11.66 "I went to the old court." wide, lamp-lit
    t0, t1 = 10.58, 11.66
    state(t0, night=True, lamp=True)
    stage(t0, {"Narrator": (96.0, 93.2, ZC, -30)})
    walk(N, F(t0), F(t1), (96.0, 93.2, ZC), (97.7, 96.4, ZC)); set_face(N, F(t0), "Sad")
    carry_ball("Narrator", t0, t1, "court")
    shot(t0, t1, ((99.9, 101.2, 2.1), (96.6, 94.4, 0.85)), ((99.8, 100.9, 2.0), (97.3, 95.7, 0.85)), lens=(30, 32), fstop=8.0)
    # 11.66-12.82 "Just me and a flat ball." low, the ball barely bounces
    t0, t1 = 11.66, 12.82
    np_ = (100.0, 99.0)
    stage(t0, {"Narrator": (*np_, ZC, 180)}); set_face(N, F(t0), "Sad")
    dribble(b, "Narrator", t0, t1, (*np_, ZC), 180, period=0.5, low=True)
    shot(t0, t1, ((100.25, 97.1, 0.5), (100.05, 99.0, 0.72)), ((100.22, 97.35, 0.5), (100.05, 99.0, 0.72)), lens=(26, 27), fstop=2.8)
    # 12.82-13.62 "I missed the rim." (camera by the hoop looking back at him)
    t0, t1 = 12.82, 13.62
    sp = Vector((100.0, 101.5, ZC))
    stage(t0, {"Narrator": (*sp, 0)}); set_face(N, F(t0), "Nervous")
    pose(N, F(t0), SET_P); pose(N, F(12.98), SET_P); pose(N, F(13.04), SHOOT_P); pose(N, F(t1), mix(SHOOT_P, {"Head": (-4, 0, 0)}))
    set_face(N, F(13.3), "Aghast")
    ball_at(b, F(t0), sp + Vector((0, 0.25, 1.22))); ball_at(b, F(12.98), sp + Vector((0, 0.25, 1.25)))
    ball_arc(b, 13.04, 13.4, sp + Vector((0, 0.3, 1.62)), (100.05, 105.6, 0.32), 3.0)
    bounces(b, 13.4, (100.05, 105.6, 0.32), (0.05, 0.4), 0.32, n=2, h=0.35)
    shot(t0, t1, ((100.9, 106.6, 2.1), (100.0, 101.8, 1.25)), ((100.85, 106.4, 2.05), (100.0, 101.8, 1.25)), lens=(46, 48), fstop=4.0)
    # 13.62-14.36 "I missed the board." side wide: over the backboard and the fence
    t0, t1 = 13.62, 14.36
    stage(t0, {"Narrator": (*sp, 0)})
    pose(N, F(t0), SET_P); pose(N, F(13.72), SET_P); pose(N, F(13.78), SHOOT_P); pose(N, F(t1), SHOOT_P); set_face(N, F(t0), "Nervous")
    ball_at(b, F(t0), sp + Vector((0, 0.25, 1.25)))
    ball_arc(b, 13.78, 14.3, sp + Vector((0, 0.3, 1.62)), (99.4, 111.5, 2.0), 5.6)
    shot(t0, t1, ((98.5, 103.7, 1.15), (100.0, 101.5, 1.35)), ((98.45, 103.8, 1.15), (100.0, 102.2, 2.1)), lens=(34, 34), fstop=4.0)
    set_face(N, F(14.0), "Aghast")
    # 14.36-15.16 "I hit a pigeon."
    t0, t1 = 14.36, 15.16
    pg = ob("CT_Pigeon"); p0 = Vector(pg.location)
    key_obj(pg, F(t0), loc=tuple(p0), rot=(0, 0, D2R(185)))
    key_obj(pg, F(14.8), loc=tuple(p0), rot=(0, 0, D2R(185)))
    key_obj(pg, F(14.88), loc=tuple(p0 + Vector((0.1, 0.25, 0.25))), rot=(D2R(40), D2R(30), D2R(200)))
    key_obj(pg, F(t1) - 1, loc=tuple(p0 + Vector((0.4, 0.9, -1.6))), rot=(D2R(160), D2R(90), D2R(260)))
    ball_arc(b, t0, 14.8, sp + Vector((0, 0.3, 1.62)), p0 + Vector((0.0, -0.05, 0.12)), 5.2)
    ball_arc(b, 14.8, t1, p0 + Vector((0.0, -0.05, 0.12)), p0 + Vector((-0.9, -1.6, -1.8)), 4.6)
    shot(t0, t1, ((101.5, 105.2, 3.55), (99.5, 107.8, 4.1)), ((101.45, 105.35, 3.55), (99.5, 107.8, 4.1)), lens=(34, 35), fstop=4.0)
    shake(14.8, 15.0, amp=0.02, rot=0.5)
    key_obj(pg, F(16.0), loc=tuple(p0), rot=(0, 0, D2R(185)))      # back on its perch for later shots
    ball_off(b, 15.16)


def s_jaylen():
    N, A = rig("Narrator"), rig(J); b = ob("BALL")
    # 15.16-16.50 "Then one night, someone was" — he stops, notices someone
    t0, t1 = 15.16, 16.50
    state(t0, night=True, lamp=True)
    np_ = (99.0, 99.2)
    stage(t0, {"Narrator": (*np_, ZC, 205), J: (*FENCE, ZC, -90)})
    dribble(b, "Narrator", t0, 15.7, (*np_, ZC), 205)
    pose(N, F(15.78), HOLDB); hold(N, F(15.8), F(t1), mix(HOLDB, {"Head": (0, 0, 28)}), amp=0.3)
    ball_at(b, F(15.78), Vector((*np_, ZC)) + fwd(205) * 0.3 + Vector((0, 0, 0.62)))
    set_face(N, F(t0), "Sad"); set_face(N, F(15.9), "Nervous")
    key_obj(A, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-90))); pose(A, F(t0), LEAN); set_face(A, F(t0), "Smug")
    hat_on(J, 15.16, 17.95, "fence")
    shot(t0, t1, ((98.2, 96.8, 1.15), (99.0, 99.2, 0.95)), ((98.3, 97.1, 1.13), (99.0, 99.2, 0.95)), lens=(30, 31), fstop=2.8)
    # 16.50-17.12 "leaning on the fence."
    t0, t1 = 16.50, 17.12
    shot(t0, t1, ((95.4, 98.7, 1.25), (91.4, 99.5, 1.05)), ((94.6, 98.85, 1.24), (91.4, 99.5, 1.05)), lens=(32, 33), fstop=2.8)
    # 17.12-17.50 "Jaylen."
    t0, t1 = 17.12, 17.50
    set_face(A, F(t0), "Know It All Grin")
    shot(t0, t1, ((92.75, 99.42, 1.38), (91.45, 99.5, 1.34)), ((92.65, 99.43, 1.38), (91.45, 99.5, 1.34)), lens=(42, 43), fstop=2.0)
    # 17.50-18.66 "He'd skipped his own party." pulls the party hat off and flicks it away
    t0, t1 = 17.50, 18.66
    pose(A, F(t0), LEAN); pose(A, F(17.8), mix(LEAN, {"Upperarm.R": (165, 0, -10), "Lowerarm.R": (40, 0, 0)}))
    pose(A, F(17.95), mix(LEAN, {"Upperarm.R": (160, 0, -30), "Lowerarm.R": (30, 0, 0)}))
    pose(A, F(18.15), mix(LEAN, {"Upperarm.R": (60, 0, -60), "Lowerarm.R": (10, 0, 0)})); pose(A, F(18.4), LEAN)
    h = ob("HAT_J"); hk = Vector((*FENCE, ZC)) + Vector((0, 0, 1.62))
    key_vis(h, 1, False); key_vis(h, F(17.95), True); key_vis(h, F(19.0), False)
    for c in h.children: key_vis(c, 1, False); key_vis(c, F(17.95), True); key_vis(c, F(19.0), False)
    ball_arc(h, 17.95, 18.55, hk + Vector((0.3, 0.1, 0.1)), (93.4, 100.6, ZC + 0.12), 2.4)
    shot(t0, t1, ((94.0, 98.4, 1.2), (91.5, 99.6, 1.15)), ((93.8, 98.5, 1.2), (91.5, 99.6, 1.15)), lens=(30, 31), fstop=2.8)
    # 18.66-19.80 "He said one word." pushes off the fence, walks over
    t0, t1 = 18.66, 19.80
    stage(t0, {"Narrator": (96.6, 99.2, ZC, cheat((96.6, 99.2), (92, 99.4), 0, 0.35)), J: (*FENCE, ZC, -90)})
    key_obj(A, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-90))); pose(A, F(t0), LEAN)
    key_obj(A, F(18.9), loc=(91.6, 99.5, ZC), rot=(0, 0, D2R(-90)))
    walk(A, F(18.9), F(t1), (91.6, 99.5, ZC), (94.3, 99.35, ZC))
    set_face(A, F(t0), "Daring"); set_face(N, F(t0), "Nervous")
    hold(N, F(t0), F(t1), HOLDB, amp=0.3); ball_at(b, F(t0), Vector((96.6, 99.2, ZC)) + fwd(cheat((96.6, 99.2), (92, 99.4), 0, 0.35)) * 0.3 + Vector((0, 0, 0.62)))
    shot(t0, t1, ((96.0, 98.25, 1.25), (92.4, 99.6, 1.0)), ((95.9, 98.3, 1.24), (93.6, 99.45, 1.05)), lens=(34, 35), fstop=4.0)
    # 19.80-20.16 "Again."
    t0, t1 = 19.80, 20.16
    stage(t0, {J: (94.3, 99.35, ZC, -80)})
    pose(A, F(t0), {"Upperarm.R": (60, 0, 0)}); pose(A, F(19.9), POINT_UP); hold(A, F(19.92), F(t1), POINT_UP, amp=0.2)
    set_face(A, F(t0), "Daring")
    shot(t0, t1, ((96.66, 99.77, 1.38), (94.3, 99.35, 1.22)), ((96.5, 99.74, 1.37), (94.3, 99.35, 1.24)), lens=(40, 42), fstop=2.0)


def s_training():
    N, A = rig("Narrator"), rig(J); b = ob("BALL")
    sp = Vector((100.0, 101.5, ZC))
    # 20.16-20.96 "So I shot again." low angle from the hoop side; rims out
    t0, t1 = 20.16, 20.96
    state(t0, night=True, lamp=True)
    stage(t0, {"Narrator": (*sp, 0), J: (*FENCE, ZC, -90)})
    key_obj(A, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-90))); pose(A, F(t0), LEAN)
    pose(N, F(t0), SET_P); pose(N, F(20.36), SET_P); pose(N, F(20.42), SHOOT_P); pose(N, F(t1), SHOOT_P); set_face(N, F(t0), "Daring")
    rim = Vector((100.0, 107.55, 3.05))
    ball_at(b, F(t0), sp + Vector((0, 0.25, 1.25)))
    ball_arc(b, 20.42, 20.8, sp + Vector((0, 0.3, 1.62)), rim + Vector((0.2, -0.12, 0.08)), 4.4)
    ball_arc(b, 20.8, t1 + 0.2, rim + Vector((0.2, -0.12, 0.08)), rim + Vector((0.9, -1.0, -1.0)), 3.6)
    shot(t0, t1, ((102.1, 104.8, 0.9), (100.0, 101.8, 1.7)), ((102.0, 104.65, 0.9), (100.0, 101.8, 1.7)), lens=(24, 25), fstop=4.0)
    # 20.96-21.56 "And again."
    t0, t1 = 20.96, 21.56
    pose(N, F(t0), SET_P); pose(N, F(21.06), SET_P); pose(N, F(21.12), SHOOT_P); pose(N, F(t1), SHOOT_P)
    ball_at(b, F(t0), sp + Vector((0, 0.25, 1.25)))
    ball_arc(b, 21.12, 21.46, sp + Vector((0, 0.3, 1.62)), rim + Vector((-0.18, 0.05, 0.1)), 4.3)
    ball_arc(b, 21.46, t1 + 0.2, rim + Vector((-0.18, 0.05, 0.1)), rim + Vector((-1.1, -0.6, -0.9)), 3.5)
    shot(t0, t1, ((101.6, 108.4, 3.6), (100.1, 102.4, 1.2)), ((101.58, 108.3, 3.55), (100.1, 102.4, 1.2)), lens=(34, 35), fstop=5.6)
    ball_off(b, 21.56)
    # 21.56-23.24 "Every night after that, he came back." high wide: Jaylen at the fence, Max drilling
    t0, t1 = 21.56, 23.24
    np_ = (95.6, 98.4)
    stage(t0, {"Narrator": (*np_, ZC, -143), J: (*FENCE, ZC, -100)})
    key_obj(A, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-100))); pose(A, F(t0), LEAN); set_face(A, F(t0), "Daring")
    hold(A, F(t0) + 1, F(t1), LEAN, amp=0.3)
    dribble(b, "Narrator", t0, t1, (*np_, ZC), -143); set_face(N, F(t0), "Daring")
    shot(t0, t1, ((98.6, 96.2, 2.6), (92.5, 99.4, 0.8)), ((98.4, 96.35, 2.5), (92.5, 99.4, 0.8)), lens=(28, 29), fstop=8.0)
    ball_off(b, 23.24)
    # 23.24-23.90 "Run at five." dawn, jogging up the sidewalk toward us
    t0, t1 = 23.24, 23.90
    state(t0, night=False)
    stage(t0, {"Narrator": (-8.0, -27.4, ZW, -90), J: (-7.2, -28.2, ZW, -90)})
    walk(N, F(t0), F(t1), (-8.0, -27.4, ZW), (-4.6, -27.4, ZW), run=True); walk(A, F(t0), F(t1), (-7.2, -28.2, ZW), (-3.6, -28.2, ZW), run=True)
    set_face(N, F(t0), "Crying"); set_face(A, F(t0), "Daring")
    shot(t0, t1, ((0.4, -27.85, 1.1), (-6.0, -27.8, 0.95)), ((-0.1, -27.85, 1.1), (-5.0, -27.8, 0.95)), lens=(40, 42), fstop=2.8)
    # 23.90-24.74 "Dribble in the rain."
    t0, t1 = 23.90, 24.74
    state(t0, night=True, lamp=True, rain=True)
    np_ = (100.0, 99.0)
    stage(t0, {"Narrator": (*np_, ZC, 180), J: (*FENCE, ZC, -90)})
    key_obj(A, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-90))); pose(A, F(t0), LEAN)
    dribble(b, "Narrator", t0, t1, (*np_, ZC), 180, period=0.36); set_face(N, F(t0), "Daring")
    shot(t0, t1, ((100.5, 96.6, 1.05), (100.0, 99.0, 0.9)), ((100.45, 96.85, 1.04), (100.0, 99.0, 0.9)), lens=(28, 29), fstop=2.8)
    # 24.74-25.32 "Fall down." slips backwards
    t0, t1 = 24.74, 25.32
    key_obj(N, F(t0), loc=(*np_, ZC), rot=(0, 0, D2R(180)))
    key_obj(N, F(24.86), loc=(np_[0], np_[1] + 0.05, ZC), rot=(D2R(12), 0, D2R(180)))
    key_obj(N, F(25.06), loc=(np_[0], np_[1] + 0.1, ZC + 0.05), rot=(D2R(84), 0, D2R(180)))
    key_obj(N, F(t1) - 1, loc=(np_[0], np_[1] + 0.1, ZC + 0.05), rot=(D2R(84), 0, D2R(180)))
    pose(N, F(t0), DRIB_A); pose(N, F(24.9), {"Upperarm.R": (150, 0, -60), "Upperarm.L": (150, 0, 60), "Upperleg.R": (60, 0, 0), "Upperleg.L": (30, 0, 0)})
    pose(N, F(25.06), {"Upperarm.R": (100, 0, -70), "Upperarm.L": (100, 0, 70), "Upperleg.R": (30, 0, 0), "Head": (20, 0, 0)})
    set_face(N, F(24.86), "Absolutely Shocked")
    bounces(b, t0, Vector((*np_, ZC)) + Vector((-0.35, -0.3, 0.45)), (-0.5, -0.6), ZC + 0.12, n=3, h=0.4)
    shot(t0, t1, ((101.7, 97.4, 1.25), (100.0, 99.6, 0.5)), ((101.6, 97.5, 1.2), (100.0, 99.7, 0.45)), lens=(28, 29), fstop=2.8)
    # 25.32-25.90 "Get up."
    t0, t1 = 25.32, 25.90
    key_obj(N, F(t0), loc=(np_[0], np_[1] + 0.1, ZC + 0.05), rot=(D2R(84), 0, D2R(180)))
    key_obj(N, F(25.62), loc=(*np_, ZC), rot=(D2R(-6), 0, D2R(180))); key_obj(N, F(t1) - 1, loc=(*np_, ZC), rot=(0, 0, D2R(180)))
    pose(N, F(t0), {"Upperarm.R": (40, 0, -40), "Upperarm.L": (40, 0, 40), "Head": (10, 0, 0)})
    pose(N, F(25.62), {"Upperarm.R": (20, 0, -10), "Upperarm.L": (20, 0, 10), "Uppertorso": (12, 0, 0)}); pose(N, F(t1) - 1, PROUD)
    set_face(N, F(t0), "Mildly Irritated Face"); set_face(N, F(25.6), "Daring")
    ball_off(b, t0)
    shot(t0, t1, ((100.35, 97.1, 1.5), (100.0, 99.4, 0.55)), ((100.33, 97.0, 1.45), (100.0, 99.1, 0.85)), lens=(26, 27), fstop=2.8)
    # 25.90-26.42 "Again." Jaylen, in the rain, a nod
    t0, t1 = 25.90, 26.42
    stage(t0, {"Narrator": (*np_, ZC, 180), J: (*FENCE, ZC, -90)})
    key_obj(A, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-90)))
    pose(A, F(t0), LEAN); pose(A, F(26.1), mix(LEAN, {"Head": (18, 0, 0)})); pose(A, F(t1) - 1, LEAN)
    set_face(A, F(t0), "Daring")
    shot(t0, t1, ((93.05, 99.25, 1.4), (91.45, 99.5, 1.27)), ((92.95, 99.26, 1.4), (91.45, 99.5, 1.27)), lens=(34, 35), fstop=2.0)


CROWD_SEATS = [("Dad", 95.0, 1), ("Teacher", 97.6, 2), ("Grandma", 100.2, 0), ("Coach", 102.8, 2), ("Fire1", 105.2, 1),
               ("Fire2", 93.6, 3), ("Robber", 99.0, 3), ("Brother", 104.0, 0)]
FIVE = {"Bully": (100.0, 100.6), "Kid3": (98.7, 101.4), "Kid2": (101.3, 101.4), "Cashier": (98.2, 103.0), "Sister": (101.8, 102.8)}


def crowd_places():
    pl = {}
    for n, x, tier in CROWD_SEATS:
        y = 89.6 - tier * 1.05 - 0.5
        pl[n] = seat(n, x, y, 0)
    return pl


def crowd_cheer(t0, t1, faces=("Super Happy Joy", "Joyous Surprise", "Laughing Fun Face"), calm=False):
    for i, (n, x, tier) in enumerate(CROWD_SEATS):
        a = rig(n)
        if calm:
            pose(a, F(t0), SIT_P); pose(a, F(t1), SIT_P)
        else:
            gest(a, F(t0), F(t1), [mix(SIT_P, c) for c in CHEER[i % 2:] + CHEER[:i % 2]], every=5 + i % 3)
        set_face(a, F(t0), faces[i % len(faces)])


def s_game():
    N, A, Bc = rig("Narrator"), rig(J), rig("Bully"); b = ob("BALL")
    # 26.42-28.28 "One month later, the whole town came to watch."
    t0, t1 = 26.42, 28.28
    state(t0, night=False, lamp=True)
    cp = crowd_places()
    stage(t0, cp); crowd_cheer(t0, t1)
    shot(t0, t1, ((100.2, 93.0, 1.75), (100.1, 87.4, 1.55)), ((100.2, 93.5, 1.7), (100.1, 87.4, 1.55)), lens=(36, 38), fstop=8.0)
    # 28.28-28.90 "Me and Jaylen" — our two faces, from their side
    t0, t1 = 28.28, 28.90
    us = {"Narrator": (99.45, 97.6, ZC, 4), J: (100.6, 97.7, ZC, -6)}
    five = {n: (x, y, ZC, 180) for n, (x, y) in FIVE.items()}
    stage(t0, dict(cp, **us, **five)); crowd_cheer(t0, 29.56, calm=True)
    set_face(N, F(t0), "Daring"); set_face(A, F(t0), "Smug")
    hold(N, F(t0), F(29.56), HOLDB, amp=0.3); hold(A, F(t0), F(29.56), CROSS2, amp=0.3)
    ball_at(b, F(t0), Vector((99.45, 97.6, ZC)) + fwd(4) * 0.3 + Vector((0, 0, 0.62)))
    for n in FIVE: hold(rig(n), F(t0), F(29.56), CROSS2, amp=0.3); set_face(rig(n), F(t0), "Meanie" if n == "Bully" else "Skeptic")
    shot(t0, t1, ((100.0, 100.3, 1.25), (100.05, 97.65, 1.05)), ((100.0, 100.05, 1.24), (100.05, 97.65, 1.05)), lens=(28, 29), fstop=2.8)
    # 28.90-29.56 "against their best five."
    t0, t1 = 28.90, 29.56
    shot(t0, t1, ((100.0, 98.3, 1.4), (100.0, 101.8, 1.05)), ((100.0, 98.55, 1.38), (100.0, 101.8, 1.05)), lens=(24, 25), fstop=4.0)
    # 29.56-30.84 "Their captain laughed at me."
    t0, t1 = 29.56, 30.84
    gest(Bc, F(t0), F(t1), [LAUGH, mix(LAUGH, {"Uppertorso": (20, 0, 0), "Head": (-20, 0, 0)})], every=4)
    set_face(Bc, F(t0), "Laughing Fun Face")
    for n in FIVE:
        if n != "Bully": gest(rig(n), F(t0), F(t1), [LAUGH, CROSS2], every=6); set_face(rig(n), F(t0), "Laughing Fun Face")
    shot(t0, t1, ((100.15, 99.05, 1.5), (100.0, 100.6, 1.32)), ((100.12, 99.25, 1.49), (100.0, 100.6, 1.32)), lens=(32, 33), fstop=2.8)
    # 30.84-31.82 "Then I crossed him so hard" low side angle: crossover, he lunges and drops
    t0, t1 = 30.84, 31.82
    np_ = Vector((100.0, 99.3, ZC)); bp = (100.0, 100.4)
    stage(t0, dict(cp, **{"Narrator": (*np_, 0), "Bully": (*bp, ZC, 180)}, **{n: (x, y, ZC, 180) for n, (x, y) in FIVE.items() if n != "Bully"}, **{J: (101.6, 98.6, ZC, -20)}))
    set_face(N, F(t0), "Daring"); set_face(Bc, F(t0), "Meanie")
    s_ = 0.95; R_ = rgt(0) * 0.37; Fw = fwd(0) * 0.3
    seq = [(30.84, R_, 0.55), (30.98, R_, 0.32), (31.1, R_ * 0.2, 0.55), (31.2, -R_, 0.32), (31.32, -R_, 0.55), (31.44, R_ * 0.6, 0.32), (31.56, R_, 0.55)]
    for tt, side, z in seq:
        key_obj(b, F(tt), loc=tuple(np_ + side + Fw + Vector((0, 0, z))))
    pose(N, F(30.84), DRIB_A); pose(N, F(31.1), mix(DRIB_A, {"Uppertorso": (14, 0, -14)})); pose(N, F(31.25), mix(DRIB_B, {"Uppertorso": (14, 0, 16), "Upperarm.L": (32, 0, 6), "Lowerarm.L": (40, 0, 0)}))
    pose(N, F(31.44), mix(DRIB_A, {"Uppertorso": (16, 0, -10)})); pose(N, F(t1), DRIB_A)
    key_obj(N, F(31.4), loc=tuple(np_), rot=(0, 0, 0)); key_obj(N, F(t1) - 1, loc=tuple(np_ + Vector((0.5, 0.9, 0))), rot=(0, 0, D2R(-10)))
    pose(Bc, F(t0), {"Upperarm.R": (40, 0, -40), "Upperarm.L": (40, 0, 40), "Upperleg.R": (30, 0, 0), "Lowerleg.R": (-40, 0, 0), "Upperleg.L": (30, 0, 0), "Lowerleg.L": (-40, 0, 0), "Uppertorso": (14, 0, 0)})
    key_obj(Bc, F(31.18), loc=(*bp, ZC), rot=(0, 0, D2R(180)))
    key_obj(Bc, F(31.32), loc=(bp[0] + 0.35, bp[1] - 0.05, ZC), rot=(0, D2R(-14), D2R(200)))
    pose(Bc, F(31.32), {"Upperarm.R": (90, 0, -50), "Upperarm.L": (60, 0, 50), "Upperleg.R": (50, 0, 0), "Upperleg.L": (10, 0, 0), "Uppertorso": (10, 0, -10)})
    bz = ZC - 0.403 * CAST["Bully"]["scale"] + 0.012
    key_obj(Bc, F(31.52), loc=(bp[0] + 0.3, bp[1], bz), rot=(0, 0, D2R(170)))
    pose(Bc, F(31.52), mix(SIT_P, {"Upperarm.R": (-40, 0, -20), "Upperarm.L": (-40, 0, 20), "Head": (-10, 0, 0)}))
    set_face(Bc, F(31.4), "Absolutely Shocked")
    shot(t0, t1, ((102.7, 99.6, 0.6), (100.1, 99.9, 0.7)), ((102.6, 99.75, 0.6), (100.1, 99.9, 0.7)), lens=(26, 27), fstop=2.8)
    shake(31.5, 31.7, amp=0.02, rot=0.4)
    # 31.82-32.48 "he sat down." Bully on the floor, the bleachers erupt behind him
    t0, t1 = 31.82, 32.48
    key_obj(Bc, F(t0), loc=(bp[0] + 0.3, bp[1], bz), rot=(0, 0, D2R(10)))
    pose(Bc, F(t0), mix(SIT_P, {"Upperarm.R": (-40, 0, -20), "Upperarm.L": (-40, 0, 20), "Head": (-6, 0, 0)}))
    set_face(Bc, F(t0), "Embarrassed")
    key_obj(N, F(t0), loc=(99.45, 99.2, ZC), rot=(0, 0, D2R(-10))); pose(N, F(t0), CROSS2); hold(N, F(t0) + 1, F(t1), CROSS2, amp=0.3); set_face(N, F(t0), "Smug")
    crowd_cheer(t0, t1, faces=("Absolutely Shocked", "Super Happy Joy", "Aghast"))
    ball_off(b, t0)
    shot(t0, t1, ((100.55, 102.9, 1.35), (100.0, 99.5, 0.6)), ((100.5, 102.7, 1.32), (100.0, 99.5, 0.62)), lens=(30, 31), fstop=4.0)
    # 32.48-33.28 "We won by thirty." high five under the scoreboard
    t0, t1 = 32.48, 33.28
    stage(t0, {"Narrator": (99.4, 104.0, ZC, 150), J: (100.5, 104.1, ZC, 210)})
    for a in (N, A):
        pose(a, F(t0), {"Upperarm.R": (120, 0, -10), "Lowerarm.R": (30, 0, 0)}); pose(a, F(32.7), {"Upperarm.R": (170, 0, 20), "Lowerarm.R": (5, 0, 0), "Head": (-10, 0, 0)})
        pose(a, F(t1), {"Upperarm.R": (165, 0, 10), "Upperarm.L": (160, 0, 20), "Head": (-12, 0, 0)})
        set_face(a, F(t0), "Super Happy Joy")
    shot(t0, t1, ((100.4, 100.6, 0.6), (98.7, 106.5, 2.2)), ((100.38, 100.85, 0.6), (98.7, 106.5, 2.3)), lens=(26, 27), fstop=5.6)


def s_list():
    N, A = rig("Narrator"), rig(J)
    # 33.28-34.26 "That night, I finally..." walks up the lawn, the party cheers him in
    t0, t1 = 33.28, 34.26
    state(t0, night=True, party=True)
    flank = {"Kid2": (-3.8, -22.0, ZL, -110), "Kid3": (0.0, -21.6, ZL, 110), "Sister": (-4.0, -20.6, ZL, -120), "Cashier": (0.3, -20.2, ZL, 120),
             "Bully": (-3.6, -19.2, ZL, -130)}
    stage(t0, dict(flank, **{"Narrator": (-2.0, -24.6, 0.295, 0)}))
    walk(N, F(t0), F(t1), (-2.0, -24.6, 0.295), (-2.0, -22.4, 0.295)); set_face(N, F(t0), "Awkward Grin")
    for i, n in enumerate(flank): gest(rig(n), F(t0), F(t1), CHEER, every=5 + i % 2); set_face(rig(n), F(t0), "Super Happy Joy")
    shot(t0, t1, ((-1.85, -19.2, 1.3), (-2.0, -23.2, 0.95)), ((-1.85, -19.5, 1.28), (-2.0, -22.8, 0.95)), lens=(36, 38), fstop=4.0)
    # 34.26-35.26 "...saw the party list." at the pizza table, picks it up
    t0, t1 = 34.26, 35.26
    stage(t0, {"Narrator": (-9.2, -22.0, ZL, 0)})
    pose(N, F(t0), REST); pose(N, F(34.55), {"Upperarm.R": (50, 0, 0), "Uppertorso": (20, 0, 0), "Head": (20, 0, 0)})
    pose(N, F(34.8), {"Upperarm.R": (80, 0, 10), "Lowerarm.R": (50, 0, 0), "Head": (16, 0, 0)}); hold(N, F(34.85), F(t1), {"Upperarm.R": (80, 0, 10), "Lowerarm.R": (50, 0, 0), "Head": (18, 0, 0)}, amp=0.2)
    set_face(N, F(t0), "Skeptic"); set_face(N, F(34.95), "Disbelief")
    lst = ob("PT_List"); l0 = Vector(lst.location)
    key_obj(lst, 1, loc=tuple(l0), rot=(0, 0, D2R(12)))
    key_obj(lst, F(34.6), loc=tuple(l0), rot=(0, 0, D2R(12)))
    key_obj(lst, F(34.85), loc=(-9.05, -21.62, 0.98), rot=(D2R(55), 0, D2R(180)))
    key_obj(lst, F(t1), loc=(-9.05, -21.64, 0.99), rot=(D2R(55), 0, D2R(180)))
    key_obj(lst, F(40.0), loc=tuple(l0), rot=(0, 0, D2R(12)))
    shot(t0, t1, ((-9.35, -19.1, 1.55), (-9.2, -21.6, 1.0)), ((-9.33, -19.3, 1.53), (-9.2, -21.6, 1.0)), lens=(28, 29), fstop=2.8)
    # 35.26-36.68 "My name was on every single one." insert pan across three lists
    t0, t1 = 35.26, 36.68
    shot(t0, t1, ((699.62, -0.12, 1.66), (699.62, 0.0, 1.0)), ((700.4, -0.12, 1.66), (700.4, 0.0, 1.0)), lens=(36, 36), fstop=8.0)
    # 36.68-37.24 "Crossed out." the scribble on the pizza list
    t0, t1 = 36.68, 37.24
    a = D2R(-4); lx, ly = (130 / 600 - 0.5) * 0.6, (0.5 - (215 + 78 + 40) / 820) * 0.82
    wx, wy = 700.0 + lx * math.cos(a) - ly * math.sin(a), -0.03 + lx * math.sin(a) + ly * math.cos(a)
    shot(t0, t1, ((wx + 0.02, wy - 0.06, 1.42), (wx + 0.02, wy, 1.0)), ((wx + 0.02, wy - 0.05, 1.36), (wx + 0.02, wy, 1.0)), lens=(36, 38), fstop=8.0)
    # 37.24-37.90 "In Jaylen's handwriting." the "- J" signature
    t0, t1 = 37.24, 37.90
    a = D2R(-12); lx, ly = (470 / 600 - 0.5) * 0.6, (0.5 - 775 / 820) * 0.82
    wx, wy = 700.38 + lx * math.cos(a) - ly * math.sin(a), 0.06 + lx * math.sin(a) + ly * math.cos(a)
    shot(t0, t1, ((wx, wy - 0.06, 1.38), (wx, wy, 1.0)), ((wx, wy - 0.05, 1.32), (wx, wy, 1.0)), lens=(36, 38), fstop=8.0)
    # 37.90-38.28 Max looks up from the list
    t0, t1 = 37.90, 38.28
    stage(t0, {"Narrator": (-9.2, -22.0, ZL, 20)})
    pose(N, F(t0), {"Upperarm.R": (80, 0, 10), "Lowerarm.R": (50, 0, 0), "Head": (6, 0, 0)}); pose(N, F(t1), {"Upperarm.R": (70, 0, 10), "Lowerarm.R": (50, 0, 0), "Head": (-4, 0, 0)})
    key_obj(lst, F(t0), loc=(-9.1, -21.65, 0.98), rot=(D2R(55), 0, D2R(200)))
    set_face(N, F(t0), "Aghast")
    shot(t0, t1, ((-9.66, -20.62, 1.3), (-9.2, -22.0, 1.08)), ((-9.64, -20.7, 1.3), (-9.2, -22.0, 1.08)), lens=(32, 33), fstop=2.0)
    # 38.28-39.16 "He just shrugged."
    t0, t1 = 38.28, 39.16
    jp = (-3.6, -17.4)
    stage(t0, {J: (*jp, ZL, 200)})
    pose(A, F(t0), REST); pose(A, F(38.5), SHRUG); hold(A, F(38.55), F(t1), SHRUG, amp=0.3)
    set_face(A, F(t0), "Smug")
    shot(t0, t1, ((-2.95, -19.6, 1.35), (-3.6, -17.4, 1.2)), ((-3.0, -19.4, 1.34), (-3.6, -17.4, 1.2)), lens=(32, 33), fstop=2.8)
    # 39.16-40.18 "Losers practice."
    t0, t1 = 39.16, 40.18
    pose(A, F(t0), REST); pose(A, F(t1), {"Head": (0, 6, 0)})
    set_face(A, F(t0), "Smug"); set_face(A, F(39.7), "Sly Guy Face")
    shot(t0, t1, ((-3.12, -18.78, 1.42), (-3.6, -17.4, 1.3)), ((-3.16, -18.68, 1.42), (-3.6, -17.4, 1.3)), lens=(36, 38), fstop=2.0)


def s_end():
    N, Br = rig("Narrator"), rig("Brother"); b2 = ob("BALL2")
    # 40.18-41.38 "Now I get invited everywhere." Max's POV from the porch: kids waving invites up at him
    t0, t1 = 40.18, 41.38
    state(t0, night=False)
    kids = {"Kid2": (-3.2, -17.2, ZL, -10), "Kid3": (-1.0, -17.4, ZL, 10), "Sister": (-2.1, -18.2, 0.295, 0), "Cashier": (-4.2, -18.4, ZL, -20),
            "Bully": (0.1, -18.6, ZL, 20), J: (-5.4, -17.6, ZL, -30)}
    stage(t0, kids)
    for i, n in enumerate(kids):
        a = rig(n); gest(a, F(t0), F(t1), [{"Upperarm.R": (150, 0, -10), "Lowerarm.R": (10, 0, 0), "Head": (-24, 0, 0)},
                                           {"Upperarm.R": (170, 0, -25), "Lowerarm.R": (20, 0, 0), "Head": (-28, 0, 0)}], every=5 + i % 3)
        set_face(a, F(t0), ["Super Happy Joy", "Joyous Surprise", "Cheerful Grin"][i % 3])
        hand_card(n, t0, t1, "end" + n)
    for o in bpy.data.collections["INVITES"].objects:
        key_vis(o, 1, False); key_vis(o, F(t0), True); key_vis(o, F(42.02), False)
    shot(t0, t1, ((-2.1, -14.3, 2.35), (-2.2, -18.0, 0.85)), ((-2.1, -14.45, 2.3), (-2.2, -18.0, 0.85)), lens=(24, 25), fstop=5.6)
    # 41.38-42.02 "I don't go." walks down the path past them with the ball
    t0, t1 = 41.38, 42.02
    side = {"Kid2": (-3.7, -19.4, ZL, 60), "Kid3": (-0.3, -19.6, ZL, -60), "Bully": (0.1, -18.2, ZL, -70), "Cashier": (-4.1, -18.0, ZL, 70)}
    stage(t0, dict(side, **{"Narrator": (-2.0, -16.4, 0.295, 180)}))
    walk(N, F(t0), F(t1), (-2.0, -16.4, 0.295), (-2.0, -18.9, 0.295)); set_face(N, F(t0), "Daring")
    carry_ball("Narrator", t0, t1, "end")
    for n in side:
        a = rig(n); pose(a, F(t0), {"Upperarm.R": (120, 0, -10)}); pose(a, F(t1), {"Upperarm.R": (40, 0, 0), "Head": (10, 0, 0)}); set_face(a, F(t0), "Sad")
    shot(t0, t1, ((-1.9, -22.7, 1.1), (-2.0, -17.6, 0.95)), ((-1.9, -22.5, 1.1), (-2.0, -18.6, 0.95)), lens=(40, 42), fstop=4.0)
    # 42.02-43.02 "There's a new kid at the court." night, alone, an airball
    t0, t1 = 42.02, 43.02
    state(t0, night=True, lamp=True)
    bp = Vector((100.0, 101.8, ZC))
    stage(t0, {"Brother": (*bp, 0)}); set_face(Br, F(t0), "Nervous"); set_face(Br, F(42.75), "Sad")
    pose(Br, F(t0), SET_P); pose(Br, F(42.3), SET_P); pose(Br, F(42.36), SHOOT_P); pose(Br, F(t1), mix(SHOOT_P, {"Head": (6, 0, 0)}))
    ball_at(b2, F(t0), bp + Vector((0, 0.3, 0.7)))
    ball_arc(b2, 42.36, 42.78, bp + Vector((0, 0.25, 1.3)), (100.1, 105.4, 0.32), 2.7)
    bounces(b2, 42.78, (100.1, 105.4, 0.32), (0.1, 0.4), 0.32, n=2, h=0.3)
    shot(t0, t1, ((101.9, 104.7, 2.3), (100.0, 102.0, 1.1)), ((101.85, 104.55, 2.25), (100.0, 102.0, 1.15)), lens=(36, 37), fstop=4.0)
    # 43.02-43.70 "And I've already crossed him out." the pen strikes "Theo"
    t0, t1 = 43.02, 43.70
    cr = ob("IL_Cross"); hd = ob("IL_Hand"); c0 = Vector(cr.location)
    key_obj(cr, 1, scale=(0.001, 1, 1)); key_obj(cr, F(43.14), scale=(0.001, 1, 1)); key_obj(cr, F(43.46), scale=(1, 1, 1))
    linear(cr, F(43.14), F(43.46))
    key_obj(hd, F(t0), loc=tuple(c0 + Vector((-0.02, -0.04, 0.06))))
    key_obj(hd, F(43.14), loc=tuple(c0 + Vector((0.0, 0.0, 0.002))))
    key_obj(hd, F(43.46), loc=tuple(c0 + Vector((0.19, 0.005, 0.002))))
    key_obj(hd, F(t1), loc=tuple(c0 + Vector((0.24, -0.04, 0.07))))
    nx = 703.0
    shot(t0, t1, ((nx - 0.02, -0.08, 1.5), (nx - 0.04, 0.0, 1.0)), ((nx - 0.03, -0.06, 1.44), (nx - 0.05, 0.0, 1.0)), lens=(36, 37), fstop=8.0)
    # 43.70-END Max leaning on the fence where Jaylen stood; the new kid misses in the background
    t0, t1 = 43.70, END_T
    stage(t0, {"Narrator": (*FENCE, ZC, -90), "Brother": (92.3, 102.1, ZC, 205)})
    key_obj(N, F(t0), loc=(*FENCE, ZC), rot=(D2R(-7), 0, D2R(-90))); pose(N, F(t0), LEAN); hold(N, F(t0) + 1, F(t1), LEAN, amp=0.25)
    set_face(N, F(t0), "Smug"); set_face(N, F(44.5), "Sly Guy Face")
    dribble(b2, "Brother", t0, t1, (92.3, 102.1, ZC), 205, period=0.46); set_face(Br, F(t0), "Nervous")
    shot(t0, t1, ((94.7, 96.9, 1.35), (92.22, 100.03, 1.0)), ((94.52, 97.1, 1.34), (92.15, 100.1, 1.0)), lens=(26, 27), fstop=4.0)


# ====================================================================== build
def court_init():
    f = 1
    for n in ("BALL", "BALL2"): key_obj(ob(n), f, loc=(0, 900, -50), rot=(0, 0, 0), scale=(1, 1, 1))
    h = ob("HAT_J"); key_obj(h, f, loc=(0, 900, -50)); key_vis(h, f, False)
    for c in h.children: key_vis(c, f, False)
    pg = ob("CT_Pigeon"); key_obj(pg, f, loc=tuple(pg.location), rot=(0, 0, D2R(185)))
    key_obj(ob("IL_Cross"), f, scale=(1, 1, 1))
    for o in bpy.data.collections["INVITES"].objects: key_vis(o, f, False)
    key_vis(ob("RAIN_Drops"), f, False)
    rr = ob("RAIN_ROOT"); key_obj(rr, 1, loc=(0, 0, 0)); key_obj(rr, 9, loc=(0, 0, -10.0))
    for fc in fcurves(rr):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    for i in range(6): key_vis(ob(f"IC_Card{i}"), f, False)
    ft = ob("FT_ROOT"); key_obj(ft, f, loc=(0, 900, -80))
    for n in ("CT_ScBox", "CT_Score", "CT_ScP93.2", "CT_ScP96.8"):
        key_vis(ob(n), f, False); key_vis(ob(n), F(26.42), True); key_vis(ob(n), F(33.28), False)
    if not bpy.data.objects.get("CT_Fill2"):
        ld = bpy.data.lights.new("CT_Fill2", "AREA"); ld.size = 6.0; ld.color = (0.75, 0.82, 1.0)
        lo = bpy.data.objects.new("CT_Fill2", ld); bpy.context.scene.collection.objects.link(lo)
        lo.location = (100.0, 108.5, 6.5); lo.rotation_euler = (D2R(-50), 0, 0)
    L = ob("CT_Fill2").data; L.energy = 0.0; L.keyframe_insert("energy", frame=f)


def build_court():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for o in list(bpy.data.objects):
        if o.name.startswith(("BALL", "HAT", "ICX_", "IC_", "CT_Pigeon", "IL_", "PT_List", "PI_", "RAIN", "HATX_", "BALLX_")) and o.animation_data:
            o.animation_data_clear()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); court_init()
    s_open(); s_parties(); s_invites(); s_court_alone(); s_jaylen(); s_training(); s_game(); s_list(); s_end()
    finalize_cuts(); const_lights()
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
