"""
scenes_snow.py: "In this town, it SNOWS every Sunday" (the town is a snow globe), timed to 14_snow/audio/narration_words.json.
exec after: my_chars, world_my, world_whistle, world_gremlin, world_court, world_paw, world_snow, anim_core, autocam2, scenes, scenes2.
build_snow() -> REPORT
Cast: Narrator = Max, Dad, Teacher = Mom, Grandma, Coach = mailman, Cashier = soup vendor, Kid1-3 + Bully = town kids,
Sister = the GIANT girl (x700), Brother = her giant baby brother (x480).
"""
import bpy, math, random
from mathutils import Vector, Euler

END_T = 38.40
REPORT = []
D2R = math.radians
ZL, ZW = 0.29, 0.14
ZS = 0.33                          # top of the lawn snow
PARK = (0, 5000, -5000)
GS, BS = 700.0, 480.0              # giant scales (girl, brother)
G_AT = (0.0, 172.0, FLOOR)         # giant girl's feet, facing -Y
MX = (LX[0], LX[1] - 0.35)         # Max on the ladder (y), facing +Y
CLIMB_A = {"Upperarm.R": (165, 0, -8), "Lowerarm.R": (20, 0, 0), "Upperarm.L": (115, 0, 8), "Lowerarm.L": (45, 0, 0),
           "Upperleg.R": (60, 0, 0), "Lowerleg.R": (-80, 0, 0), "Upperleg.L": (8, 0, 0), "Lowerleg.L": (-15, 0, 0), "Head": (-14, 0, 0)}
CLIMB_B = {"Upperarm.L": (165, 0, 8), "Lowerarm.L": (20, 0, 0), "Upperarm.R": (115, 0, -8), "Lowerarm.R": (45, 0, 0),
           "Upperleg.L": (60, 0, 0), "Lowerleg.L": (-80, 0, 0), "Upperleg.R": (8, 0, 0), "Lowerleg.R": (-15, 0, 0), "Head": (-14, 0, 0)}
