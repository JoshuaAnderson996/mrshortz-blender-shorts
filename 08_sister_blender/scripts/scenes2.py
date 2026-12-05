"""
scenes2.py — v6 staging/camera for every shot. exec order: sister_chars, anim_core, autocam2, scenes (helpers), scenes2.
build_all2() -> rebuilds the whole timeline. Positions come from floor occupancy maps of each set.
Rules: characters are cheated toward the lens (3/4), cameras framed by autocam2.shot2 (body fill, no clutter, no hidden
body points), sitting uses the real seat height under the character.
"""
import bpy, math, random
from mathutils import Vector

REPORT = []

# ---------------------------------------------------------------- poses v2 (calibrated on the blocky rig)
REST2 = {"Upperarm.R": (0, 0, -4), "Upperarm.L": (0, 0, 4)}
PROUD = {"Upperarm.R": (-8, 0, -16), "Upperarm.L": (-8, 0, 16), "Uppertorso": (-6, 0, 0), "Head": (-8, 0, 0)}
CROSS2 = {"Upperarm.R": (18, 0, 26), "Lowerarm.R": (95, 0, 0), "Upperarm.L": (18, 0, -26), "Lowerarm.L": (95, 0, 0), "Head": (-4, 0, 0)}
POINT2 = {"Upperarm.R": (90, 0, 4), "Lowerarm.R": (0, 0, 0), "Uppertorso": (0, 0, 10), "Upperarm.L": (-10, 0, 10)}
SHOCK2 = {"Upperarm.R": (35, 0, -38), "Lowerarm.R": (70, 0, 0), "Upperarm.L": (35, 0, 38), "Lowerarm.L": (70, 0, 0), "Uppertorso": (-10, 0, 0), "Head": (-8, 0, 0)}
CRY2 = {"Upperarm.R": (60, 0, 22), "Lowerarm.R": (115, 0, 0), "Upperarm.L": (60, 0, -22), "Lowerarm.L": (115, 0, 0), "Head": (16, 0, 0), "Uppertorso": (12, 0, 0)}
SIT2 = {"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0), "Upperleg.L": (90, 0, 0), "Lowerleg.L": (-90, 0, 0)}
WAVE_A = {"Upperarm.R": (160, 0, -30), "Lowerarm.R": (20, 0, 0)}
WAVE_B = {"Upperarm.R": (160, 0, -10), "Lowerarm.R": (40, 0, 0)}

THIGH = 0.355 / 0.88   # thigh-bottom height above rig origin per unit of character scale (Kid2 scale 0.88)


def yaw_to2(a, b):
    return math.degrees(math.atan2(-(b[0] - a[0]), b[1] - a[1]))


def ang_lerp(a, b, k):
    d = (b - a + 180) % 360 - 180
    return a + d * k


def cheat(src, dst, az, k=0.45):
    """face partner `dst` but turned k of the way toward the camera side `az`."""
    return ang_lerp(yaw_to2(src, dst), az + 180, k)


def seat_z(n, x, y, top=1.3):
    """rig z so this character's thighs rest on the surface under (x, y)."""
    sc = bpy.context.scene; dg = bpy.context.evaluated_depsgraph_get()
    skip = set()
    for c in bpy.data.collections:
        if c.name.startswith("CHR_"): skip |= set(o.name for o in c.objects)
    o = Vector((x, y, top)); d = Vector((0, 0, -1)); z = 0.45
    for _ in range(8):
        hit, loc, nrm, idx, ob, m = sc.ray_cast(dg, o, d, distance=top + 1)
        if not hit: break
        if ob.name in skip or ob.hide_render or ob.name.startswith(("FX_", "TIMER_", "PR_")): o = loc + d * 0.01; continue
        z = loc.z; break
    return z - THIGH * CAST[n]["scale"] + 0.012


def burst2(t, loc):
    r = bpy.data.objects["FX_RING"]; f = F(t)
    r.rotation_euler = (0, 0, 0)
    key_vis(r, f, True); key_obj(r, f, loc=(loc[0], loc[1], loc[2] + 0.03), scale=(0.3, 0.3, 0.3))
    key_obj(r, f + 8, loc=(loc[0], loc[1], loc[2] + 0.03), scale=(1.7, 1.7, 1.7)); key_vis(r, f + 9, False)


def bigger_timer():
    for i in range(11):
        o = bpy.data.objects.get(f"TIMER_{i}")
        if o: o.data.size = 0.34; o.location = (0, 2.4, 0)


def gest(a, f0, f1, poses, every=7, hip=0.0):
    """cycle through a list of poses (lively acting)."""
    f = f0; i = 0
    while f < f1:
        pose(a, f, poses[i % len(poses)], hip=(0, 0, hip if i % 2 else 0))
        f += every; i += 1
    pose(a, f1, poses[i % len(poses)])


# ==================================================================== SCENES v2
Z_L = 0.29


def v_intro():
    AZ = 6
    t0, t1 = 0.0, 1.80
    sp, np_ = (-2.0, -18.6), (-2.9, -18.25)
    stage(t0, {"Sister": (*sp, Z_L, AZ + 180 - 10), "Narrator": (*np_, Z_L, cheat(np_, sp, AZ, 0.55))})
    S, N = rig("Sister"), rig("Narrator")
    set_face(S, F(t0), "Smug"); set_face(N, F(t0), "Default Roblox Face")
    hold(S, F(t0), F(t1), PROUD, amp=1.0); hold(N, F(t0), F(t1), CROSS2, amp=0.7)
    shot2(t0, t1, ["Sister", "Narrator"], az=AZ, el=3, lens=32, fill=0.62, push=0.86, roll=(-3, -1), report=REPORT)
    t0, t1 = 1.80, 2.75
    stage(t0, {"Sister": (*sp, Z_L, AZ + 180), "Narrator": (*np_, Z_L, cheat(np_, sp, AZ, 0.3))})
    set_face(S, F(t0), "Mischievous")
    pose(S, F(t0), PROUD); pose(S, F(1.95), POINT2); hold(S, F(2.0), F(t1), POINT2, amp=0.4)
    idle(N, F(t0), F(t1), CROSS2)
    shot2(t0, t1, ["Sister"], az=AZ, el=2, lens=35, fill=0.66, push=0.9, snap=(1.92, "Sister", 0.9), report=REPORT)
    t0, t1 = 2.75, 5.20
    AZ = -8
    sp2, np2 = (-1.85, -18.75), (-2.85, -18.35)
    stage(t0, {"Sister": (*sp2, Z_L, cheat(sp2, np2, AZ, 0.5)), "Narrator": (*np2, Z_L, cheat(np2, sp2, AZ, 0.5))})
    set_face(N, F(t0), "Awkward Grin"); set_face(N, F(3.6), "Aghast"); set_face(N, F(4.4), "Disbelief")
    set_face(S, F(t0), "Know It All Grin"); set_face(S, F(3.6), "Daring")
    pose(S, F(t0), POINT2); pose(S, F(3.2), POINT2)
    burst2(2.95, (sp2[0], sp2[1], Z_L)); timer(2.95, 5.2)
    for i, t in enumerate((3.35, 3.7, 4.05, 4.4, 4.75, 5.1)):
        pose(S, F(t), mix(POINT_UP, {"Uppertorso": (0, 0, 6 if i % 2 else -6), "Head": (-12, 0, 4 if i % 2 else -4)}), hip=(0, 0, 0.12 if i % 2 else 0))
    hold(N, F(t0), F(3.5), HOLD, amp=0.8); pose(N, F(3.6), SHOCK2); hold(N, F(3.7), F(t1), SHOCK2, amp=1.2)
    show_prop("PR_Ball", t0, 3.35, parent="Narrator", bone="Hand.R", offset=(0, 0.25, 0))
    b2 = show_prop("PR_Ball", 3.35, t1, parent="Sister", bone="Hand.R", offset=(0, 0.45, 0), copy_name="PR_Ball_S")
    for i in range(0, int((t1 - 3.35) * FPS), 2):
        b2.rotation_euler = (0, 0, i * 0.9); b2.keyframe_insert("rotation_euler", frame=F(3.35) + i)
    shot2(t0, t1, ["Sister", "Narrator"], az=AZ, el=4, lens=32, fill=0.6, push=0.88, roll=(3, 5), snap=(3.6, "Narrator", 0.85), report=REPORT)


def v_dad():
    AZ = -150                       # camera NNW in the open part of the kitchen
    sink = (101.0, -0.85)
    t0, t1 = 5.20, 6.55
    sp = (100.15, -0.35)
    stage(t0, {"Dad": (sink[0] + 0.05, sink[1] + 0.1, 0.0, AZ + 180), "Sister": (*sp, 0.0, cheat(sp, sink, AZ, 0.35))})
    D, S = rig("Dad"), rig("Sister")
    set_face(D, F(t0), "Aghast"); set_face(S, F(t0), "Smug")
    gest(D, F(t0), F(t1), [mix(PANIC, {"Head": (0, 0, 22)}), mix(PANIC, {"Head": (0, 0, -22), "Uppertorso": (0, 0, 10)})], every=6, hip=0.08)
    pose(S, F(t0), PROUD); pose(S, F(5.5), POINT2); hold(S, F(5.55), F(t1), POINT2, amp=0.3)
    burst2(5.55, (sp[0], sp[1], 0.0)); timer(5.55, 7.45)
    jet = water_stream("FX_SinkJet", (101.5, -0.87, 1.25), length=0.7, radius=0.035, tilt=(0, -35, 0))
    key_vis(jet, 1, False); key_vis(jet, F(t0), True); key_vis(jet, F(6.95), False)
    for i in range(0, 42, 2):
        jet.scale = (1, 1, 1 + 0.25 * math.sin(i)); jet.keyframe_insert("scale", frame=F(t0) + i)
    shot2(t0, t1, ["Dad", "Sister"], az=AZ, el=8, lens=24, fill=0.55, az_range=35, push=0.9, roll=(-3, -3), report=REPORT)
    t0, t1 = 6.55, 7.40
    dp = (100.25, 0.35)
    stage(t0, {"Sister": (100.5, -1.12, 0.0, AZ + 180 + 10), "Dad": (*dp, 0.0, cheat(dp, sink, AZ, 0.4))})
    set_face(S, F(t0), "Daring"); set_face(S, F(7.0), "Know It All Grin"); set_face(D, F(t0), "Aghast")
    for i, t in enumerate([6.55, 6.65, 6.75, 6.85, 6.95]):
        pose(S, F(t), {"Upperarm.R": (55 + (15 if i % 2 else -5), 0, 25), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (55 + (-5 if i % 2 else 15), 0, -25), "Lowerarm.L": (30, 0, 0), "Uppertorso": (10, 0, 0)})
    pose(S, F(7.05), {"Upperarm.R": (150, 0, -20), "Head": (-8, 0, 0)}); hold(S, F(7.1), F(t1), {"Upperarm.R": (150, 0, -20), "Head": (-8, 0, 0)}, amp=0.4)
    hold(D, F(t0), F(t1), SHOCK2, amp=0.8)
    shot2(t0, t1, ["Sister"], also=["Dad"], az=-150, el=8, lens=28, fill=0.6, az_range=30, push=0.9, roll=(4, 4), report=REPORT)
    t0, t1 = 7.40, 8.25
    dp3, sp3 = (100.5, -0.4), (101.0, 0.55)
    stage(t0, {"Dad": (*dp3, 0.0, AZ + 180), "Sister": (*sp3, 0.0, cheat(sp3, dp3, AZ, 0.5))})
    set_face(D, F(t0), "Crying"); set_face(S, F(t0), "Super Happy Joy")
    gest(D, F(t0), F(t1), [CRY2, mix(CRY2, {"Uppertorso": (8, 0, 0)})], every=4, hip=-0.05)
    hold(S, F(t0), F(t1), PROUD, amp=0.6)
    shot2(t0, t1, ["Dad"], az=AZ, el=6, lens=30, fill=0.66, az_range=35, push=0.84, roll=(-5, -6), report=REPORT)


def v_teacher():
    seats = {"Sister": (202.9, 1.0), "Kid1": (201.1, 1.0), "Narrator": (199.1, 1.0), "Kid2": (201.1, -0.25), "Kid3": (199.1, -0.25)}
    t0, t1 = 8.25, 9.70
    tp = (200.9, -4.1)
    pl = {"Teacher": (*tp, 0.01, 10)}
    for k, (x, y) in seats.items(): pl[k] = (x, y, seat_z(k, x, y), 180)
    stage(t0, pl)
    T, S = rig("Teacher"), rig("Sister")
    set_face(T, F(t0), "Skeptic"); set_face(S, F(t0), "Smug")
    for k in seats:
        if k != "Sister": idle(rig(k), F(t0), F(t1), SIT2, amp=0.6)
    hold(T, F(t0), F(8.9), {"Upperarm.R": (100, 0, -60), "Head": (0, 0, -20)}, amp=0.8)
    pose(T, F(9.0), SHOCK2); hold(T, F(9.05), F(t1), SHOCK2, amp=0.6); set_face(T, F(9.0), "Disbelief")
    pose(S, F(t0), SIT2); pose(S, F(8.55), mix(SIT2, POINT2)); hold(S, F(8.6), F(t1), mix(SIT2, POINT2), amp=0.3)
    burst2(8.6, (seats["Sister"][0], seats["Sister"][1] - 0.4, 0.01)); timer(8.6, 12.15)
    shot2(t0, t1, ["Sister"], also=["Teacher"], az=20, el=20, lens=26, fill=0.48, az_range=35, push=0.9, roll=(-4, -4), snap=(8.6, "Sister", 0.75), report=REPORT, seated=("Sister",))
    t0, t1 = 9.70, 10.80
    sp, tp2 = (200.6, -4.3), (198.75, -4.05)
    stage(t0, {"Sister": (*sp, 0.01, ang_lerp(180, 150 + 180, 0.3)), "Teacher": (*tp2, 0.01, cheat(tp2, sp, 150, 0.5))})
    set_face(S, F(t0), "Daring"); set_face(T, F(t0), "Absolutely Shocked")
    for i in range(0, int((t1 - t0) * FPS), 2):
        pose(S, F(t0) + i, {"Upperarm.R": (120 + (12 if (i // 2) % 2 else -6), 0, -10 + (i % 7) * 4), "Lowerarm.R": (25, 0, 0), "Head": (-8, 0, 0)})
    hold(T, F(t0), F(t1), SHOCK2, amp=1.0)
    board_fx(t0, t1)
    shot2(t0, t1, ["Sister", "Teacher"], az=150, el=14, lens=28, fill=0.7, az_range=40, push=0.88, roll=(5, 6), report=REPORT)
    t0, t1 = 10.80, 12.15
    tseat = (201.1, -0.25)
    sp3 = (200.25, -1.6)
    stage(t0, {"Teacher": (*tseat, seat_z("Teacher", *tseat), 180), "Sister": (*sp3, 0.01, cheat(sp3, tseat, 0, 0.35)),
               "Kid3": (199.1, -0.25, seat_z("Kid3", 199.1, -0.25), 180), "Kid2": (202.9, -0.25, seat_z("Kid2", 202.9, -0.25), 180)})
    set_face(T, F(t0), "Sad"); set_face(T, F(11.4), "Crying"); set_face(S, F(t0), "Know It All Grin")
    idle(T, F(t0), F(t1), mix(SIT2, {"Head": (16, 0, 0), "Uppertorso": (10, 0, 0)}), amp=0.5)
    pose(S, F(t0), PROUD); pose(S, F(11.0), POINT2); hold(S, F(11.05), F(t1), POINT2, amp=0.3)
    for k, fc in (("Kid3", "Laughing Fun Face"), ("Kid2", "Aghast")):
        idle(rig(k), F(t0), F(t1), SIT2); set_face(rig(k), F(t0), fc)
    shot2(t0, t1, ["Teacher", "Sister"], az=-5, el=12, lens=26, fill=0.62, az_range=30, push=0.88, roll=(-3, -2), snap=(11.0, "Teacher", 0.7), report=REPORT, seated=("Teacher",))


def v_bully():
    Y = 202.0
    t0, t1 = 12.15, 14.25
    bp, np_, sp = (1.3, Y), (2.5, Y - 0.3), (3.5, Y + 1.0)
    stage(t0, {"Bully": (*bp, 0.01, cheat(bp, np_, 0, 0.45)), "Narrator": (*np_, 0.01, cheat(np_, bp, 0, 0.45)), "Sister": (*sp, 0.01, cheat(sp, bp, 0, 0.5)),
               "Kid1": (-0.4, Y + 1.6, 0.01, 200), "Kid2": (-1.1, Y + 1.1, 0.01, 160)})
    B, N, S = rig("Bully"), rig("Narrator"), rig("Sister")
    set_face(B, F(t0), "Sinister"); set_face(N, F(t0), "Default Roblox Face"); set_face(N, F(12.9), "Aghast"); set_face(S, F(t0), "Absolutely Shocked")
    pose(B, F(t0), HOLD); pose(B, F(12.8), {"Upperarm.R": (90, 0, 0)}); pose(B, F(13.05), HOLD_UP); hold(B, F(13.1), F(t1), HOLD_UP, amp=0.8)
    pose(N, F(t0), REST2)
    for t, h in ((13.1, 0.2), (13.5, 0.45), (13.9, 0.0)):
        pose(N, F(t), {"Upperarm.R": (155, 0, -10), "Upperarm.L": (145, 0, 10), "Head": (-14, 0, 0)}, hip=(0, 0, h))
    idle(S, F(t0), F(t1), SHOCK2); idle(rig("Kid1"), F(t0), F(t1), LAUGH); idle(rig("Kid2"), F(t0), F(t1), LAUGH)
    set_face(rig("Kid1"), F(t0), "Laughing Fun Face"); set_face(rig("Kid2"), F(t0), "Laughing Fun Face")
    show_prop("PR_Backpack", t0, 13.0, parent="Narrator", bone="Uppertorso", offset=(0, -1.0, 0.2), rot=(0, 0, 180), copy_name="PR_Backpack_N")
    show_prop("PR_Backpack", 13.0, 15.15, parent="Bully", bone="Hand.R", offset=(0, 0.6, 0), copy_name="PR_Backpack_B")
    shot2(t0, t1, ["Bully", "Narrator"], also=["Sister"], az=0, el=6, lens=30, fill=0.6, push=0.86, roll=(-4, -6), report=REPORT)
    t0, t1 = 14.25, 15.15
    sp2 = (2.6, Y - 1.0)
    stage(t0, {"Sister": (*sp2, 0.01, cheat(sp2, bp, -20, 0.45)), "Bully": (*bp, 0.01, cheat(bp, sp2, -20, 0.3))})
    set_face(S, F(t0), "Daring"); set_face(B, F(t0), "Meanie")
    pose(S, F(t0), PROUD); pose(S, F(14.4), POINT2); hold(S, F(14.45), F(t1), POINT2, amp=0.4)
    hold(B, F(t0), F(t1), HOLD_UP, amp=0.6)
    burst2(14.45, (sp2[0], sp2[1], 0.01)); timer(14.45, 18.45)
    shot2(t0, t1, ["Sister", "Bully"], az=-20, el=2, lens=28, fill=0.62, az_range=30, push=0.86, roll=(7, 7), report=REPORT)
    t0, t1 = 15.15, 17.05
    can = (5.0, 203.0)
    sp3 = (6.25, 202.45)
    bz = 1.04 - 0.75 * 1.76 * 1.0 + 0.32
    stage(t0, {"Bully": (*can, bz, 180), "Sister": (*sp3, 0.01, cheat(sp3, can, 8, 0.6))})
    set_face(B, F(t0), "Crying"); set_face(S, F(t0), "Smug")
    for i, t in enumerate([15.15, 15.5, 15.85, 16.2, 16.55, 16.9]):
        pose(B, F(t), {"Upperarm.R": (170, 0, -6 + (6 if i % 2 else 0)), "Upperarm.L": (170, 0, 6 - (6 if i % 2 else 0)), "Head": (-8, 0, 8 if i % 2 else -8)})
    idle(S, F(t0), F(t1), CROSS2)
    shot2(t0, t1, ["Bully", "Sister"], also=["P_Trash"], az=8, el=8, lens=30, fill=0.62, push=0.86, roll=(-5, -5), report=REPORT, seated=("Bully",))
    t0, t1 = 17.05, 18.45
    sp4 = (3.0, Y)
    stage(t0, {"Sister": (*sp4, 0.01, 190), "Bully": (*can, bz, 160), "Kid1": (1.9, Y + 1.0, 0.01, 200), "Kid2": (4.0, Y + 1.3, 0.01, 165)})
    set_face(S, F(t0), "Meanie")
    gest(S, F(t0), F(t1), [CROSS2, mix(CROSS2, {"Uppertorso": (0, 0, 10), "Head": (0, 0, 12)}), mix(CROSS2, {"Uppertorso": (0, 0, -10), "Head": (0, 0, -12)})], every=10, hip=0.04)
    for i, t in enumerate([17.05, 17.4, 17.75, 18.1, 18.45]):
        pose(B, F(t), {"Upperarm.R": (165, 0, -10), "Upperarm.L": (160, 0, 10), "Head": (-10, 0, 0)})
    set_face(B, F(t0), "Crying")
    idle(rig("Kid1"), F(t0), F(t1), SHOCK2); idle(rig("Kid2"), F(t0), F(t1), SHOCK2)
    set_face(rig("Kid1"), F(t0), "Aghast"); set_face(rig("Kid2"), F(t0), "Aghast")
    shot2(t0, t1, ["Sister"], also=["Kid1", "Kid2"], az=10, el=-3, lens=30, fill=0.66, push=0.84, roll=(-6, -3), report=REPORT)
    t0, t1 = 18.45, 20.47
    grp = {"Narrator": (2.2, Y - 0.45), "Kid1": (1.3, Y - 0.05), "Kid2": (3.15, Y)}
    pl = {k: (*v, 0.01, 195 + (k == "Kid1") * 10 - (k == "Kid2") * 10) for k, v in grp.items()}
    pl.update({"Bully": (*can, bz, 150), "Sister": (4.1, Y + 0.9, 0.01, 210)})
    stage(t0, pl)
    for n in grp:
        a = rig(n); set_face(a, F(t0), "Laughing Fun Face")
        for i, t in enumerate([18.45, 18.7, 18.95, 19.2, 19.45, 19.7, 19.95, 20.2, 20.45]):
            pose(a, F(t), mix(LAUGH, {"Uppertorso": (12 if i % 2 else -4, 0, 0)}), hip=(0, 0, -0.06 if i % 2 else 0))
    set_face(rig("Bully"), F(t0), "Embarrassed"); hold(rig("Bully"), F(t0), F(t1), {"Head": (20, 0, 0)})
    hold(S, F(t0), F(t1), CROSS2)
    shot2(t0, t1, ["Narrator", "Kid1", "Kid2"], az=10, el=6, lens=30, fill=0.66, push=0.85, roll=(3, 6), report=REPORT)


def v_pigeon():
    root, parm = PIGEON
    Y = 206.0
    t0, t1 = 20.47, 21.95
    pg = (0.6, Y); sp = (1.35, Y - 0.85)
    stage(t0, {"Sister": (*sp, 0.01, cheat(sp, pg, -120, 0.3))})
    S = rig("Sister"); set_face(S, F(t0), "Mischievous")
    z0 = root["z0"]
    key_obj(root, F(t0), loc=(pg[0], pg[1], z0), rot=(0, 0, math.radians(-60)))
    key_obj(root, F(t1) - 1, loc=(pg[0] - 0.1, pg[1] + 0.12, z0), rot=(0, 0, math.radians(-40)))
    pose(S, F(t0), PROUD); pose(S, F(20.85), POINT2); hold(S, F(20.9), F(t1), POINT2, amp=0.4)
    burst2(20.9, (sp[0], sp[1], 0.01)); timer(20.9, 25.2)
    shot2(t0, t1, ["Sister", "mesh_0"], az=-120, el=3, lens=28, fill=0.62, push=0.9, roll=(6, 6), fstop=2.4, report=REPORT)
    t0, t1 = 21.95, 23.70
    p0 = Vector((1.2, 214.0, 0.01)); p1 = Vector((1.2, 222.6, ROOF_Z))
    stage(t0, {"Sister": (p0.x, p0.y, p0.z, 180)})
    set_face(S, F(t0), "Super Happy Joy")
    n = 12
    for i in range(n + 1):
        k = i / n; t = t0 + k * (t1 - t0 - 0.3)
        p = p0.lerp(p1, k); p.z = p0.z + (p1.z - p0.z) * (1 - (1 - k) ** 2) + math.sin(k * math.pi) * 1.0
        key_obj(S, F(t), loc=tuple(p), rot=(0, 0, math.radians(180)))
        pose(S, F(t), FLAP_UP if i % 2 else FLAP_DN)
    key_obj(root, F(t0), loc=(0, 900, 0))
    track_shot(t0, t1, "Sister", offset=(1.0, -3.4, 0.6), lens=28, every=3, roll=(-4, 4), lead=0.2)
    t0, t1 = 23.70, 25.20
    stage(t0, {"Sister": (1.2, 222.6, ROOF_Z, 180)})
    set_face(S, F(t0), "Super Happy Joy"); set_face(S, F(24.1), "Absolutely Shocked")
    pose(S, F(t0), FLAP_UP); pose(S, F(23.9), FLAP_DN); pose(S, F(24.1), SHOCK2); hold(S, F(24.15), F(t1), SHOCK2, amp=1.6)
    shot2(t0, t1, ["Sister"], az=15, el=22, lens=26, fill=0.55, push=0.86, roll=(4, -4), snap=(24.1, "Sister", 0.8), report=REPORT)
    t0, t1 = 25.20, 26.29
    f1p, f2p = (-6.1, 212.6), (-4.1, 212.45)
    stage(t0, {"Fire1": (*f1p, 0.01, -15), "Fire2": (*f2p, 0.01, 15), "Sister": (1.2, 222.6, ROOF_Z, 180)})
    for n2 in ("Fire1", "Fire2"):
        a = rig(n2); set_face(a, F(t0), "Disbelief"); idle(a, F(t0), F(t1), mix(PROUD, {"Head": (-25, 0, 0)}))
    set_face(S, F(t0), "Crying"); hold(S, F(t0), F(t1), CRY2, amp=1.0)
    shot2(t0, t1, ["Fire1", "Fire2"], az=180, el=6, lens=30, fill=0.62, push=0.86, roll=(-3, -3), report=REPORT)


def v_coach():
    CX, CY = 100.0, 100.0; ZC = 0.2
    t0, t1 = 26.29, 28.80
    cp, sp = (CX - 0.6, CY - 2.4), (CX + 0.55, CY - 2.3)
    AZ = 0
    stage(t0, {"Coach": (*cp, ZC - 0.16, cheat(cp, sp, AZ, 0.65)), "Sister": (*sp, ZC, cheat(sp, cp, AZ, 0.45)),
               "Kid1": (CX - 2.2, CY + 0.8, ZC, 200), "Kid3": (CX + 1.6, CY + 1.0, ZC, 160)})
    C, S = rig("Coach"), rig("Sister")
    set_face(C, F(t0), "Joyous Surprise"); set_face(S, F(t0), "Smug")
    for i, t in enumerate([26.29, 26.6, 26.9, 27.2, 27.5, 27.8, 28.1, 28.4, 28.7]):
        pose(C, F(t), mix(BEG, {"Upperarm.R": (12 if i % 2 else 0, 0, 0), "Upperarm.L": (12 if i % 2 else 0, 0, 0)}), hip=(0, 0, -1.4))
    hold(S, F(t0), F(t1), CROSS2, amp=0.8)
    idle(rig("Kid1"), F(t0), F(t1), HOLD); idle(rig("Kid3"), F(t0), F(t1), REST2)
    show_prop("PR_Ball", t0, t1, parent="Kid1", bone="Hand.R", offset=(0, 0.25, 0), copy_name="PR_Ball_K")
    shot2(t0, t1, ["Coach", "Sister"], az=0, el=6, lens=28, fill=0.62, az_range=30, push=0.86, roll=(-4, -4), report=REPORT)
    t0, t1 = 28.80, 29.85
    AZ = -45
    stage(t0, {"Coach": (*cp, ZC - 0.16, cheat(cp, sp, AZ, 0.2)), "Sister": (*sp, ZC, cheat(sp, cp, AZ, 0.5))})
    set_face(S, F(t0), "Mischievous"); set_face(C, F(28.95), "Aghast")
    pose(C, F(t0), BEG, hip=(0, 0, -1.4)); hold(C, F(t0) + 1, F(t1), BEG, amp=0.4)
    pose(S, F(t0), CROSS2); pose(S, F(28.95), POINT2); hold(S, F(29.0), F(t1), POINT2, amp=0.3)
    burst2(29.0, (sp[0], sp[1], ZC)); timer(29.0, 32.25)
    shot2(t0, t1, ["Sister", "Coach"], az=AZ, el=5, lens=28, fill=0.62, az_range=40, push=0.86, roll=(6, 6), report=REPORT)
    bench = (95.2, 92.95)
    sz = seat_z("Sister", bench[0], bench[1] + 0.05, top=1.6)
    t0, t1 = 29.85, 30.55
    stage(t0, {"Sister": (*bench, sz, 180)})
    set_face(S, F(t0), "Drill Sergeant")
    hold(S, F(t0), F(t1), mix(SIT2, CROSS2), amp=0.6)
    shot2(t0, t1, ["Sister"], az=0, el=8, lens=30, fill=0.58, push=0.9, snap=(29.95, "Sister", 0.62), report=REPORT, seated=("Sister",))
    t0, t1 = 30.55, 31.15
    stage(t0, {"Sister": (*bench, sz, 180)})
    set_face(S, F(t0), "Know It All Grin")
    for i, t in enumerate([30.55, 30.7, 30.85, 31.0]):
        pose(S, F(t), mix(SIT2, {"Upperarm.R": (100 if i % 2 else 70, 0, 25), "Lowerarm.R": (90 if i % 2 else 40, 0, 0), "Upperarm.L": (55, 0, -12), "Lowerarm.L": (55, 0, 0)}))
    ch = show_prop("PR_Chips", t0, t1, parent="Sister", bone="Hand.L", offset=(0, 0.22, 0), rot=(90, 0, 0), copy_name="PR_Chips_S")
    ch.scale = [s * 1.6 for s in bpy.data.objects["PR_Chips"].scale]
    shot2(t0, t1, ["Sister"], az=-10, el=6, lens=32, fill=0.55, push=0.9, roll=(-5, -5), snap=(30.6, "Sister", 0.64), report=REPORT, seated=("Sister",))
    t0, t1 = 31.15, 32.25
    sp5 = (98.2, 96.0)
    stage(t0, {"Sister": (*sp5, ZC, 180), "Kid1": (97.4, 97.6, ZC, 170), "Kid3": (98.95, 97.85, ZC, 195), "Coach": (100.35, 97.2, ZC, 150)})
    set_face(S, F(t0), "Drill Sergeant")
    for i, t in enumerate([31.15, 31.35, 31.55, 31.75, 31.95, 32.15]):
        pose(S, F(t), mix(YELL, {"Upperarm.R": (20 if i % 2 else -10, 0, 0), "Uppertorso": (0, 0, 10 if i % 2 else -10)}), hip=(0, 0, 0.12 if i % 2 else 0))
    for n2 in ("Kid1", "Kid3", "Coach"):
        a = rig(n2); idle(a, F(t0), F(t1), SHOCK2, amp=1.5); set_face(a, F(t0), "Aghast")
    shot2(t0, t1, ["Sister"], also=["Kid1", "Kid3"], az=0, el=3, lens=28, fill=0.62, push=0.86, roll=(5, 7), report=REPORT)


def v_robber():
    # open areas: front strip y 96.9-98.2, main aisle y 99.7-101.5 (x 193.6-204.7), counter x 205.0-205.6 (y 99.7-101.5)
    cashier = (206.35, 100.6)
    t0, t1 = 32.25, 33.95
    stage(t0, {"Robber": (194.0, 100.5, 0.0, -90), "Cashier": (*cashier, 0.0, 90), "Kid2": (202.4, 97.4, 0.0, 30), "Sister": (203.3, 97.3, 0.0, 10), "Narrator": (202.0, 96.9, 0.0, 20)})
    R, Ca, S, N = rig("Robber"), rig("Cashier"), rig("Sister"), rig("Narrator")
    set_face(R, F(t0), "Sinister"); set_face(Ca, F(t0), "Cheerful Grin"); set_face(Ca, F(33.2), "Absolutely Shocked")
    walk(R, F(t0), F(33.9), (194.0, 100.5, 0.0), (204.2, 100.5, 0.0), run=True)
    hold(Ca, F(t0), F(33.1), REST2); pose(Ca, F(33.2), HANDS_UP); hold(Ca, F(33.25), F(t1), HANDS_UP, amp=1.2)
    for n2 in ("Kid2", "Sister", "Narrator"): idle(rig(n2), F(t0), F(t1), REST2)
    show_prop("PR_Money", 33.2, 40.34, parent="Robber", bone="Hand.R", offset=(0, 0.35, 0), copy_name="PR_Money_R")
    shot2(t0, t1, ["Robber"], also=["Cashier"], az=-75, el=10, lens=22, fill=0.32, az_range=25, push=0.92, roll=(-4, 4), report=REPORT)
    t0, t1 = 33.95, 35.45
    AZ = 180
    g = {"Kid2": (201.5, 97.7), "Narrator": (202.6, 97.25), "Sister": (203.5, 97.6)}
    stage(t0, {"Kid2": (*g["Kid2"], 0.0, AZ + 180 + 15), "Narrator": (*g["Narrator"], 0.0, AZ + 180), "Sister": (*g["Sister"], 0.0, AZ + 180 - 15),
               "Robber": (204.2, 100.5, 0.0, -110), "Cashier": (*cashier, 0.0, 90)})
    set_face(rig("Kid2"), F(t0), "Aghast")
    gest(rig("Kid2"), F(t0), F(t1), [mix(PANIC, {"Head": (0, 0, 15)}), mix(PANIC, {"Head": (0, 0, -15)})], every=6, hip=0.12)
    set_face(N, F(t0), "Aghast"); pose(N, F(t0), PANIC)
    pose(N, F(34.75), {"Upperarm.R": (92, 0, 40), "Upperarm.L": (40, 0, 10), "Head": (0, 0, -30)}); hold(N, F(34.8), F(t1), {"Upperarm.R": (92, 0, 40), "Head": (0, 0, -30)}, amp=1.0)
    rig("Narrator").rotation_euler = (0, 0, math.radians(AZ + 180 - 35)); rig("Narrator").keyframe_insert("rotation_euler", frame=F(34.75))
    set_face(S, F(t0), "Smiling Girl"); hold(S, F(t0), F(t1), REST2)
    hold(R, F(t0), F(t1), mix(HOLD, {"Head": (0, 0, 25)})); set_face(R, F(t0), "Sly Guy Face")
    shot2(t0, t1, ["Kid2", "Narrator", "Sister"], az=AZ, el=6, lens=26, fill=0.55, az_range=25, push=0.88, roll=(6, 6), report=REPORT)
    t0, t1 = 35.45, 36.65
    sp = (203.3, 98.9); rp = (204.2, 100.5)
    stage(t0, {"Sister": (*sp, 0.0, cheat(sp, rp, 240, 0.35)), "Robber": (*rp, 0.0, cheat(rp, sp, 240, 0.35)), "Narrator": (202.5, 97.9, 0.0, -40)})
    set_face(S, F(t0), "Mischievous"); set_face(N, F(35.8), "Disbelief")
    pose(S, F(t0), REST2); pose(S, F(35.7), POINT2); hold(S, F(35.75), F(t1), POINT2, amp=0.3)
    burst2(35.75, (sp[0], sp[1], 0.0)); timer(35.75, 40.34)
    hold(N, F(t0), F(t1), SHRUG); hold(R, F(t0), F(t1), HOLD)
    shot2(t0, t1, ["Sister", "Robber"], az=240, el=8, lens=26, fill=0.6, az_range=30, push=0.86, roll=(-6, -6), report=REPORT)
    t0, t1 = 36.65, 37.95
    AZ = -110
    sp2, rp2 = (203.2, 100.0), (204.2, 100.6)
    stage(t0, {"Sister": (*sp2, 0.0, AZ + 180 + 10), "Robber": (*rp2, 0.0, AZ + 180 - 10), "Cashier": (*cashier, 0.0, 90)})
    set_face(S, F(t0), "Sly Guy Face"); set_face(R, F(t0), "Aghast")
    gest(S, F(t0), F(t1), [mix(PROUD, {"Head": (0, 0, -25)}), mix(PROUD, {"Head": (0, 0, 25)})], every=10)
    hold(R, F(t0), F(t1), SHOCK2)
    shot2(t0, t1, ["Sister", "Robber"], az=AZ, el=5, lens=28, fill=0.6, az_range=25, push=0.86, roll=(4, 4), report=REPORT)
    t0, t1 = 37.95, 38.85
    stage(t0, {"Sister": (199.0, 100.4, 0.0, -90), "Robber": (204.2, 100.6, 0.0, -150)})
    walk(S, F(t0), F(38.5), (199.0, 100.4, 0.0), (203.2, 100.4, 0.0), run=True)
    pose(S, F(38.55), HOLD_UP); hold(S, F(38.6), F(t1), HOLD_UP)
    hold(R, F(t0), F(t1), mix(SHOCK2, {"Head": (0, 0, 30)}))
    shot2(t0, t1, ["Robber"], also=["Sister"], az=30, el=6, lens=24, fill=0.45, az_range=40, push=0.9, roll=(-8, 6), report=REPORT)
    t0, t1 = 38.85, 40.34
    sp3 = (204.25, 100.9)
    stage(t0, {"Sister": (*sp3, 0.0, cheat(sp3, cashier, 0, 0.5)), "Cashier": (*cashier, 0.0, cheat(cashier, sp3, 0, 0.5)), "Robber": (203.6, 99.6, 0.0, -40)})
    set_face(Ca, F(t0), "Super Happy Joy"); set_face(R, F(t0), "Crying"); set_face(S, F(t0), "Super Happy Joy")
    pose(S, F(t0), HOLD); pose(S, F(39.3), GIVE); hold(S, F(39.35), F(t1), GIVE, amp=0.4)
    pose(Ca, F(t0), REST2); pose(Ca, F(39.35), GIVE); hold(Ca, F(39.4), F(t1), ARMS_UP, amp=1.0)
    hold(R, F(t0), F(t1), CRY2)
    show_prop("PR_Money", t0, 39.35, parent="Sister", bone="Hand.R", offset=(0, 0.35, 0), copy_name="PR_Money_S")
    show_prop("PR_Money", 39.35, t1, world=((205.3, 100.6, 1.0), (0, 0, 0)), copy_name="PR_Money_C")
    shot2(t0, t1, ["Sister", "Cashier"], also=["Robber"], az=0, el=12, lens=30, fill=0.8, az_range=15, push=0.86, roll=(3, 3), report=REPORT, seated=("Cashier",))


def v_grandma():
    t0, t1 = 40.34, 41.65
    stage(t0, {"Grandma": (-2.2, -24.0, Z_L, 0), "Sister": (-2.3, -14.0, 0.95, 180), "Narrator": (-3.4, -14.2, 0.95, 160)})
    G, S, N = rig("Grandma"), rig("Sister"), rig("Narrator")
    set_face(G, F(t0), "Friendly Smile"); set_face(S, F(t0), "Smiling Girl")
    p0, p1 = (-3.4, -24.4, Z_L), (-2.2, -20.8, Z_L)
    walk(G, F(t0), F(t1), p0, p1)
    f = F(t0); s_ = 1; i = 0
    while f <= F(t1):
        P = {"Upperleg.R": (30 * s_, 0, 0), "Upperleg.L": (-30 * s_, 0, 0), "Lowerleg.R": (-12, 0, 0), "Lowerleg.L": (-12, 0, 0),
             "Upperarm.L": (22 * s_, 0, 4), "Upperarm.R": (158, 0, -38 if i % 2 else -8), "Lowerarm.R": (25 if i % 2 else 45, 0, 0),
             "Uppertorso": (4, 0, 4 * s_), "Head": (-4, 0, 10 * s_)}
        pose(G, f, P, hip=(0, 0, 0))
        f += 6; s_ = -s_; i += 1
    shot2(t0, t1, ["Grandma"], az=172, el=5, lens=35, fill=0.62, push=0.86, roll=(-3, -1), report=REPORT)
    t0, t1 = 41.65, 42.65
    sp, gp = (291.6, -5.0), (291.1, -3.55)
    stage(t0, {"Grandma": (*gp, 0.0, cheat(gp, sp, 110, 0.35)), "Sister": (*sp, 0.0, cheat(sp, gp, 110, 0.3))})
    set_face(G, F(t0), "Optimist"); set_face(S, F(t0), "Mischievous")
    idle(G, F(t0), F(t1), REST2)
    pose(S, F(t0), REST2); pose(S, F(41.85), POINT2); hold(S, F(41.9), F(t1), POINT2, amp=0.3)
    burst2(41.9, (sp[0], sp[1], 0.0)); timer(41.9, 43.4)
    shot2(t0, t1, ["Sister", "Grandma"], az=110, el=5, lens=32, fill=0.72, az_range=40, push=0.86, roll=(4, 4), report=REPORT)
    sofa = (287.65, -6.2)
    szs = seat_z("Sister", *sofa, top=1.2)
    t0, t1 = 42.65, 43.40
    stage(t0, {"Sister": (*sofa, szs, -90)})
    set_face(S, F(t0), "Don't Wake Me Up")
    hold(S, F(t0), F(t1), SLEEP_SIT, amp=0.4)
    shot2(t0, t1, ["Sister"], az=95, el=10, lens=30, fill=0.55, push=0.84, report=REPORT, seated=("Sister",))
    zzz(42.8, 45.59, (sofa[0], sofa[1], szs + 1.2))
    t0, t1 = 43.40, 44.35
    gp4, np4 = (288.55, -4.7), (288.55, -7.7)
    stage(t0, {"Sister": (*sofa, szs, -90), "Grandma": (*gp4, 0.0, cheat(gp4, sofa, 110, 0.45)), "Narrator": (*np4, 0.0, cheat(np4, sofa, 110, 0.45))})
    hold(S, F(t0), F(t1), SLEEP_SIT, amp=0.4)
    timer(43.40, 44.35, start=1)
    set_face(G, F(t0), "Concerned"); set_face(N, F(t0), "Disbelief")
    idle(G, F(t0), F(t1), REST2); idle(N, F(t0), F(t1), CROSS2)
    shot2(t0, t1, ["Sister", "Grandma", "Narrator"], az=100, el=18, lens=30, fill=0.74, az_range=15, push=0.9, report=REPORT, seated=("Sister",))
    t0, t1 = 44.35, 45.59
    gs = (287.65, -5.35)
    stage(t0, {"Sister": (287.65, -6.55, seat_z("Sister", 287.65, -6.55, 1.2), -90), "Grandma": (*gs, seat_z("Grandma", *gs, 1.2), -90), "Narrator": (288.95, -7.2, 0.0, 60)})
    hold(S, F(t0), F(t1), SLEEP_SIT, amp=0.4)
    set_face(G, F(t0), "Don't Wake Me Up"); hold(G, F(t0), F(t1), mix(SLEEP_SIT, {"Head": (24, 0, -30)}), amp=0.3)
    set_face(N, F(t0), "Disbelief"); idle(N, F(t0), F(t1), SHRUG)
    shot2(t0, t1, ["Sister", "Grandma"], also=["Narrator"], az=95, el=14, lens=30, fill=0.72, az_range=15, push=0.9, roll=(-3, -3), report=REPORT, seated=("Sister", "Grandma"))
    golden_shift(t0, t1)


def v_outro():
    t0, t1 = 45.59, 47.20
    pl = {"Grandma": (-2.2, -17.7, Z_L, 180), "Dad": (-3.3, -18.2, Z_L, 175), "Narrator": (-1.1, -18.2, Z_L, 185), "Sister": (-2.25, -19.05, Z_L, 160)}
    stage(t0, pl)
    G, D, N, S = rig("Grandma"), rig("Dad"), rig("Narrator"), rig("Sister")
    set_face(G, F(t0), "Joyous Surprise"); set_face(D, F(t0), "Concerned"); set_face(N, F(t0), "Nervous"); set_face(S, F(t0), "Mischievous")
    for a in (D, N): hold(a, F(t0), F(t1), HIDE_HANDS, amp=0.8)
    gest(G, F(t0), F(t1), [WAVE_A, WAVE_B], every=6)
    for i, t in enumerate([45.59, 46.0, 46.4, 46.8, 47.15]):
        pose(S, F(t), {"Upperarm.R": (70, 0, 0), "Head": (0, 0, 25 if i % 2 else -25)})
    shot2(t0, t1, ["Grandma", "Dad", "Narrator", "Sister"], az=0, el=5, lens=30, fill=0.64, push=0.86, roll=(-3, -3), report=REPORT)
    t0, t1 = 47.20, 48.33
    stage(t0, {"Sister": (-2.0, -18.95, Z_L, 180), "Grandma": (-3.15, -17.55, Z_L, 165)})
    set_face(S, F(t0), "Mischievous"); set_face(S, F(47.75), "Know It All Grin")
    set_face(G, F(t0), "Joyous Surprise")
    BACKPOINT = {"Upperarm.R": (-35, 0, -80), "Lowerarm.R": (10, 0, 0), "Upperarm.L": (8, 0, 10), "Uppertorso": (0, 0, -12)}
    pose(S, F(t0), BACKPOINT); hold(S, F(t0) + 1, F(47.68), BACKPOINT, amp=0.3); pose(S, F(47.78), POINT2); hold(S, F(47.82), F(t1) + 2, POINT2, amp=0.3)
    gest(G, F(t0), F(t1), [WAVE_A, WAVE_B], every=6)
    burst2(47.78, (-2.0, -18.95, Z_L))
    shot2(t0, t1 + 0.1, ["Sister", "Grandma"], az=5, el=3, lens=32, fill=0.66, az_range=15, push=0.9, report=REPORT)


def build_all2():
    global PIGEON
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T) + 1
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); make_timer(); bigger_timer()
    PIGEON = pigeon_setup()
    globals()["PIGEON"] = PIGEON
    jacket = sister_jacket()
    base = [bpy.data.objects[f"Sister_{p}"] for p in ("Torso", "LeftArm", "RightArm")]
    looks(17.05, 20.47, jacket, hide_base=base)
    looks(36.65, 40.34, [sister_extra("Sister_COPY_RobberHat", "Robber_Acc_4904891637"), sister_extra("Sister_COPY_RobberMask", "Robber_Acc_5700137935")])
    looks(29.0, 32.25, [sister_extra("Sister_COPY_CoachCap", "Coach_Acc_607702162")])
    looks(8.6, 12.15, [sister_extra("Sister_COPY_TeacherGlasses", "Teacher_Acc_11884330")])
    looks(41.9, 45.59, [sister_extra("Sister_COPY_GrandmaGlasses", "Grandma_Acc_4197739997")])
    for fn in (v_intro, v_dad, v_teacher, v_bully, v_pigeon, v_coach, v_robber, v_grandma, v_outro):
        fn()
    root, parm = PIGEON
    key_obj(root, 1, loc=(0, 900, 0)); key_obj(root, F(20.47) - 1, loc=(0, 900, 0)); key_obj(root, F(21.95), loc=(0, 900, 0))
    pigeon_nla(parm, [("Animation", 20.47, 27.0)])
    CUTS.append(F(25.2)) if F(25.2) not in CUTS else None
    finalize_cuts()
    sc["cuts"] = sorted(set(CUTS))
    post_fix()
    return REPORT


def timer(*a, **k):
    return None


def post_fix():
    """v7: no countdown, bigger hand props, bigger trash can, kitchen fill light."""
    for o in bpy.data.objects:
        if o.name.startswith("TIMER_"):
            o.animation_data_clear(); o.hide_render = True; o.hide_viewport = True
    mult = {"PR_Money_R": 2.3, "PR_Money_S": 2.3, "PR_Money_C": 1.6, "PR_Backpack_B": 2.4, "PR_Ball_K": 2.0, "PR_Ball_S": 2.0}
    for n, k in mult.items():
        o = bpy.data.objects.get(n)
        if o:
            src = bpy.data.objects[n.rsplit("_", 1)[0]]
            o.scale = [v * k for v in src.scale]
    ch = bpy.data.objects.get("PR_Chips_S")
    if ch:
        one = bpy.data.meshes.get("PR_ChipsOne")
        if not one:
            import bmesh
            one = ch.data.copy(); one.name = "PR_ChipsOne"
            bm = bmesh.new(); bm.from_mesh(one)
            bmesh.ops.delete(bm, geom=[v for v in bm.verts if abs(v.co.x) > 0.6], context='VERTS')
            bm.to_mesh(one); bm.free()
        ch.data = one
        ch.scale = [v * 11.0 for v in bpy.data.objects["PR_Chips"].scale]
    tr = bpy.data.objects["P_Trash_ROOT"]; tr.scale = (0.305, 0.305, 0.25)
    L = bpy.data.objects.get("LT_KitchenFill")
    if not L:
        ld = bpy.data.lights.new("LT_KitchenFill", 'AREA'); L = bpy.data.objects.new("LT_KitchenFill", ld)
        bpy.context.scene.collection.objects.link(L)
    L.data.shape = 'RECTANGLE'; L.data.size = 3.0; L.data.size_y = 3.0; L.data.energy = 150; L.data.color = (1.0, 0.93, 0.82)
    L.location = (100.3, -0.3, 2.35); L.rotation_euler = (0, 0, 0)
    L2 = bpy.data.objects.get("LT_KitchenKey")
    if not L2:
        ld = bpy.data.lights.new("LT_KitchenKey", 'AREA'); L2 = bpy.data.objects.new("LT_KitchenKey", ld)
        bpy.context.scene.collection.objects.link(L2)
    L2.data.size = 1.5; L2.data.energy = 70; L2.data.color = (1.0, 0.96, 0.9)
    L2.location = (99.4, 1.2, 1.9); L2.rotation_euler = (math.radians(65), 0, math.radians(200))
    L3 = bpy.data.objects.get("LT_ClassFill")
    if not L3:
        ld = bpy.data.lights.new("LT_ClassFill", 'AREA'); L3 = bpy.data.objects.new("LT_ClassFill", ld)
        bpy.context.scene.collection.objects.link(L3)
    L3.data.shape = 'RECTANGLE'; L3.data.size = 4.0; L3.data.size_y = 3.0; L3.data.energy = 220; L3.data.color = (1.0, 0.95, 0.88)
    L3.location = (200.4, -3.0, 2.6); L3.rotation_euler = (0, 0, 0)