CLING = {"Upperarm.R": (170, 0, -12), "Lowerarm.R": (10, 0, 0), "Upperarm.L": (170, 0, 12), "Lowerarm.L": (10, 0, 0)}
SIT_P = {"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0), "Upperleg.L": (90, 0, 0), "Lowerleg.L": (-90, 0, 0)}
HAM_UP = {"Upperarm.R": (150, 0, 10), "Lowerarm.R": (70, 0, 0), "Uppertorso": (12, 0, 0), "Upperarm.L": (40, 0, -10), "Lowerarm.L": (30, 0, 0)}
HAM_DN = {"Upperarm.R": (70, 0, 10), "Lowerarm.R": (10, 0, 0), "Uppertorso": (22, 0, 0), "Upperarm.L": (40, 0, -10), "Lowerarm.L": (30, 0, 0)}
SIP = {"Upperarm.R": (42, 0, 18), "Lowerarm.R": (112, 0, 0)}
CATCH = {"Upperarm.R": (60, 0, -35), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (60, 0, 35), "Lowerarm.L": (30, 0, 0), "Head": (-28, 0, 0)}
CHIN = {"Upperarm.R": (40, 0, 10), "Lowerarm.R": (125, 0, 0), "Upperarm.L": (35, 0, -30), "Lowerarm.L": (80, 0, 0), "Head": (4, 0, 6)}
HOLDG = {"Upperarm.R": (79, 0, 33), "Lowerarm.R": (8, 0, 0), "Upperarm.L": (79, 0, -33), "Lowerarm.L": (8, 0, 0), "Head": (18, 0, 0), "Uppertorso": (8, 0, 0)}


def ob(n): return bpy.data.objects[n]


_walk_core = walk


def walk(arm, f0, f1, p0, p1, **kw):
    return _walk_core(arm, f0, f1 - 1, p0, p1, **kw)


def sc_of(n): return 0.27 * CAST[n]["scale"]


def face_cheat(src, dst, cam, k=0.45):
    return ang_lerp(yaw_to2(src, dst), yaw_to2(src, cam), k)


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
    if not c: return []
    out = []
    for o in c.all_objects:
        if o.type == 'MESH': out.append(o)
    return out


def park(o, f=1):
    key_obj(o, f, loc=PARK)


def seat(n, x, y, yaw=0, top=1.3):
    return (x, y, seat_z(n, x, y, top), yaw)


def day(t, night=False):
    set_night(F(t), night)


def const_lights():
    ids = [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT']
    for idb in ids:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


def flakes(t, loc=None, spin=None, t1=None):
    """park or place the falling-snow box (its slab of flakes covers z .. z+20 around loc)"""
    fl = ob("FLAKES")
    key_obj(fl, F(t), loc=loc or PARK, rot=(0, 0, 0))
    if spin and t1:
        key_obj(fl, F(t1) - 1, loc=loc, rot=(0, 0, D2R(spin))); linear(fl, F(t), F(t1) - 1)


def giant(n, t, s):
    a = rig(n); k = sc_of(n) * s
    key_obj(a, F(t), scale=(k, k, k))


def giant_head_at(n, s, nrm, gap):
    """(loc, rot) putting a giant rig's head centre at GC + (GR + gap) * nrm with the face pointing -nrm (head leaning in)."""
    nrm = Vector(nrm).normalized(); f = -nrm
    yaw = math.atan2(-f.x, f.y); pitch = math.asin(max(-1, min(1, f.z)))
    stud = sc_of(n) * s
    H = GC + nrm * (GR + gap)
    root = H - Euler((pitch, 0, yaw), 'XYZ').to_matrix() @ Vector((0, 0, 4.75 * stud))
    return tuple(root), (pitch, 0, yaw)


def head_world(n, t):
    """(head centre, face-forward, right) of a rig at time t (after its keys are in)"""
    sc = bpy.context.scene; sc.frame_set(F(t)); bpy.context.view_layer.update()
    a = rig(n); pb = a.pose.bones["Head.001"]
    M = a.matrix_world @ pb.matrix
    c = a.matrix_world @ pb.head
    fw = -(M.to_3x3() @ Vector((0, 1, 0))).normalized()
    rt = fw.cross(Vector((0, 0, 1))).normalized()
    return c, fw, rt


def girl(t, extra=None):
    """the giant girl at her desk holding the globe (from 26.50 on she's in every stage)"""
    return {"Sister": (*G_AT, 180)}


def gstage(t, places, hold_g=True):
    p = dict(places)
    if t >= 26.50 and "Sister" not in p: p["Sister"] = (*G_AT, 180)
    f = stage(t, p)
    if t >= 26.50 and hold_g: hold(rig("Sister"), F(t), F(t) + 30, HOLDG, amp=0.25)
    return f


def climb(t0, t1, z0, z1, every=5):
    N = rig("Narrator"); f0, f1 = F(t0), F(t1) - 1
    key_obj(N, f0, loc=(*MX, z0), rot=(0, 0, 0)); key_obj(N, f1, loc=(*MX, z1), rot=(0, 0, 0)); linear(N, f0, f1)
    gest(N, f0, f1, [CLIMB_A, CLIMB_B], every=every)


# ====================================================================== SHOTS
def s_sunday():
    N = rig("Narrator")
    # 0.00-0.80 "In this town," high over the snowy street
    t0, t1 = 0.0, 0.80
    day(t0); gstage(t0, {})
    flakes(t0, (-6, -33, 0))
    shot(t0, t1, ((-14, -50, 13), (0, -20, 1.5)), ((-13, -47.5, 12), (0, -20, 1.5)), lens=(24, 25), fstop=8.0)
    # 0.80-1.90 "it snows every Sunday." Max on the lawn, palms out, catching flakes
    t0, t1 = 0.80, 1.90
    mp = (-1.6, -21.5)
    gstage(t0, {"Narrator": (*mp, ZS, 180)})
    pose(N, F(t0), CATCH); hold(N, F(t0) + 1, F(t1), CATCH, amp=0.5)
    set_face(N, F(t0), "Optimist")
    flakes(t0, (-1.6, -24, 0))
    shot(t0, t1, ((-1.35, -24.6, 1.15), (-1.6, -21.5, 1.45)), ((-1.38, -24.2, 1.18), (-1.6, -21.5, 1.45)), lens=(30, 32), fstop=2.8)
    # 1.90-2.52 "Even in July." the SUMMER FAIR banner, snowed on
    t0, t1 = 1.90, 2.52
    gstage(t0, {})
    flakes(t0, (4.6, -29, 0))
    shot(t0, t1, ((4.3, -30.4, 1.75), (4.6, -26.4, 2.15)), ((4.4, -30.0, 1.8), (4.6, -26.4, 2.15)), lens=(30, 34), fstop=4.0)
    # 2.52-3.82 "Snowmen in swim shorts." + a kid in a scarf admiring him
    t0, t1 = 2.52, 3.82
    K2 = rig("Kid2")
    gstage(t0, {"Kid2": (12.65, -23.6, ZS, face_cheat((13.0, -23.5), (11.6, -23.0), (11.7, -27.0), 0.6))})
    gest(K2, F(t0), F(t1), [LAUGH, mix(LAUGH, {"Head": (-20, 0, 0)})], every=6)
    set_face(K2, F(t0), "Laughing Fun Face")
    flakes(t0, (11.7, -25.5, 0))
    shot(t0, t1, ((11.6, -27.2, 1.3), (11.8, -23.0, 1.15)), ((11.65, -26.7, 1.25), (11.8, -23.0, 1.05)), lens=(30, 32), snap=(3.14, 40), fstop=2.8)
    # 3.82-5.00 "The ice cream truck sells soup." window: vendor ladles, kid holds a steaming bowl
    t0, t1 = 3.82, 5.00
    Ca, K1 = rig("Cashier"), rig("Kid1")
    cam = (-6.2, -25.6)
    kp = (-7.1, -28.9)
    gstage(t0, {"Cashier": (-9.0, -30.55, 0.9, 0), "Kid1": (*kp, ZW, face_cheat(kp, (-9.0, -30.3), cam, 0.8))})
    gest(Ca, F(t0), F(t1), [{"Upperarm.R": (70, 0, 10), "Lowerarm.R": (60, 0, 0)}, {"Upperarm.R": (95, 0, 10), "Lowerarm.R": (30, 0, 0)}], every=9)
    pose(K1, F(t0), {"Upperarm.R": (55, 0, 10), "Lowerarm.R": (45, 0, 0), "Upperarm.L": (55, 0, -10), "Lowerarm.L": (45, 0, 0)})
    hold(K1, F(t0) + 1, F(t1), {"Upperarm.R": (55, 0, 10), "Lowerarm.R": (45, 0, 0), "Upperarm.L": (55, 0, -10), "Lowerarm.L": (45, 0, 0)}, amp=0.4)
    set_face(Ca, F(t0), "Cheerful Grin"); set_face(K1, F(t0), "Joyous Surprise"); set_face(K1, F(4.5), "Cheerful Grin")
    flakes(t0, (-8, -28, 0))
    shot(t0, t1, ((-6.1, -25.4, 2.0), (-8.4, -30.0, 1.75)), ((-6.25, -25.8, 1.95), (-8.4, -30.0, 1.7)), lens=(22, 24), snap=(4.52, 28), fstop=4.0)
    # 5.00-6.26 "The mailman delivers by sled." sliding across the snowy lawns, waving a letter
    t0, t1 = 5.00, 6.26
    M = rig("Coach"); sl = ob("SLED")
    zc = ZS + 0.22 - THIGH * CAST["Coach"]["scale"] + 0.012
    gstage(t0, {"Coach": (-11.5, -24.6, zc, -90)})
    key_obj(sl, F(t0), loc=(-11.3, -24.6, ZS), rot=(0, 0, 0)); key_obj(sl, F(t1) - 1, loc=(-4.8, -24.6, ZS), rot=(0, 0, 0)); linear(sl, F(t0), F(t1) - 1)
    park(sl, F(t1))
    key_obj(M, F(t0), loc=(-11.5, -24.6, zc), rot=(0, 0, D2R(-90))); key_obj(M, F(t1) - 1, loc=(-5.0, -24.6, zc), rot=(0, 0, D2R(-90))); linear(M, F(t0), F(t1) - 1)
    WAVE = mix(SIT_P, {"Upperarm.R": (160, 0, -20), "Lowerarm.R": (20, 0, 0), "Upperarm.L": (40, 0, 10), "Head": (0, 0, -25)})
    gest(M, F(t0), F(t1) - 1, [WAVE, mix(WAVE, {"Upperarm.R": (150, 0, -40)})], every=5)
    set_face(M, F(t0), "Super Happy Joy")
    flakes(t0, (-6, -26, 0))
    shot(t0, t1, ((-5.4, -27.6, 1.0), (-10.6, -24.6, 0.9)), ((-2.6, -27.4, 1.0), (-5.6, -24.6, 0.95)), lens=(28, 30), fstop=2.8)
    # 6.26-7.30 "Nobody asks why." the kids in a row, one big shrug
    t0, t1 = 6.26, 7.30
    kids = [("Kid1", -3.0), ("Kid3", -2.1), ("Kid2", -1.2), ("Bully", -0.3)]
    gstage(t0, {n: (x, -22.6 + 0.15 * (i % 2), ZS, 180 + (i - 1.5) * 6) for i, (n, x) in enumerate(kids)})
    for i, (n, x) in enumerate(kids):
        a = rig(n); pose(a, F(t0), {}); pose(a, F(6.62) + i, SHRUG); hold(a, F(6.66) + i, F(t1), SHRUG, amp=0.3)
        set_face(a, F(t0), ["Default Roblox Face", "Awkward Grin", "Default Roblox Face", "Skeptic"][i])
    flakes(t0, (-1.7, -25, 0))
    shot(t0, t1, ((-1.6, -26.9, 1.25), (-1.6, -22.6, 1.05)), ((-1.6, -26.6, 1.25), (-1.6, -22.6, 1.05)), lens=(25, 26), fstop=4.0)


def s_saturday():
    D, T = rig("Dad"), rig("Teacher")
    # 7.30-8.60 "On Saturday nights, Dad nails the furniture to the floor." living room, night
    t0, t1 = 7.30, 8.60
    day(t0, night=True)
    dp = (290.85, -5.15); dy = face_cheat(dp, (290.1, -5.6), (293.8, -6.9), 0.75)
    gstage(t0, {"Dad": (*dp, seat_z("Dad", dp[0], dp[1]), dy)})
    gest(D, F(t0), F(t1), [mix(SIT_P, HAM_UP), mix(SIT_P, HAM_DN)], every=4)
    set_face(D, F(t0), "Friendly Grin")
    flakes(t0)
    shot(t0, t1, ((293.9, -7.4, 1.6), (290.6, -5.4, 0.55)), ((293.6, -7.1, 1.5), (290.6, -5.4, 0.55)), lens=(24, 26), snap=(8.24, 30), fstop=4.0)
    # 8.60-9.48 close: bang, bang. Dad smiles at us.
    t0, t1 = 8.60, 9.48
    gest(D, F(t0), F(t1), [mix(SIT_P, HAM_UP), mix(SIT_P, HAM_DN)], every=4)
    fw = Vector((-math.sin(D2R(dy)), math.cos(D2R(dy)), 0)); sd = Vector((fw.y, -fw.x, 0))
    hc = Vector((dp[0], dp[1], 0.95))
    c0 = hc + fw * 1.5 + sd * 0.35 + Vector((0, 0, 0.1))
    shot(t0, t1, (tuple(c0), tuple(hc)), (tuple(hc + fw * 1.35 + sd * 0.3 + Vector((0, 0, 0.1))), tuple(hc)), lens=(30, 32), fstop=2.8)
    # 9.48-10.68 "Mom glues the fish bowl to the table."
    t0, t1 = 9.48, 10.68
    mp = (103.0, 3.5)
    gstage(t0, {"Teacher": (*mp, 0.0, 180)})
    GL = {"Upperarm.R": (62, 0, 12), "Lowerarm.R": (35, 0, 0), "Upperarm.L": (50, 0, -14), "Lowerarm.L": (40, 0, 0), "Uppertorso": (18, 0, 0), "Head": (16, 0, 0)}
    gest(T, F(t0), F(t1), [GL, mix(GL, {"Upperarm.R": (58, 0, 26)}), mix(GL, {"Upperarm.R": (62, 0, -2)})], every=7)
    set_face(T, F(t0), "Friendly Smile"); set_face(T, F(10.2), "Optimist")
    shot(t0, t1, ((101.4, 0.7, 1.55), (103.0, 2.75, 1.0)), ((101.55, 0.95, 1.5), (103.0, 2.75, 0.98)), lens=(28, 30), snap=(9.86, 42), fstop=2.8)
    # 10.68-11.82 "Then Sunday, ten o'clock," the living-room clock ticks onto ten
    t0, t1 = 10.68, 11.82
    day(t0)
    gstage(t0, {})
    shot(t0, t1, ((293.2, 1.55, 2.3), (293.2, 2.98, 2.35)), ((293.2, 1.75, 2.32), (293.2, 2.98, 2.35)), lens=(38, 42), fstop=4.0)


def s_tip():
    K1, K3, T, D = rig("Kid1"), rig("Kid3"), rig("Teacher"), rig("Dad")
    car = ob("ST_Car")
    cam = ((-13.5, -42.0, 6.5), (-1.0, -19.0, 2.0))
    # 11.82-12.24 "the whole town" street, still level (no snow yet)
    t0, t1 = 11.82, 12.24
    gstage(t0, {"Kid1": (-3.2, -21.6, ZL, 200), "Kid3": (0.8, -23.4, ZL, 170)})
    for a in (K1, K3): idle(a, F(t0), F(t1), {}, amp=0.6)
    set_face(K1, F(t0), "Default Roblox Face"); set_face(K3, F(t0), "Default Roblox Face")
    key_obj(car, F(t0), loc=(8.0, -30.6, 0.02), rot=(0, 0, D2R(90)))
    shot(t0, t1, cam, (Vector(cam[0]) + Vector((0.3, 0.6, 0)), cam[1]), lens=(26, 26), roll=(0, 0), fstop=8.0)
    # 12.24-12.92 "tips sideways, shakes," the world tilts; everyone slides
    t0, t1 = 12.24, 12.92
    gstage(t0, {"Kid1": (-3.2, -21.6, ZL, 200), "Kid3": (0.8, -23.4, ZL, 170)})
    for a, p1 in ((K1, (3.4, -22.3, ZL)), (K3, (7.2, -24.0, ZL))):
        bpy.context.scene.frame_set(F(t0))
        key_obj(a, F(t0) + 2, loc=tuple(a.location)); key_obj(a, F(t1) - 1, loc=p1)
        pose(a, F(t0), SHOCK); hold(a, F(t0) + 1, F(t1), SHOCK, amp=0.8)
        set_face(a, F(t0) + 2, "Absolutely Shocked")
    key_obj(car, F(t0) + 2, loc=(8.0, -30.6, 0.02), rot=(0, 0, D2R(90))); key_obj(car, F(t1) - 1, loc=(13.5, -31.2, 0.02), rot=(0, 0, D2R(70)))
    c0 = Vector(cam[0]) + Vector((0.3, 0.6, 0))
    shot(t0, t1, (c0, cam[1]), (c0 + Vector((0.2, 0.3, 0)), cam[1]), lens=(26, 27), roll=(-26, -30), fstop=8.0)
    shake(t0 + 0.2, t1, amp=0.25, rot=1.6, scale=0.9)
    # 12.92-13.38 "shakes," the kitchen: Mom + Dad cling to the table; the glued bowl doesn't budge
    t0, t1 = 12.92, 13.38
    gstage(t0, {"Teacher": (103.25, 3.5, 0.0, 190), "Dad": (102.35, 3.45, 0.0, 165)})
    CL = {"Upperarm.R": (70, 0, 10), "Lowerarm.R": (20, 0, 0), "Upperarm.L": (70, 0, -10), "Lowerarm.L": (20, 0, 0), "Uppertorso": (20, 0, 0)}
    for a in (T, D): gest(a, F(t0), F(t1), [CL, mix(CL, {"Uppertorso": (10, 0, 6)})], every=3)
    set_face(T, F(t0), "Aghast"); set_face(D, F(t0), "Concerned")
    shot(t0, t1, ((101.2, 0.55, 1.6), (102.7, 2.7, 1.05)), ((101.25, 0.65, 1.58), (102.7, 2.7, 1.05)), lens=(24, 24), roll=(-24, -24), fstop=4.0)
    shake(t0, t1, amp=0.05, rot=2.0, scale=0.7)
    # 13.38-14.24 "and the snow comes down." level again; the kids sit where they landed
    t0, t1 = 13.38, 14.24
    gstage(t0, {"Kid1": (3.4, -22.3, seat_z("Kid1", 3.4, -22.3), 160), "Kid3": (7.2, -24.0, seat_z("Kid3", 7.2, -24.0), 200)})
    for a in (K1, K3): pose(a, F(t0), mix(SIT_P, {"Head": (-20, 0, 0)})); hold(a, F(t0) + 1, F(t1), mix(SIT_P, {"Head": (-24, 0, 0)}), amp=0.4)
    set_face(K1, F(t0), "Default Roblox Face"); set_face(K3, F(t0), "Optimist")
    flakes(t0, (5, -27, 0))
    shot(t0, t1, ((8.6, -27.4, 1.3), (5.3, -22.9, 1.4)), ((8.5, -27.0, 1.3), (5.3, -22.9, 1.5)), lens=(22, 23), fstop=4.0)
    flakes(t1)


def s_grandma():
    Gm, N = rig("Grandma"), rig("Narrator")
    # 14.24-15.36 "Grandma never spills her tea." still tilting; Max slides past; she sips
    t0, t1 = 14.24, 15.36
    gstage(t0, {"Grandma": seat("Grandma", 287.65, -6.1, -90), "Narrator": (289.1, -8.9, 0.0, -70)})
    pose(Gm, F(t0), mix(SIT_P, SIP)); hold(Gm, F(t0) + 1, F(t1), mix(SIT_P, SIP, {"Head": (-8, 0, 0)}), amp=0.3)
    set_face(Gm, F(t0), "Don't Wake Me Up"); set_face(Gm, F(14.9), "Optimist")
    key_obj(N, F(t0), loc=(289.1, -8.9, 0.0), rot=(0, 0, D2R(-70))); key_obj(N, F(t1) - 1, loc=(289.3, -2.9, 0.0), rot=(0, 0, D2R(-110)))
    pose(N, F(t0), SHOCK); hold(N, F(t0) + 1, F(t1), SHOCK, amp=0.8); set_face(N, F(t0), "Absolutely Shocked")
    shot(t0, t1, ((291.3, -6.3, 1.05), (287.9, -6.05, 0.95)), ((291.1, -6.25, 1.03), (287.9, -6.05, 0.95)), lens=(26, 28), roll=(14, 16), fstop=2.8)
    shake(t0, t1, amp=0.03, rot=1.0, scale=0.8)


def s_questions():
    N = rig("Narrator")
    # 15.36-16.18 "I had questions."
    t0, t1 = 15.36, 16.18
    mp = (-1.6, -21.5)
    gstage(t0, {"Narrator": (*mp, ZS, 180)})
    pose(N, F(t0), CHIN); hold(N, F(t0) + 1, F(t1), CHIN, amp=0.3)
    set_face(N, F(t0), "Skeptic")
    flakes(t0, (-1.6, -24, 0))
    shot(t0, t1, ((-1.5, -23.3, 1.32), (-1.6, -21.5, 1.3)), ((-1.52, -23.1, 1.32), (-1.6, -21.5, 1.3)), lens=(36, 38), fstop=2.0)
    # 16.18-18.06 "Like why the sun turns off at night with a click." the sun over the rooftops... click.
    t0, t1 = 16.18, 18.06
    gstage(t0, {})
    flakes(t0)
    tgt = Vector((-1.0, -24.0, 1.2)) + (Vector(BULB) - Vector((-1.0, -24.0, 1.2))).normalized() * 60
    shot(t0, t1, ((-0.4, -25.5, 1.1), tuple(tgt)), ((-0.6, -25.0, 1.15), tuple(tgt)), lens=(24, 27), fstop=8.0)
    key_vis(ob("BULB_On"), F(17.64), False); key_vis(ob("BULB_Off"), F(17.64), True)
    day(17.64, night=True)
    # 18.06-19.62 "And why there's a giant thumbprint on the sky." Max looks up; the print hangs over town
    t0, t1 = 18.06, 19.62
    day(t0)
    key_vis(ob("BULB_On"), F(t0), True); key_vis(ob("BULB_Off"), F(t0), False)
    mp = (0.4, -37.3)
    gstage(t0, {"Narrator": (*mp, ZW, 180)})
    LOOK = {"Head": (-30, 0, 0), "Upperarm.R": (20, 0, 0), "Upperarm.L": (20, 0, 0)}
    pose(N, F(t0), LOOK); pose(N, F(18.68), mix(LOOK, POINT_UP)); hold(N, F(18.72), F(t1), mix(LOOK, POINT_UP), amp=0.3)
    set_face(N, F(t0), "Concerned"); set_face(N, F(18.7), "Disbelief")
    shot(t0, t1, ((0.7, -41.6, 0.35), (0.2, -28.0, 13.0)), ((0.7, -41.3, 0.38), (0.2, -28.0, 14.5)), lens=(17, 17), fstop=11.0)


def s_climb():
    N = rig("Narrator")
    L = ob("LADDER")
    # 19.62-20.94 "So I stacked every ladder in town" the tower vanishes into the sky
    t0, t1 = 19.62, 20.94
    K1, K2, D = rig("Kid1"), rig("Kid2"), rig("Dad")
    cam = (9.6, -31.6)
    gstage(t0, {"Narrator": (LX[0] - 0.7, LX[1] - 0.6, ZS, face_cheat((LX[0] - 0.7, LX[1] - 0.6), LX, cam, 0.7)),
                "Kid1": (6.2, -24.6, ZS, face_cheat((6.2, -24.6), LX, cam, 0.5)), "Dad": (0.6, -23.6, ZS, face_cheat((0.6, -23.6), LX, cam, 0.5)),
                "Kid2": (8.0, -23.0, ZS, face_cheat((8.0, -23.0), LX, cam, 0.5))})
    pose(N, F(t0), {"Upperarm.R": (120, 0, 20), "Lowerarm.R": (20, 0, 0)}); hold(N, F(t0) + 1, F(t1), {"Upperarm.R": (120, 0, 20), "Lowerarm.R": (20, 0, 0)}, amp=0.4)
    set_face(N, F(t0), "Daring")
    for a in (K1, K2, D): pose(a, F(t0), {"Head": (-30, 0, 0)}); hold(a, F(t0) + 1, F(t1), {"Head": (-32, 0, 0)}, amp=0.4)
    set_face(K1, F(t0), "Aghast"); set_face(K2, F(t0), "Disbelief"); set_face(D, F(t0), "Concerned")
    flakes(t0, (5, -27, 0))
    shot(t0, t1, ((cam[0], cam[1], 0.55), (3.6, -21.0, 14.0)), ((cam[0] - 0.2, cam[1] + 0.5, 0.6), (3.6, -21.0, 20.0)), lens=(17, 18), fstop=8.0)
    # 20.94-21.56 "and climbed." seen through the rungs
    t0, t1 = 20.94, 21.56
    gstage(t0, {"Narrator": (*MX, 1.1, 0)})
    climb(t0, t1, 1.1, 2.1)
    set_face(N, F(t0), "Daring")
    flakes(t0, (3.5, -19, 0))
    shot(t0, t1, ((3.55, -18.9, 2.55), (3.5, -21.3, 2.9)), ((3.55, -19.0, 3.15), (3.5, -21.3, 3.4)), lens=(26, 26), fstop=2.8)
    flakes(t1)
    # 21.56-22.30 "Past the birds."
    t0, t1 = 21.56, 22.30
    gstage(t0, {"Narrator": (*MX, 44.6, 0)})
    climb(t0, t1, 44.6, 45.6)
    set_face(N, F(t0), "Nervous")
    for i, (x0, y0, z0, x1, y1, z1, yaw) in enumerate(((0.5, -18.8, 46.6, 6.5, -19.6, 47.2, -90), (7.0, -20.2, 45.0, 1.5, -19.2, 45.8, 90),
                                                         (2.0, -17.0, 47.8, 6.0, -18.5, 48.2, -70), (5.6, -18.2, 44.0, 0.6, -18.8, 44.6, 100),
                                                         (3.0, -23.5, 47.0, 4.5, -23.0, 47.4, -90))):
        p = ob(f"PIG_{i}")
        key_obj(p, F(t0), loc=(x0, y0, z0), rot=(D2R(8), 0, D2R(yaw))); key_obj(p, F(t1) - 1, loc=(x1, y1, z1), rot=(D2R(-8), 0, D2R(yaw)))
        park(p, F(t1))
    shot(t0, t1, ((5.2, -17.2, 46.0), (3.5, -21.3, 45.9)), ((5.1, -17.4, 46.4), (3.5, -21.3, 46.5)), lens=(28, 30), fstop=4.0)
    # 22.30-23.10 "Past the clouds."
    t0, t1 = 22.30, 23.10
    gstage(t0, {"Narrator": (*MX, 82.0, 0)})
    climb(t0, t1, 82.0, 83.2)
    set_face(N, F(t0), "Joyous Surprise")
    c = ob("CLOUD_4")
    key_obj(c, 1, loc=(4, -16, 84)); key_obj(c, F(t0), loc=(10.5, -27.0, 82.0)); key_obj(c, F(t1) - 1, loc=(6.5, -27.0, 82.6)); linear(c, F(t0), F(t1) - 1)
    c2 = ob("CLOUD_0"); key_obj(c2, 1, loc=(-6, -14, 82)); key_obj(c2, F(t0), loc=(-5.5, -19.0, 80.0)); key_obj(c2, F(t1) - 1, loc=(-4.0, -19.0, 80.6)); linear(c2, F(t0), F(t1) - 1); key_obj(c2, F(t1), loc=(-6, -14, 82))
    key_obj(c, F(t1), loc=(4, -16, 84))
    shot(t0, t1, ((5.2, -16.2, 82.4), (3.5, -21.3, 83.0)), ((5.0, -16.4, 83.2), (3.5, -21.3, 83.9)), lens=(22, 23), fstop=5.6)
    # 23.10-24.22 "Until my head hit glass." bonk
    t0, t1 = 23.10, 24.22
    gstage(t0, {"Narrator": (*MX, 112.3, 0)})
    zb = LTOP - 0.02 - 1.28 * 1.0          # root height where his head meets the glass
    climb(t0, 23.62, 112.3, zb)
    key_obj(N, F(23.66), loc=(*MX, zb)); key_obj(N, F(23.75), loc=(*MX, zb - 0.12)); key_obj(N, F(t1) - 1, loc=(*MX, zb - 0.1))
    BONK = mix(CLING, {"Head": (14, 0, 0), "Uppertorso": (6, 0, 0)})
    pose(N, F(23.66), mix(CLING, {"Head": (-20, 0, 0)})); pose(N, F(23.72), BONK); hold(N, F(23.76), F(t1), BONK, amp=0.4)
    set_face(N, F(t0), "Daring"); set_face(N, F(23.68), "Aghast")
    shot(t0, t1, ((5.7, -17.2, 111.9), (3.5, -21.3, 113.7)), ((5.6, -17.4, 112.1), (3.5, -21.3, 114.0)), lens=(21, 22), snap=(23.66, 26), fstop=4.0)
    shake(23.66, 23.95, amp=0.06, rot=1.2, scale=0.5)
    # 24.22-25.12 "The sky was glass." from outside, looking down: his hand flat on the glass
    t0, t1 = 24.22, 25.12
    gstage(t0, {"Narrator": (*MX, zb - 0.1, 0)})
    UP = {"Head": (-60, 0, 0), "Upperarm.R": (175, 0, -6), "Lowerarm.R": (8, 0, 0), "Upperarm.L": (170, 0, 12), "Lowerarm.L": (10, 0, 0)}
    KNOCK = mix(UP, {"Lowerarm.R": (40, 0, 0)})
    pose(N, F(t0), UP); pose(N, F(24.42), KNOCK); pose(N, F(24.48), UP); pose(N, F(24.54), KNOCK); pose(N, F(24.6), UP); hold(N, F(24.62), F(t1), UP, amp=0.3)
    set_face(N, F(t0), "Disbelief")
    shot(t0, t1, ((3.65, -19.3, 117.2), (3.5, -21.2, 114.0)), ((3.64, -19.45, 117.0), (3.5, -21.2, 114.0)), lens=(32, 34), fstop=5.6)


def s_reveal():
    N, S = rig("Narrator"), rig("Sister")
    zb = LTOP - 0.02 - 1.28 - 0.1
    # 25.12-26.50 "On the other side was a giant bedroom." looking out of the globe
    t0, t1 = 25.12, 26.50
    gstage(t0, {})
    shot(t0, t1, ((8.0, -24.0, 112.4), (-330, 230, 120)), ((8.0, -23.8, 112.4), (-260, 260, 135)), lens=(14, 15), fstop=16.0)
    # 26.50-27.68 "A giant girl was holding us." Max small in front, her face filling the glass
    t0, t1 = 26.50, 27.68
    giant("Sister", t0, GS)
    gstage(t0, {"Narrator": (*MX, zb, 180)})
    pose(N, F(t0), mix(SHOCK, {"Head": (-8, 0, 0)})); hold(N, F(t0) + 1, F(t1), SHOCK, amp=0.4)
    set_face(N, F(t0), "Absolutely Shocked"); set_face(S, F(t0), "Smiling Girl")
    hc, fw, rt = head_world("Sister", t0 + 0.3)
    tg = Vector((3.4, -23.7, 113.7)).lerp(hc, 0.55)
    shot(t0, t1, ((3.4, -23.7, 113.7), tuple(tg)), ((3.4, -23.5, 113.75), tuple(tg + Vector((0, 0, 4)))), lens=(15, 16), fstop=16.0)
    # 27.68-28.34 "We were a snow globe." wide in the giant room
    t0, t1 = 27.68, 28.34
    gstage(t0, {})
    show(ob("BIGFLAKES"), t0, 35.22)
    shot(t0, t1, ((-1150, -1650, 330), (0, 20, 40)), ((-1080, -1560, 320), (0, 20, 40)), lens=(30, 32), fstop=22.0)
    # 28.34-29.04 "She smiled," her face, close
    t0, t1 = 28.34, 29.04
    gstage(t0, {})
    set_face(S, F(t0), "Smiling Girl"); set_face(S, F(28.78), "Mischievous")
    hc, fw, rt = head_world("Sister", t0 + 0.2)
    c0 = hc + fw * 430 - rt * 150 + Vector((0, 0, -20))
    shot(t0, t1, (tuple(c0), tuple(hc)), (tuple(c0 + (hc - c0) * 0.07), tuple(hc)), lens=(44, 46), fstop=22.0)
    # 29.04-29.78 "and she shook." the whole globe rattles, snow whirls
    t0, t1 = 29.04, 29.78
    gstage(t0, {}, hold_g=False)
    SH = [mix(HOLDG, {"Uppertorso": (12, 0, 8), "Upperarm.R": (85, 0, 40)}), mix(HOLDG, {"Uppertorso": (4, 0, -8), "Upperarm.L": (73, 0, -40)})]
    gest(S, F(t0), F(31.04), SH, every=3)
    set_face(S, F(t0), "Super Happy Joy")
    b = ob("BIGFLAKES")
    key_obj(b, F(t0), rot=(0, 0, 0)); key_obj(b, F(31.04), rot=(D2R(10), D2R(-8), D2R(400))); linear(b, F(t0), F(31.04))
    shot(t0, t1, ((-640, -860, 210), (0, 0, 60)), ((-620, -830, 205), (0, 0, 60)), lens=(30, 30), fstop=22.0)
    shake(t0, t1, amp=6.0, rot=1.8, scale=0.8)
    # 29.78-31.04 "I hung on to the ladder" inside the storm
    t0, t1 = 29.78, 31.04
    gstage(t0, {"Narrator": (*MX, zb - 0.55, 0)}, hold_g=False)
    HANG = [mix(CLING, {"Upperleg.R": (40, 0, -30), "Upperleg.L": (10, 0, 20), "Head": (-10, 0, 0)}),
            mix(CLING, {"Upperleg.R": (-10, 0, 25), "Upperleg.L": (35, 0, -35), "Head": (-4, 0, 0)})]
    gest(N, F(t0), F(t1), HANG, every=4)
    set_face(N, F(t0), "Absolutely Shocked")
    flakes(t0, (MX[0], MX[1], zb - 12), spin=-540, t1=t1)
    shot(t0, t1, ((5.5, -18.5, 112.6), (3.5, -21.3, 112.6)), ((5.4, -18.7, 112.7), (3.5, -21.3, 112.6)), lens=(24, 25), fstop=4.0)
    shake(t0, t1, amp=0.18, rot=2.2, scale=0.9)
    flakes(t1)
    # 31.04-32.02 "and read the calendar on her wall." he squints out past us
    t0, t1 = 31.04, 32.02
    gstage(t0, {"Narrator": (*MX, zb - 0.1, 0)})
    pose(N, F(t0), mix(CLING, {"Head": (-6, 0, 10)})); hold(N, F(t0) + 1, F(t1), mix(CLING, {"Head": (-6, 0, 14)}), amp=0.3)
    set_face(N, F(t0), "Skeptic")
    shot(t0, t1, ((3.62, -19.95, 114.32), (3.5, -21.35, 114.12)), ((3.62, -20.05, 114.3), (3.5, -21.35, 114.12)), lens=(30, 32), fstop=2.8)
    # 32.02-33.46 "Sunday: shake the snow globe."
    t0, t1 = 32.02, 33.46
    gstage(t0, {})
    shot(t0, t1, ((560, 230, 400), (560, 999, 395)), ((560, 330, 405), (560, 999, 400)), lens=(48, 52), fstop=22.0)
    # 33.46-35.22 "Monday: give the old one to my little brother."
    t0, t1 = 33.46, 35.22
    gstage(t0, {})
    shot(t0, t1, ((560, 330, 330), (560, 999, 308)), ((560, 400, 320), (560, 999, 305)), lens=(44, 47), fstop=22.0)


def s_brother():
    N, S, B = rig("Narrator"), rig("Sister"), rig("Brother")
    zb = LTOP - 0.02 - 1.28 - 0.1
    # 35.22-36.26 "Her little brother is one." he toddles up to the desk, beaming
    t0, t1 = 35.22, 36.26
    giant("Brother", t0, BS)
    bp = (-560.0, -60.0); cam = (-760, -1350)
    gstage(t0, {"Brother": (*bp, FLOOR, face_cheat(bp, (0, -27), cam, 0.5))})
    BB = {"Upperarm.R": (100, 0, 20), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (100, 0, -20), "Lowerarm.L": (30, 0, 0), "Head": (-6, 0, 0)}
    gest(B, F(t0), F(t1), [BB, mix(BB, {"Upperarm.R": (120, 0, 30), "Head": (-10, 0, 10)})], every=7)
    set_face(B, F(t0), "Super Happy Joy"); set_face(S, F(t0), "Smiling Girl")
    shot(t0, t1, ((cam[0], cam[1], 120), (-330, -20, -10)), ((cam[0] + 40, cam[1] + 60, 115), (-330, -20, -10)), lens=(30, 32), fstop=22.0)
    LICK = {"Head": (-8, 0, 0), "Upperarm.R": (150, 0, 20), "Upperarm.L": (150, 0, -20)}
    nrm = Vector((-0.55, 0.35, 0.76)).normalized()
    loc, rot = giant_head_at("Brother", BS, nrm, 56)
    # 36.26-37.06 "He licks everything." from inside: his giant face pressed to the sky, tongue out
    t0, t1 = 36.26, 37.06
    gstage(t0, {"Narrator": (*MX, zb, 180), "Brother": (*loc, 0)})
    key_obj(B, F(t0), loc=loc, rot=rot)
    pose(B, F(t0), LICK); hold(B, F(t0) + 1, F(END_T), LICK, amp=0.5)
    set_face(B, F(t0), "Laughing Fun Face")
    gp = GC + nrm * 95
    shot(t0, t1, ((34.0, -62.0, 24.0), tuple(gp)), ((31.0, -58.0, 26.0), tuple(gp)), lens=(16, 17), fstop=16.0)
    # 37.06-END Max at the top of the ladder, that huge mouth right behind him
    t0, t1 = 37.06, END_T
    hc, fw, rt = head_world("Brother", t0 + 0.05)
    stud = sc_of("Brother") * BS; upf = rt.cross(fw).normalized()
    mouth = hc + fw * 0.6 * stud - upf * 0.22 * stud
    mh = Vector((MX[0], MX[1], zb + 1.05))
    cam = mh + (mh - mouth).normalized() * 2.4
    if (cam - GC).length > GR - 0.6: cam = GC + (cam - GC).normalized() * (GR - 0.6)
    gstage(t0, {"Narrator": (*MX, zb, yaw_to2(MX, (cam.x, cam.y))), "Brother": (*loc, 0)})
    key_obj(B, F(t0), loc=loc, rot=rot)
    pose(N, F(t0), SHOCK); hold(N, F(t0) + 1, F(t1), mix(SHOCK, {"Uppertorso": (-12, 0, 0)}), amp=0.5)
    set_face(N, F(t0), "Absolutely Shocked"); set_face(N, F(37.7), "Aghast")
    tg = mh + (mouth - mh) * 0.2
    shot(t0, t1, (tuple(cam), tuple(tg)), (tuple(cam + (mh - cam) * 0.12), tuple(tg)), lens=(20, 22), fstop=5.6)


def tongue_track():
    """tongue on the giant brother's head; flicks while he licks"""
    tg = ob("TONGUE")
    attach(tg, "Brother", "Head", (0, -0.5, 0.42), (0, 0, 0))
    tg.scale = (1, 1, 1)
    for m in meshes(tg): key_vis(m, 1, False)
    show(tg, 36.26)
    f0, f1 = F(36.26), F(END_T); f = f0; s = 1
    while f <= f1:
        key_obj(tg, f, rot=(D2R(35 + 20 * s), 0, D2R(12 * s)), scale=(1.0, 1.5 + 0.3 * (s > 0), 1.0)); f += 5; s = -s


# ====================================================================== build
def snow_init():
    f = 1
    # leftovers of the earlier films: never seen here
    for cn in ("PARTY_K", "PAWPROPS", "PAW_STREET", "PAW_FX", "INSERT_PAW", "SET_Junk", "SET_Bed", "SET_Class", "SET_School", "YARD",
               "SET_Court", "SET_Store", "PIGEON_A", "PIGEON_B", "PROPS"):
        for m in coll_meshes(cn): key_vis(m, f, False)
    for nm in ("CL_Rain", "MAIL_Puddle", "Coach_Acc_607702162"):
        if bpy.data.objects.get(nm): key_vis(ob(nm), f, False)
    for m in meshes(ob("CLOUD_ROOT")): key_vis(m, f, False)
    # interiors vanish once we leave town for the sky (they sit outside the globe)
    for cn in ("SET_Kitchen", "SET_Living"):
        for m in coll_meshes(cn): key_vis(m, f, True); key_vis(m, F(19.62), False)
    # snow cover: Sunday shots + after it falls again
    for nm in ("SN_Ground", "SN_Lawn", "SN_PorchRoof"):
        key_vis(ob(nm), f, True); key_vis(ob(nm), F(7.30), False); key_vis(ob(nm), F(13.38), True)
    for nm in ("SNOWMAN", "JULY"):
        show(ob(nm), 0.0); hide(ob(nm), 7.30, 13.38)
    show(ob("TRUCK"), 0.0, 7.30)
    hide(ob("LADDER"), 0.0, 19.62)
    hide(ob("GLOBE_Glass"), 0.0, 23.10)
    for nm in ("GLOBE_Base", "GLOBE_Trim", "GLOBE_Foot"): hide(ob(nm), 0.0, 25.12)
    for m in coll_meshes("GIANT_ROOM"):
        if m.name.startswith("BULB_"): continue
        key_vis(m, f, False); key_vis(m, F(25.12), True)
    key_vis(ob("BULB_On"), f, True); key_vis(ob("BULB_Off"), f, False)
    hide(ob("BIGFLAKES"), 0.0)
    key_vis(ob("THUMB"), f, True); key_vis(ob("THUMB"), F(25.12), False)
    for i in range(5): park(ob(f"PIG_{i}"), f)
    park(ob("FLAKES"), f)
    cy = ob("FLAKES_Cyc"); key_obj(cy, 1, loc=(0, 0, 0)); key_obj(cy, 401, loc=(0, 0, -20))
    for fc in fcurves(cy):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    # fish circles its bowl all film
    fi = ob("FB_Fish"); key_obj(fi, 1, rot=(0, 0, 0)); key_obj(fi, F(END_T), rot=(0, 0, D2R(360 * 9))); linear(fi, 1, F(END_T))
    # the clock: 9:59 -> 10:00 on "ten"
    h, m = ob("CLOCK_H"), ob("CLOCK_M")
    key_obj(h, 1, rot=(0, D2R(299.5), 0)); key_obj(m, 1, rot=(0, D2R(354), 0))
    key_obj(h, F(11.15) - 1, rot=(0, D2R(299.5), 0)); key_obj(m, F(11.15) - 1, rot=(0, D2R(354), 0))
    key_obj(h, F(11.15) + 1, rot=(0, D2R(300), 0)); key_obj(m, F(11.15) + 1, rot=(0, D2R(361), 0)); key_obj(m, F(11.15) + 3, rot=(0, D2R(360), 0))
    # attachments (props work in metres on normal-size rigs)
    def att(o, n, bone, off, rot=(0, 0, 0)):
        attach(o, n, bone, off, rot); k = 1 / sc_of(n); o.scale = (k, k, k)
    att(ob("MAIL_Cap"), "Coach", "Head", (0, 0, 1.47))
    att(ob("MAIL_Bag"), "Coach", "Hips", (1.3, 0, 0.1))
    for nm in ("MAIL_Cap", "MAIL_Bag"):
        for mm in meshes(ob(nm)): key_vis(mm, f, False)
        show(ob(nm), 5.00, 6.26)
    att(ob("HAMMER"), "Dad", "Hand.R", (0, 0.42, 0.05), (-90, 0, 0)); hide(ob("HAMMER"), 0.0); show(ob("HAMMER"), 7.30, 9.48)
    att(ob("GLUE"), "Teacher", "Hand.R", (0, 0.42, 0.05), (90, 0, 0)); hide(ob("GLUE"), 0.0); show(ob("GLUE"), 9.48, 10.68)
    att(ob("TEACUP"), "Grandma", "Hand.R", (0, 0.42, 0.1), (-90, 0, 0)); hide(ob("TEACUP"), 0.0); show(ob("TEACUP"), 14.24, 15.36)
    att(ob("BOWL_S"), "Kid1", "Hand.R", (0.6, 0.42, 0.1), (-90, 0, 0)); hide(ob("BOWL_S"), 0.0); show(ob("BOWL_S"), 3.82, 5.00)
    hide(ob("SLED"), 0.0); show(ob("SLED"), 5.00, 6.26); park(ob("SLED"), f)
    tongue_track()
    # giants start at normal size (off stage)
    giant("Sister", 0.0, 1.0); giant("Brother", 0.0, 1.0)


def build_snow():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); CAM.data.clip_end = 9000
    snow_init()
    s_sunday(); s_saturday(); s_tip(); s_grandma(); s_questions(); s_climb(); s_reveal(); s_brother()
    finalize_cuts(); const_lights()
    for n in ("Sister", "Brother"):
        for fc in fcurves(rig(n)):
            if fc.data_path == "scale":
                for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
