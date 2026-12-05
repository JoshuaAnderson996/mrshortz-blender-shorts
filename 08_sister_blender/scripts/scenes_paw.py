"""
scenes_paw.py: "In this town, nobody makes WISHES" (the monkey paw), every shot timed to 13_paw/audio/narration_words.json.
exec after: my_chars, world_my, world_whistle, world_gremlin, world_court, world_paw, anim_core, autocam2, scenes, scenes2.
build_paw() -> REPORT
Cast: Narrator = Max, Grandma = the junk-shop "old lady" (a monkey), Coach = the soaking mailman, Bully + Kid1 (his target),
Teacher, Sister (birthday girl), Kid2/Kid3/Brother = town kids.
"""
import bpy, math, random
from mathutils import Vector, Matrix

END_T = 42.20
REPORT = []
D2R = math.radians
ZL, ZW, ZY = 0.29, 0.14, 0.005
G_AT = (JX + 0.3, 5.75)         # the old lady behind her counter
M_AT = (JX + 1.0, 4.05)          # Max at the counter (front-right)
CAM2 = ((JX - 0.7, 2.3, 1.7), (JX + 0.9, 4.84, 1.22))   # the counter two-shot
CURL = (16.40, 22.98, 28.62)    # the three finger curls ("curled")

HOLDP = {"Upperarm.R": (45, 0, 10), "Lowerarm.R": (55, 0, 0)}                     # paw held at chest
WISH = {"Upperarm.R": (168, 0, -4), "Lowerarm.R": (6, 0, 0), "Head": (-12, 0, 0)}  # paw held high
BEHIND = {"Upperarm.L": (-30, 0, -12), "Lowerarm.L": (8, 0, 0)}                    # left "hand" kept out of sight
EAT = {"Upperarm.R": (42, 0, 18), "Lowerarm.R": (112, 0, 0)}
SIT_P = {"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0), "Upperleg.L": (90, 0, 0), "Lowerleg.L": (-90, 0, 0)}
MOUTH = {"Upperarm.R": (48, 0, 26), "Lowerarm.R": (118, 0, 0), "Upperarm.L": (48, 0, -26), "Lowerarm.L": (118, 0, 0)}
EYES = {"Upperarm.R": (60, 0, 22), "Lowerarm.R": (128, 0, 0), "Upperarm.L": (60, 0, -22), "Lowerarm.L": (128, 0, 0), "Head": (6, 0, 0)}
DANGLE = {"Upperarm.R": (80, 0, 0), "Lowerarm.R": (8, 0, 0), "Upperarm.L": (80, 0, 0), "Lowerarm.L": (8, 0, 0), "Head": (-6, 0, 0)}
RAP = [{"Upperarm.R": (100, 0, -30), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (30, 0, 10), "Head": (-6, 0, 8)},
       {"Upperarm.R": (75, 0, -45), "Lowerarm.R": (90, 0, 0), "Upperarm.L": (45, 0, 25), "Lowerarm.L": (40, 0, 0), "Head": (4, 0, -8)}]
SHEEP = {"Upperarm.R": (150, 0, 12), "Lowerarm.R": (125, 0, 0), "Head": (8, 0, 6), "Uppertorso": (6, 0, 0)}


def ob(n): return bpy.data.objects[n]


_walk_core = walk


def walk(arm, f0, f1, p0, p1, **kw):
    """anim_core.walk, ending one frame early so the end key never sits on the next cut."""
    return _walk_core(arm, f0, f1 - 1, p0, p1, **kw)


def sc_of(n): return 0.27 * CAST[n]["scale"]


def face_cheat(src, dst, cam, k=0.45):
    return ang_lerp(yaw_to2(src, dst), yaw_to2(src, cam), k)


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


def meshes(o, skip=()):
    return [c for c in [o] + list(o.children_recursive) if c.type == 'MESH' and not c.name.startswith(skip)]


def show(o, t0, t1=None, skip=()):
    for m in meshes(o, skip):
        key_vis(m, F(t0), True)
        if t1 is not None: key_vis(m, F(t1), False)


def park(o, f=1):
    key_obj(o, f, loc=(0, 900, -50))


# ---------------------------------------------------------------- lighting
def state(t, night=False, bed=1.0):
    f = F(t)
    set_night(f, night)
    for n, e in (("LT_BedA", 140.0), ("LT_BedB", 70.0)):
        L = ob(n).data; L.energy = e * bed; L.keyframe_insert("energy", frame=f)


def const_lights():
    ids = [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT']
    for idb in ids:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


# ---------------------------------------------------------------- the paw
def curl_to(paw, f, amt):
    """amt = (a0, a1, a2) curl amounts 0..1 for the three fingers"""
    for i, a in enumerate(amt):
        key_obj(ob(f"{paw}_F{i}a"), f, rot=(D2R(78 * a), 0, D2R(-6 * a * (i - 1))))
        key_obj(ob(f"{paw}_F{i}b"), f, rot=(D2R(88 * a), 0, 0))


def paw_track(paw, curls=CURL, start=0):
    """key the three curls (with a snap + overshoot) at the given times; start = fingers already curled at frame 1"""
    st = [1.0 if i < start else 0.0 for i in range(3)]
    curl_to(paw, 1, st)
    for i, t in enumerate(curls):
        if i < start: continue
        f = F(t)
        curl_to(paw, f - 1, st)
        st2 = list(st); st2[i] = 1.12; curl_to(paw, f + 3, st2)
        st[i] = 1.0; curl_to(paw, f + 6, st)


def stump_world(t):
    sc = bpy.context.scene; sc.frame_set(F(t)); bpy.context.view_layer.update()
    return ob("MK_Stump").matrix_world.translation.copy()


# ---------------------------------------------------------------- characters
def hover(n, t0, t1, x, y, z, yaw, rx=0.0, amp=0.012, every=6):
    """root bobs gently around (x, y, z): Max's two-inch flight"""
    a = rig(n); f0, f1 = F(t0), F(t1) - 1; f = f0; s = 1
    while f <= f1:
        key_obj(a, f, loc=(x, y, z + amp * s), rot=(D2R(rx), 0, D2R(yaw)))
        f += every; s = -s
    return a


def seat(n, x, y, yaw=0, top=1.3):
    return (x, y, seat_z(n, x, y, top), yaw)


def max_hold(f, extra=None):
    pose(rig("Narrator"), f, mix(HOLDP, extra or {}))


# ---------------------------------------------------------------- props built here
def build_local_props():
    C = prop_coll()
    if not bpy.data.objects.get("BANANA"):
        b = empty(C, "BANANA", (0, 0, 0)); y = mat("#f2d43a", 0.55); br = mat("#5a4020", 0.8)
        for i in range(5):
            a = D2R(-40 + i * 20); r = 0.16
            ch(tri_cyl(C, f"BANANA_{i}", 0.028 - abs(i - 2) * 0.004, 0.07, (r * math.sin(a), 0, r * (1 - math.cos(a))), y, n=8, rot=(0, math.degrees(a) + 90, 0)), b)
        ch(tri_cyl(C, "BANANA_T", 0.012, 0.03, (0.16 * math.sin(D2R(-52)), 0, 0.16 * (1 - math.cos(D2R(-52)))), br, n=6, rot=(0, 38, 0)), b)
    if not bpy.data.objects.get("SUITCASE"):
        s = empty(C, "SUITCASE", (0, 0, 0))
        ch(box(C, "SUITCASE_B", (0.15, 0.4, 0.56), (0, 0.32, 0), mat("#b0443a", 0.55), 0.03), s)
        ch(box(C, "SUITCASE_H", (0.03, 0.05, 0.16), (0, 0.1, 0), mat("#2a2a2a", 0.5), 0.01), s)
        ch(box(C, "SUITCASE_S", (0.152, 0.05, 0.4), (0, 0.4, 0), mat("#f2d43a", 0.5), 0.0), s)


# ====================================================================== SHOTS
def s_rules():
    # 0.00-0.74 "In this town, nobody makes wishes." the NO WISHING sign on our street
    t0, t1 = 0.0, 0.74
    state(t0)
    stage(t0, {})
    shot(t0, t1, ((5.42, -31.5, 0.95), (5.6, -27.8, 1.9)), ((5.45, -31.0, 1.0), (5.6, -27.8, 1.95)), lens=(34, 38), fstop=5.6)
    # 0.74-1.66 the birthday: nobody dares close their eyes
    t0, t1 = 0.74, 1.66
    S, B, K2, K3 = rig("Sister"), rig("Brother"), rig("Kid2"), rig("Kid3")
    cam = (102.55, 4.7)
    stage(t0, {"Sister": seat("Sister", 102.65, 1.48, 0), "Brother": seat("Brother", 103.35, 1.48, -8),
               "Kid2": (101.85, 2.15, 0.0, face_cheat((101.85, 2.15), (103.0, 2.5), cam)),
               "Kid3": (101.8, 1.3, 0.0, face_cheat((101.8, 1.3), (103.0, 2.5), cam, 0.6))})
    for a in (S, B): pose(a, F(t0), SIT_P); hold(a, F(t0) + 1, F(2.44), SIT_P, amp=0.4)
    pose(K3, F(t0), MOUTH); hold(K3, F(t0) + 1, F(t1), MOUTH, amp=0.3)
    idle(K2, F(t0), F(t1), {"Upperarm.R": (20, 0, 10), "Upperarm.L": (20, 0, -10)}, amp=0.5)
    set_face(S, F(t0), "Smiling Girl"); set_face(B, F(t0), "Nervous"); set_face(K2, F(t0), "Concerned"); set_face(K3, F(t0), "Nervous")
    shot(t0, t1, ((102.5, 4.75, 1.38), (102.6, 2.0, 0.92)), ((102.52, 4.5, 1.35), (102.6, 2.0, 0.92)), lens=(24, 25), fstop=4.0)
    # 1.66-2.44 "Not on candles." she blows them out, eyes wide open, no wish
    t0, t1 = 1.66, 2.44
    pose(S, F(t0), SIT_P); pose(S, F(1.88), mix(SIT_P, {"Uppertorso": (16, 0, 0), "Head": (4, 0, 0)}))
    pose(S, F(2.12), mix(SIT_P, {"Uppertorso": (2, 0, 0), "Head": (-4, 0, 0)}))
    set_face(S, F(t0), "Mischievous"); set_face(S, F(2.1), "Know It All Grin")
    for i in range(5): key_vis(ob(f"PK_Flame{i}"), 1, True); key_vis(ob(f"PK_Flame{i}"), F(2.0) + (i % 2), False)
    shot(t0, t1, ((102.66, 3.42, 1.06), (102.68, 1.75, 0.98)), ((102.66, 3.24, 1.05), (102.68, 1.75, 0.98)), lens=(30, 32), fstop=2.8)
    # 2.44-3.42 "Not on shooting stars." night lawn, a star streaks past; they cover their eyes
    t0, t1 = 2.44, 3.42
    state(t0, night=True)
    K1 = rig("Kid1"); cam = (-1.9, -23.6)
    stage(t0, {"Kid1": (-2.6, -19.6, ZL, 172), "Kid2": (-1.2, -19.8, ZL, 190)})
    for a in (K1, K2):
        pose(a, F(t0), {"Head": (-28, 0, 0)}); pose(a, F(2.86), {"Head": (-30, 0, 0)}); pose(a, F(2.98), EYES); hold(a, F(3.0), F(t1), EYES, amp=0.3)
    set_face(K1, F(t0), "Joyous Surprise"); set_face(K2, F(t0), "Joyous Surprise"); set_face(K1, F(2.96), "Nervous"); set_face(K2, F(2.96), "Nervous")
    st = ob("STAR")
    key_obj(st, F(2.5), loc=(-30, 26, 17), rot=(0, D2R(12), 0), scale=(5, 5, 5))
    key_obj(st, F(3.3), loc=(26, 26, 10), rot=(0, D2R(12), 0), scale=(5, 5, 5)); linear(st, F(2.5), F(3.3))
    park(st, F(3.34))
    shot(t0, t1, ((-1.9, -23.7, 0.55), (-1.9, -17.0, 3.0)), ((-1.9, -23.4, 0.57), (-1.9, -17.0, 3.0)), lens=(21, 22), fstop=4.0)
    state(t1)


def s_townsfolk():
    # 3.42-4.82 "The mailman is always soaking wet." his own raincloud on a sunny street
    t0, t1 = 3.42, 4.82
    M = rig("Coach")
    stage(t0, {"Coach": (-6.6, -27.8, ZW, -90)})
    walk(M, F(t0), F(t1), (-6.6, -27.8, ZW), (-4.7, -27.8, ZW))
    set_face(M, F(t0), "Sad"); set_face(M, F(4.1), "Mildly Irritated Face")
    pd = ob("MAIL_Puddle"); key_obj(pd, F(t0), loc=(-6.6, -27.8, 0.146)); key_obj(pd, F(t1) - 1, loc=(-4.7, -27.8, 0.146)); linear(pd, F(t0), F(t1))
    park(pd, F(t1))
    shot(t0, t1, ((-2.3, -30.0, 1.5), (-5.4, -27.8, 1.45)), ((-2.6, -29.8, 1.5), (-4.9, -27.8, 1.5)), lens=(30, 34), snap=(4.12, 40), fstop=2.8)
    # 4.82-6.38 "The bully only talks in rhymes." school yard; he raps every insult
    t0, t1 = 4.82, 6.38
    Bu, K1 = rig("Bully"), rig("Kid1"); cam = (0.35, 199.8); bp, kp = (0.9, 203.2), (-0.35, 202.6)
    stage(t0, {"Bully": (*bp, ZY, face_cheat(bp, kp, cam)), "Kid1": (*kp, ZY, face_cheat(kp, bp, cam))})
    gest(Bu, F(t0), F(t1), RAP, every=6, hip=0.06)
    pose(K1, F(t0), {"Upperarm.R": (30, 0, 20), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (30, 0, -20), "Lowerarm.L": (60, 0, 0)})
    hold(K1, F(t0) + 1, F(t1), {"Upperarm.R": (30, 0, 20), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (30, 0, -20), "Lowerarm.L": (60, 0, 0)}, amp=0.4)
    set_face(Bu, F(t0), "Meanie"); set_face(Bu, F(5.5), "Smug"); set_face(K1, F(t0), "Nervous"); set_face(K1, F(5.8), "Skeptic")
    shot(t0, t1, ((0.35, 199.75, 1.35), (0.3, 202.9, 1.05)), ((0.38, 200.15, 1.33), (0.35, 202.9, 1.1)), lens=(27, 28), snap=(5.62, 36), fstop=2.8)


def s_shop():
    Gm = rig("Grandma")
    # 6.38-7.30 "And the old lady at the junk shop" she watches from her doorway
    t0, t1 = 6.38, 7.30
    stage(t0, {"Grandma": (JX + 1.4, 0.55, ZW, 180)})
    pose(Gm, F(t0), mix(BEHIND, EAT)); hold(Gm, F(t0) + 1, F(t1), mix(BEHIND, EAT), amp=0.4)
    set_face(Gm, F(t0), "Friendly Smile")
    shot(t0, t1, ((JX - 0.6, -10.2, 1.5), (JX - 0.6, 0.0, 2.3)), ((JX - 0.55, -8.9, 1.55), (JX - 0.55, 0.0, 2.25)), lens=(27, 29), fstop=8.0)
    # 7.30-8.86 "never takes her left hand out of her pocket." inside, chewing a banana; the left arm never comes round
    t0, t1 = 7.30, 8.86
    gp = (JX - 1.6, 3.2)
    stage(t0, {"Grandma": (*gp, ZW, yaw_to2(gp, (JX - 1.2, 0.8)))})
    gest(Gm, F(t0), F(t1), [mix(BEHIND, EAT), mix(BEHIND, {"Upperarm.R": (30, 0, 10), "Lowerarm.R": (70, 0, 0)}), mix(BEHIND, EAT)], every=11)
    set_face(Gm, F(t0), "Friendly Smile"); set_face(Gm, F(8.3), "Sly Guy Face")
    shot(t0, t1, ((JX - 1.15, 0.85, 1.3), (JX - 1.6, 3.2, 1.2)), ((JX - 0.95, 1.25, 1.1), (JX - 1.35, 3.25, 0.95)), lens=(30, 34), snap=(7.78, 44), fstop=2.8)
    # 8.86-10.12 "In her window sat a monkey paw." from the sidewalk
    t0, t1 = 8.86, 10.12
    stage(t0, {})
    shot(t0, t1, ((JX - 2.3, -2.7, 1.2), (JX - 2.4, 0.6, 0.95)), ((JX - 2.33, -1.8, 1.1), (JX - 2.4, 0.6, 0.93)), lens=(30, 38), fstop=4.0)
    # 10.12-10.82 "Three fingers." macro; one finger twitches
    t0, t1 = 10.12, 10.82
    f = F(10.36); curl_to("PAW_W", f - 1, (0, 0, 0)); curl_to("PAW_W", f + 2, (0, 0.18, 0)); curl_to("PAW_W", f + 6, (0, 0, 0))
    shot(t0, t1, ((JX - 2.36, -0.42, 1.08), (JX - 2.4, 0.62, 0.92)), ((JX - 2.38, -0.3, 1.06), (JX - 2.4, 0.62, 0.92)), lens=(44, 48), fstop=4.0)
    # 10.82-11.60 "Three wishes." Max's face at the window, seen from inside past the paw
    t0, t1 = 10.82, 11.60
    N = rig("Narrator")
    stage(t0, {"Narrator": (JX - 2.4, -0.62, ZW, 0)})
    P = {"Upperarm.R": (130, 0, -18), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (130, 0, 18), "Lowerarm.L": (40, 0, 0), "Head": (6, 0, 0)}
    pose(N, F(t0), P); hold(N, F(t0) + 1, F(t1), P, amp=0.4)
    set_face(N, F(t0), "Joyous Surprise")
    shot(t0, t1, ((JX - 2.45, 2.05, 1.08), (JX - 2.4, -0.6, 1.28)), ((JX - 2.44, 1.8, 1.1), (JX - 2.4, -0.6, 1.28)), lens=(33, 35), fstop=2.0)
    # 11.60-13.76 '"Every wish comes true," she said. "Just wrong."' low across the counter; she leans in on "Just wrong"
    t0, t1 = 11.60, 13.76
    stage(t0, {"Grandma": (*G_AT, ZW, 180)})
    pose(Gm, F(t0), BEHIND); pose(Gm, F(12.5), mix(BEHIND, {"Upperarm.R": (70, 0, -10), "Lowerarm.R": (40, 0, 0)}))
    pose(Gm, F(13.05), BEHIND); pose(Gm, F(13.2), mix(BEHIND, {"Uppertorso": (20, 0, 0), "Head": (-12, 0, 0)}))
    hold(Gm, F(13.25), F(t1), mix(BEHIND, {"Uppertorso": (20, 0, 0), "Head": (-12, 0, 0)}), amp=0.3)
    set_face(Gm, F(t0), "Friendly Smile"); set_face(Gm, F(13.12), "Sinister")
    shot(t0, t1, ((G_AT[0] - 0.15, 4.15, 1.12), (G_AT[0], 6.0, 1.5)), ((G_AT[0] - 0.12, 4.25, 1.13), (G_AT[0], 6.0, 1.45)), lens=(26, 28), snap=(13.12, 42), fstop=2.8)
    # 13.76-14.88 "I bought it for three dollars." the deal across the counter, three bills
    t0, t1 = 13.76, 14.88
    cam = CAM2[0][:2]
    stage(t0, {"Grandma": (*G_AT, ZW, face_cheat(G_AT, M_AT, cam, 0.5)), "Narrator": (*M_AT, ZW, face_cheat(M_AT, G_AT, cam, 0.55))})
    pose(N, F(t0), {"Upperarm.R": (20, 0, 0)}); pose(N, F(14.1), {"Upperarm.R": (78, 0, 4), "Lowerarm.R": (10, 0, 0)})
    pose(N, F(14.45), {"Upperarm.R": (30, 0, 0)}); pose(N, F(t1) - 1, {"Upperarm.R": (20, 0, 0)})
    pose(Gm, F(t0), BEHIND); pose(Gm, F(14.5), mix(BEHIND, {"Upperarm.R": (75, 0, 0), "Lowerarm.R": (10, 0, 0)}))
    set_face(N, F(t0), "Cheerful Grin"); set_face(Gm, F(t0), "Mischievous")
    pw = ob("PAW_W_ROOT")
    key_obj(pw, 1, loc=(JX - 2.4, 0.6, 0.86), rot=(D2R(-70), 0, D2R(10)))
    key_obj(pw, F(t0), loc=(JX + 0.75, 4.95, 1.085), rot=(D2R(-90), 0, D2R(150)))
    park(pw, F(t1))
    for i in range(3):
        bl = ob(f"BILL_{i}"); park(bl, 1)
        key_obj(bl, F(14.18) + i * 3, loc=(JX + 1.05 + i * 0.03, 4.8 - i * 0.02, 1.066 + i * 0.002), rot=(0, 0, D2R(38 - i * 9)))
        park(bl, F(t1))
    shot(t0, t1, CAM2, (Vector(CAM2[0]) + Vector((0.12, 0.14, -0.01)), CAM2[1]), lens=(20, 21), fstop=4.0)


def s_fly():
    N = rig("Narrator")
    mp = (-1.6, -20.5)
    # 14.88-16.20 'First wish. "I wish I could fly."' the front lawn
    t0, t1 = 14.88, 16.20
    state(t0)
    stage(t0, {"Narrator": (*mp, ZL, 180)})
    max_hold(F(t0)); pose(N, F(15.3), WISH); hold(N, F(15.32), F(t1), WISH, amp=0.3)
    set_face(N, F(t0), "Daring"); set_face(N, F(15.44), "Don't Wake Me Up")
    shot(t0, t1, ((-1.35, -23.3, 1.0), (-1.6, -20.5, 1.25)), ((-1.42, -22.85, 1.05), (-1.6, -20.5, 1.3)), lens=(28, 30), fstop=2.8)
    # 16.20-16.88 insert: a finger curls
    insert(16.20, 16.88, ((700.05, -1.28, 1.3), (700.0, 0.0, 1.24)), ((700.04, -1.14, 1.3), (700.0, 0.0, 1.24)), (48, 52))
    # 16.88-17.60 "I could fly." flaps... and rises
    t0, t1 = 16.88, 17.60
    stage(t0, {"Narrator": (*mp, ZL, 180)})
    key_obj(N, F(t0), loc=(*mp, ZL), rot=(0, 0, D2R(180))); key_obj(N, F(17.15), loc=(*mp, ZL + 0.05), rot=(0, 0, D2R(180)))
    hover("Narrator", 17.2, t1, *mp, ZL + 0.05, 180)
    gest(N, F(t0), F(t1), [mix(FLAP_UP, HOLDP), mix(FLAP_DN, HOLDP)], every=3)
    set_face(N, F(t0), "Joyous Surprise")
    shot(t0, t1, ((-1.4, -22.55, 0.9), (-1.6, -20.5, 0.9)), ((-1.42, -22.35, 0.88), (-1.6, -20.5, 0.88)), lens=(28, 30), fstop=2.8)
    # 17.60-18.64 "Two inches off the ground." shoes, a sliver of air
    t0, t1 = 17.60, 18.64
    hover("Narrator", t0, t1, *mp, ZL + 0.05, 180)
    gest(N, F(t0), F(t1), [mix(FLAP_UP, HOLDP), mix(FLAP_DN, HOLDP)], every=4)
    shot(t0, t1, ((-1.45, -22.1, 0.66), (-1.6, -20.5, 0.4)), ((-1.46, -21.95, 0.64), (-1.6, -20.5, 0.4)), lens=(44, 46), fstop=2.8)
    # 18.64-19.16 "Forever." deadpan
    t0, t1 = 18.64, 19.16
    hover("Narrator", t0, t1, *mp, ZL + 0.05, 180)
    pose(N, F(t0), HOLDP); hold(N, F(t0) + 1, F(t1), HOLDP, amp=0.2)
    set_face(N, F(t0), "Mildly Irritated Face")
    shot(t0, t1, ((-1.56, -21.5, 1.42), (-1.6, -20.5, 1.36)), ((-1.57, -21.42, 1.42), (-1.6, -20.5, 1.36)), lens=(38, 40), fstop=2.0)
    # 19.16-19.90 "I couldn't sit down." class: hovering over his chair
    t0, t1 = 19.16, 19.90
    K3 = rig("Kid3"); sx, sy = 201.1, -0.25
    z0 = seat_z("Narrator", sx, sy)
    stage(t0, {"Narrator": (sx, sy, z0 + 0.24, 180), "Kid3": seat("Kid3", 202.9, 1.0, 165)})
    hover("Narrator", t0, t1, sx, sy, z0 + 0.24, 180, amp=0.02, every=5)
    pose(N, F(t0), mix(SIT_P, HOLDP)); hold(N, F(t0) + 1, F(t1), mix(SIT_P, HOLDP), amp=0.3)
    gest(K3, F(t0), F(t1), [mix(SIT_P, LAUGH), mix(SIT_P, LAUGH, {"Head": (-20, 0, 0)})], every=5)
    set_face(N, F(t0), "Mildly Irritated Face"); set_face(K3, F(t0), "Laughing Fun Face")
    shot(t0, t1, ((200.3, -2.9, 1.15), (201.4, -0.1, 0.82)), ((200.35, -2.75, 1.14), (201.4, -0.1, 0.82)), lens=(24, 25), fstop=4.0)
    # 19.90-20.86 "I slept on the ceiling." night bedroom, from the floor looking up
    t0, t1 = 19.90, 20.86
    state(t0, night=True, bed=0.25)
    stage(t0, {"Narrator": (300.0, 98.75, 2.92, 0)})
    hover("Narrator", t0, t1, 300.0, 98.75, 2.92, 0, rx=-90, amp=0.01, every=10)
    pose(N, F(t0), mix(DANGLE, {"Upperarm.R": (72, 0, 0)})); hold(N, F(t0) + 1, F(t1), DANGLE, amp=0.3)
    set_face(N, F(t0), "Don't Wake Me Up")
    shot(t0, t1, ((300.05, 99.05, 0.9), (300.0, 99.55, 2.9)), ((300.05, 99.1, 1.05), (300.0, 99.55, 2.9)), lens=(27, 29), roll=(180, 180), fstop=4.0)


def insert(t0, t1, a, b, lens, flash=None):
    shot(t0, t1, a, b, lens=lens, fstop=5.6)
    if flash:
        w = ob("WAVE"); f = F(flash)
        key_obj(w, f - 1, loc=(700.0, -0.05, 1.28), rot=(D2R(90), 0, 0), scale=(0.05, 0.05, 0.6))
        key_obj(w, f + 8, loc=(700.0, -0.05, 1.28), rot=(D2R(90), 0, 0), scale=(2.4, 2.4, 0.6)); linear(w, f - 1, f + 8)
        show(w, flash - 1 / 24, flash + 9 / 24)
        park(w, f + 10)


def s_school():
    N = rig("Narrator"); T = rig("Teacher")
    # 20.86-22.80 'Second wish. "I wish I never had to go to school again."' bedroom, day
    t0, t1 = 20.86, 22.80
    state(t0)
    mp = (300.5, 99.0)
    stage(t0, {"Narrator": (*mp, 0.05, 180)})
    hover("Narrator", t0, t1, *mp, 0.05, 180)
    max_hold(F(t0)); pose(N, F(21.35), WISH); hold(N, F(21.37), F(t1), WISH, amp=0.3)
    set_face(N, F(t0), "Daring"); set_face(N, F(21.48), "Don't Wake Me Up")
    shot(t0, t1, ((300.75, 96.35, 1.1), (300.5, 99.0, 1.25)), ((300.7, 96.75, 1.12), (300.5, 99.0, 1.3)), lens=(26, 28), fstop=2.8)
    # 22.80-23.56 insert #2
    insert(22.80, 23.56, ((700.4, -1.12, 1.44), (700.0, 0.0, 1.24)), ((700.36, -1.02, 1.42), (700.0, 0.0, 1.24)), (46, 50))
    # 23.56-24.36 "School came to me." desks and pupils fill the bedroom
    t0, t1 = 23.56, 24.36
    kids = {"Kid1": (298.8, 98.83), "Kid2": (300.4, 98.83), "Kid3": (299.6, 100.43), "Bully": (301.2, 100.43)}
    stage(t0, dict({n: seat(n, x, y, 180) for n, (x, y) in kids.items()}, Narrator=(301.3, 97.55, 0.05, 195)))
    hover("Narrator", t0, t1, 301.3, 97.55, 0.05, 195)
    for i, n in enumerate(kids):
        a = rig(n); pose(a, F(t0), mix(SIT_P, {"Head": (0, 0, (-1) ** i * 10)})); hold(a, F(t0) + 1, F(t1), SIT_P, amp=0.5)
        set_face(a, F(t0), ["Default Roblox Face", "Optimist", "Cheerful Grin", "Skeptic"][i])
    pose(N, F(t0), mix(SHOCK, HOLDP)); hold(N, F(t0) + 1, F(t1), mix(SHOCK, HOLDP), amp=0.4)
    set_face(N, F(t0), "Aghast")
    for i in range(4):
        for nm in (f"BD_Desk{i}", f"BD_DeskL{i}", f"BD_Chair{i}", f"BD_ChairL{i}"):
            key_vis(ob(nm), 1, False); key_vis(ob(nm), F(t0), True); key_vis(ob(nm), F(t1), False)
    shot(t0, t1, ((300.75, 96.15, 1.55), (300.75, 99.3, 0.85)), ((300.76, 96.3, 1.52), (300.75, 99.3, 0.85)), lens=(18, 19), fstop=5.6)
    # 24.36-25.58 "My teacher moved into my bedroom." in through the door with a suitcase
    t0, t1 = 24.36, 25.58
    cam = (300.9, 102.4)
    stage(t0, {"Teacher": (301.9, 95.3, 0.0, 0), "Narrator": (300.0, 99.4, 0.05, 20)})
    walk(T, F(t0), F(25.25), (301.9, 95.3, 0.0), (301.75, 97.5, 0.0))
    key_obj(T, F(25.25), loc=(301.75, 97.5, 0.0), rot=(0, 0, D2R(10)))
    pose(T, F(25.25), {"Upperarm.R": (8, 0, 0)}); pose(T, F(25.4), {"Upperarm.R": (8, 0, 0), "Upperarm.L": (140, 0, 30), "Lowerarm.L": (30, 0, 0)})
    set_face(T, F(t0), "Cheerful Grin")
    sc_ = ob("SUITCASE"); show(sc_, t0, t1)
    hover("Narrator", t0, t1, 300.0, 99.4, 0.05, 20)
    pose(N, F(t0), mix(HOLDP, {"Head": (0, 0, -10)})); pose(N, F(24.9), mix(SHOCK, HOLDP)); hold(N, F(24.95), F(t1), mix(SHOCK, HOLDP), amp=0.3)
    set_face(N, F(t0), "Disbelief"); set_face(N, F(24.9), "Aghast")
    shot(t0, t1, ((300.85, 102.55, 1.6), (301.1, 97.3, 1.1)), ((300.9, 102.25, 1.58), (301.1, 97.3, 1.15)), lens=(23, 24), fstop=4.0)
    # 25.58-26.56 "She took the top bunk." night: she's in the top bunk, he's on the ceiling right above
    t0, t1 = 25.58, 26.56
    state(t0, night=True, bed=0.35)
    tz = seat_z("Teacher", 296.95, 98.45, top=2.4)
    stage(t0, {"Teacher": (296.95, 98.45, tz, -90), "Narrator": (297.75, 99.85, 2.92, 180)})
    pose(T, F(t0), mix(SIT_P, {"Upperarm.R": (150, 0, -10), "Lowerarm.R": (20, 0, 0)}))
    gest(T, F(t0) + 1, F(t1), [mix(SIT_P, {"Upperarm.R": (150, 0, -25), "Lowerarm.R": (20, 0, 0)}), mix(SIT_P, {"Upperarm.R": (150, 0, 5), "Lowerarm.R": (20, 0, 0)})], every=6)
    set_face(T, F(t0), "Friendly Smile")
    hover("Narrator", t0, t1, 297.75, 99.85, 2.92, 180, rx=-90, amp=0.008, every=10)
    pose(N, F(t0), DANGLE); hold(N, F(t0) + 1, F(t1), DANGLE, amp=0.3)
    set_face(N, F(t0), "Disbelief")
    shot(t0, t1, ((299.95, 97.2, 1.05), (297.15, 98.9, 2.3)), ((299.85, 97.35, 1.08), (297.15, 98.9, 2.3)), lens=(20, 21), fstop=4.0)


def s_normal():
    N = rig("Narrator"); M = rig("Coach"); Bu, K1 = rig("Bully"), rig("Kid1")
    mp = (-1.6, -20.5)
    # 26.56-28.04 'Last wish. "I wish everything was normal."'
    t0, t1 = 26.56, 28.04
    state(t0)
    stage(t0, {"Narrator": (*mp, ZL + 0.05, 180)})
    hover("Narrator", t0, t1, *mp, ZL + 0.05, 180)
    max_hold(F(t0)); pose(N, F(27.05), WISH); hold(N, F(27.07), F(t1), WISH, amp=0.3)
    set_face(N, F(t0), "Concerned"); set_face(N, F(27.18), "Don't Wake Me Up")
    shot(t0, t1, ((-2.35, -22.95, 0.75), (-1.6, -20.5, 1.35)), ((-2.25, -22.75, 0.78), (-1.6, -20.5, 1.4)), lens=(27, 28), fstop=2.8)
    # 28.04-29.30 insert #3 + the flash
    insert(28.04, 29.30, ((699.72, -1.3, 1.26), (700.0, 0.0, 1.22)), ((699.8, -1.1, 1.25), (700.0, 0.0, 1.22)), (46, 50), flash=28.80)
    shake(28.8, 29.3, amp=0.02, rot=0.5)
    # 29.30-30.24 "The mailman dried off." poof goes the cloud
    t0, t1 = 29.30, 30.24
    mp_ = (-4.0, -27.8); cam = (-2.1, -30.4)
    stage(t0, {"Coach": (*mp_, ZW, yaw_to2(mp_, cam) + 10)})
    pose(M, F(t0), {"Head": (-24, 0, 0)}); pose(M, F(29.75), ARMS_UP); hold(M, F(29.8), F(t1), ARMS_UP, amp=0.5)
    set_face(M, F(t0), "Disbelief"); set_face(M, F(29.75), "Super Happy Joy")
    po = ob("POOF"); key_obj(po, F(29.6), loc=(*mp_, 2.25), scale=(0.3, 0.3, 0.3)); key_obj(po, F(29.95), loc=(*mp_, 2.35), scale=(1.1, 1.1, 1.1))
    show(po, 29.6, 29.98); park(po, F(30.0))
    pd = ob("MAIL_Puddle"); key_obj(pd, F(t0), loc=(*mp_, 0.146)); park(pd, F(29.62))
    shot(t0, t1, ((-2.15, -30.35, 1.55), (-4.0, -27.8, 1.75)), ((-2.3, -30.15, 1.55), (-4.0, -27.8, 1.7)), lens=(26, 28), fstop=2.8)
    # 30.24-31.40 'The bully said, "Sorry, bro."'
    t0, t1 = 30.24, 31.40
    cam = (0.4, 200.4); bp, kp = (0.85, 203.0), (-0.3, 202.5)
    stage(t0, {"Bully": (*bp, ZY, face_cheat(bp, kp, cam)), "Kid1": (*kp, ZY, face_cheat(kp, bp, cam))})
    pose(Bu, F(t0), {}); pose(Bu, F(30.6), SHEEP); hold(Bu, F(30.65), F(t1), SHEEP, amp=0.4)
    pose(K1, F(t0), {}); pose(K1, F(31.05), SHOCK); hold(K1, F(31.1), F(t1), SHOCK, amp=0.4)
    set_face(Bu, F(t0), "Awkward Grin"); set_face(K1, F(t0), "Skeptic"); set_face(K1, F(31.0), "Absolutely Shocked")
    shot(t0, t1, ((0.4, 200.35, 1.38), (0.3, 202.8, 1.15)), ((0.42, 200.65, 1.36), (0.3, 202.8, 1.15)), lens=(29, 31), fstop=2.8)
    # 31.40-32.38 "I fell on my face."
    t0, t1 = 31.40, 32.38
    stage(t0, {"Narrator": (*mp, ZL + 0.05, 180)})
    f = F(31.52)
    key_obj(N, F(t0), loc=(*mp, ZL + 0.05), rot=(0, 0, D2R(180))); key_obj(N, f, loc=(*mp, ZL + 0.05), rot=(0, 0, D2R(180)))
    key_obj(N, f + 5, loc=(*mp, ZL + 0.12), rot=(D2R(-90), 0, D2R(180)))
    key_obj(N, f + 7, loc=(*mp, ZL + 0.15), rot=(D2R(-86), 0, D2R(180))); key_obj(N, f + 9, loc=(*mp, ZL + 0.12), rot=(D2R(-90), 0, D2R(180)))
    pose(N, F(t0), HOLDP); pose(N, f, mix(HOLDP, {"Upperarm.L": (40, 0, 0)}))
    pose(N, f + 5, {"Upperarm.R": (150, 0, 0), "Upperarm.L": (150, 0, 0)})
    pose(N, F(31.95), {"Upperarm.R": (150, 0, 0), "Upperarm.L": (150, 0, 0)})
    pose(N, F(32.1), {"Upperarm.R": (120, 0, -10), "Upperarm.L": (120, 0, 10), "Uppertorso": (-22, 0, 0), "Head": (-55, 0, 0)})
    set_face(N, F(t0), "Optimist"); set_face(N, f + 4, "Absolutely Shocked"); set_face(N, F(32.08), "Awkward Grin")
    shot(t0, t1, ((-1.45, -23.6, 0.6), (-1.6, -21.2, 0.62)), ((-1.48, -23.4, 0.5), (-1.6, -21.4, 0.48)), lens=(26, 28), fstop=2.8)
    shake(31.70, 31.95, amp=0.03, rot=0.6)
    # 32.38-34.02 "Every wish ever made in this town was undone." a golden ring sweeps out over the town
    t0, t1 = 32.38, 34.02
    key_obj(N, F(t0), loc=(*mp, ZL + 0.12), rot=(D2R(-90), 0, D2R(180)))
    pose(N, F(t0), {"Upperarm.R": (150, 0, 0), "Upperarm.L": (150, 0, 0), "Head": (-30, 0, 0)})
    w = ob("WAVE")
    key_obj(w, F(32.45), loc=(*mp, 0.6), rot=(0, 0, 0), scale=(0.6, 0.6, 8.0)); key_obj(w, F(33.0), loc=(*mp, 0.6), rot=(0, 0, 0), scale=(7.0, 7.0, 12.0))
    key_obj(w, F(33.95), loc=(*mp, 0.6), rot=(0, 0, 0), scale=(28.0, 28.0, 16.0))
    linear(w, F(32.45), F(33.0)); show(w, 32.45, 34.0)
    shot(t0, t1, ((4.5, -35.5, 6.5), (-1.8, -20.0, 0.4)), ((5.5, -38.5, 8.0), (-1.8, -20.0, 0.4)), lens=(22, 21), fstop=11.0)


def s_monkey():
    N = rig("Narrator"); Gm = rig("Grandma")
    cam_e = CAM2[0][:2]
    def two_shot(t0, t1, tag):
        shot(t0, t1, CAM2, (Vector(CAM2[0]) + Vector((0.12, 0.14, -0.01)), CAM2[1]), lens=(20, 21), fstop=4.0)
    gy = face_cheat(G_AT, M_AT, cam_e, 0.5); my = face_cheat(M_AT, G_AT, cam_e, 0.55)
    # 34.02-35.06 "Including the old lady's." the ring sweeps through the shop; she freezes
    t0, t1 = 34.02, 35.06
    stage(t0, {"Grandma": (*G_AT, ZW, 180)})
    pose(Gm, F(t0), mix(BEHIND, EAT)); pose(Gm, F(34.4), mix(BEHIND, EAT)); pose(Gm, F(34.5), mix(BEHIND, SHOCK, {"Upperarm.L": (-30, 0, -12)}))
    hold(Gm, F(34.55), F(t1), mix(BEHIND, SHOCK, {"Upperarm.L": (-30, 0, -12)}), amp=0.15)
    set_face(Gm, F(t0), "Friendly Smile"); set_face(Gm, F(34.5), "Absolutely Shocked")
    w = ob("WAVE")
    key_obj(w, F(34.1), loc=(JX + 0.5, -18.0, 0.4), rot=(0, 0, 0), scale=(14.0, 14.0, 14.0)); key_obj(w, F(34.8), loc=(JX + 0.5, -18.0, 0.4), rot=(0, 0, 0), scale=(34.0, 34.0, 14.0))
    linear(w, F(34.1), F(34.8)); show(w, 34.1, 34.82); park(w, F(34.85))
    show(ob("BANANA"), 34.02, 34.5)
    shot(t0, t1, ((G_AT[0] - 0.05, 3.65, 1.42), (G_AT[0], 6.0, 1.42)), ((G_AT[0] - 0.04, 3.85, 1.42), (G_AT[0], 6.0, 1.42)), lens=(30, 32), fstop=2.8)
    # 35.06-36.00 "She wasn't an old lady." POOF
    t0, t1 = 35.06, 36.00
    stage(t0, {"Grandma": (*G_AT, ZW, gy), "Narrator": (*M_AT, ZW, my)})
    pose(Gm, F(t0), mix(BEHIND, SHOCK, {"Upperarm.L": (-30, 0, -12)})); pose(Gm, F(35.4), BEHIND)
    pose(N, F(t0), HOLDP); pose(N, F(35.3), mix(SHOCK, HOLDP)); hold(N, F(35.35), F(t1), mix(SHOCK, HOLDP), amp=0.3)
    set_face(Gm, F(t0), "Absolutely Shocked"); set_face(N, F(t0), "Concerned"); set_face(N, F(35.3), "Aghast")
    po = ob("POOF"); key_obj(po, F(35.16), loc=(G_AT[0], G_AT[1] - 0.1, 1.45), scale=(0.3, 0.3, 0.3))
    key_obj(po, F(35.45), loc=(G_AT[0], G_AT[1] - 0.15, 1.5), scale=(1.5, 1.5, 1.5)); key_obj(po, F(35.85), loc=(G_AT[0], G_AT[1] - 0.15, 1.6), scale=(1.8, 1.8, 1.8))
    show(po, 35.16, 35.85); park(po, F(35.9))
    two_shot(t0, t1, "poof")
    # from here she is the monkey
    tm = 35.40
    for nm in ("Grandma_Head", "Grandma_Acc_Hair", "Grandma_Acc_4197739997", "Grandma_LeftArm"):
        o = bpy.data.objects.get(nm)
        if o: key_vis(o, 1, True); key_vis(o, F(tm), False)
    show(ob("MK_ROOT"), tm, skip=("MK_Face",)); show(ob("MK_ArmL"), tm, skip=("PAW_G",)); show(ob("MK_Tail"), tm)
    mk_face(tm, "open")
    # 36.00-36.64 "She was a monkey."
    t0, t1 = 36.00, 36.64
    stage(t0, {"Grandma": (*G_AT, ZW, 180)})
    pose(Gm, F(t0), BEHIND); pose(Gm, F(36.3), mix(BEHIND, {"Head": (-6, 0, 10), "Uppertorso": (6, 0, 0)})); pose(Gm, F(t1) - 1, mix(BEHIND, {"Head": (-4, 0, -6)}))
    shot(t0, t1, ((G_AT[0], 4.15, 1.6), (G_AT[0], 6.0, 1.52)), ((G_AT[0], 4.3, 1.58), (G_AT[0], 6.0, 1.52)), lens=(32, 34), fstop=2.8)
    # 36.64-37.76 "With one paw missing." out comes the arm: a bare stump
    t0, t1 = 36.64, 37.76
    stage(t0, {"Grandma": (*G_AT, ZW, 200)})
    ARM = {"Upperarm.L": (70, 0, 30), "Lowerarm.L": (0, 0, 0)}
    pose(Gm, F(t0), BEHIND); pose(Gm, F(36.85), ARM)
    gest(Gm, F(36.9), F(t1), [mix(ARM, {"Upperarm.L": (76, 0, 22)}), mix(ARM, {"Upperarm.L": (64, 0, 36)})], every=5)
    shot(t0, t1, ((G_AT[0] + 1.0, 4.15, 1.55), (G_AT[0] + 0.25, 5.6, 1.3)), ((G_AT[0] + 0.92, 4.3, 1.5), (G_AT[0] + 0.25, 5.6, 1.3)), lens=(30, 33), fstop=2.8)
    # 37.76-38.66 "She snatched it back," the paw whips out of Max's hand into hers
    t0, t1 = 37.76, 38.66
    stage(t0, {"Grandma": (*G_AT, ZW, gy), "Narrator": (*M_AT, ZW, my)})
    GRAB = {"Upperarm.R": (88, 0, 8), "Lowerarm.R": (0, 0, 0)}
    pose(Gm, F(t0), mix(ARM, {"Upperarm.R": (30, 0, 0)})); pose(Gm, F(37.88), mix(ARM, GRAB)); pose(Gm, F(38.05), mix(ARM, {"Upperarm.R": (55, 0, 20), "Lowerarm.R": (70, 0, 0)}))
    hold(Gm, F(38.08), F(t1), mix(ARM, {"Upperarm.R": (55, 0, 20), "Lowerarm.R": (70, 0, 0)}), amp=0.3)
    pose(N, F(t0), HOLDP); pose(N, F(37.88), mix(HOLDP, {"Upperarm.R": (70, 0, 10)})); pose(N, F(37.98), SHOCK); hold(N, F(38.0), F(t1), SHOCK, amp=0.3)
    set_face(N, F(t0), "Aghast"); set_face(N, F(37.98), "Absolutely Shocked")
    two_shot(t0, t1, "snatch")
    # 38.66-39.34 "clicked it on," close on the stump: click
    t0, t1 = 38.66, 39.34
    stage(t0, {"Grandma": (*G_AT, ZW, 200)})
    HOLDS = {"Upperarm.L": (70, 0, 30), "Upperarm.R": (70, 0, 34), "Lowerarm.R": (40, 0, 0)}
    pose(Gm, F(t0), HOLDS); pose(Gm, F(38.84), mix(HOLDS, {"Upperarm.L": (74, 0, 26)})); pose(Gm, F(38.95), HOLDS); hold(Gm, F(39.0), F(t1), HOLDS, amp=0.2)
    sp = stump_world(38.9)
    pg = ob("PAW_G_ROOT")
    key_obj(pg, 1, scale=(1, 1, 1)); key_obj(pg, F(38.84), scale=(1.4, 1.4, 1.4)); key_obj(pg, F(38.9), scale=(0.92, 0.92, 0.92)); key_obj(pg, F(39.0), scale=(1, 1, 1))
    show(pg, 38.84)
    shot(t0, t1, ((sp.x + 0.55, sp.y - 0.95, sp.z + 0.18), tuple(sp)), ((sp.x + 0.5, sp.y - 0.85, sp.z + 0.16), tuple(sp)), lens=(38, 42), fstop=4.0)
    # 39.34-39.71 "and winked."
    t0, t1 = 39.34, 39.71
    stage(t0, {"Grandma": (*G_AT, ZW, 180)})
    pose(Gm, F(t0), {"Upperarm.L": (40, 0, 20), "Head": (0, 6, 0)}); hold(Gm, F(t0) + 1, F(t1), {"Upperarm.L": (40, 0, 20), "Head": (0, 8, 0)}, amp=0.2)
    mk_face(39.44, "wink")
    shot(t0, t1, ((G_AT[0], 4.92, 1.52), (G_AT[0], 6.0, 1.5)), ((G_AT[0], 4.98, 1.52), (G_AT[0], 6.0, 1.5)), lens=(38, 40), fstop=2.0)
    # 39.71-40.54 '"Forty years.' she flexes the paw; the fingers spring open
    t0, t1 = 39.71, 40.54
    mk_face(t0, "open")
    FLEX = {"Upperarm.L": (150, 0, 20), "Lowerarm.L": (20, 0, 0), "Upperarm.R": (20, 0, 0), "Head": (-6, 6, 0)}
    pose(Gm, F(t0), FLEX); hold(Gm, F(t0) + 1, F(t1), FLEX, amp=0.4)
    f = F(39.95); curl_to("PAW_G", f - 1, (1, 1, 1)); curl_to("PAW_G", f + 4, (-0.1, -0.1, -0.1)); curl_to("PAW_G", f + 7, (0, 0, 0))
    shot(t0, t1, ((G_AT[0] - 0.65, 4.35, 1.55), (G_AT[0] + 0.1, 6.0, 1.6)), ((G_AT[0] - 0.58, 4.45, 1.55), (G_AT[0] + 0.1, 6.0, 1.6)), lens=(30, 31), fstop=2.8)
    # 40.54-END '"Thanks, kid."' she waves the paw at him; wink
    t0, t1 = 40.54, END_T
    stage(t0, {"Grandma": (*G_AT, ZW, gy), "Narrator": (*M_AT, ZW, my)})
    gest(Gm, F(t0), F(t1), [{"Upperarm.L": (160, 0, 30), "Lowerarm.L": (10, 0, 0), "Upperarm.R": (40, 0, 18), "Lowerarm.R": (112, 0, 0)},
                             {"Upperarm.L": (150, 0, 5), "Lowerarm.L": (20, 0, 0), "Upperarm.R": (40, 0, 18), "Lowerarm.R": (112, 0, 0)}], every=8)
    show(ob("BANANA"), t0)
    mk_face(40.76, "wink"); mk_face(41.1, "open"); mk_face(41.75, "wink")
    pose(N, F(t0), SHOCK); hold(N, F(t0) + 1, F(t1), SHOCK, amp=0.3)
    set_face(N, F(t0), "Disbelief")
    shot(t0, t1, CAM2, (Vector(CAM2[0]) + Vector((0.3, 0.35, -0.04)), CAM2[1]), lens=(20, 22), fstop=4.0)


def mk_face(t, which):
    for k in ("open", "wink", "shock"):
        key_vis(ob(f"MK_Face_{k}"), F(t), k == which)


# ====================================================================== build
def paw_init():
    f = 1
    build_local_props()
    for n in ("STAR", "WAVE", "POOF", "MAIL_Puddle"):
        park(ob(n), f)
    for n in ("STAR", "WAVE", "POOF", "MK_ROOT", "MK_ArmL", "MK_Tail", "PAW_G_ROOT", "PAW_S_ROOT", "SUITCASE", "BANANA"):
        for m in meshes(ob(n)): key_vis(m, f, False)
    show(ob("STAR"), 0.0)
    for nm in ("JS_WinMull", "Coach_Acc_607702162"):
        if bpy.data.objects.get(nm): key_vis(ob(nm), f, False)
    for i in range(5): key_vis(ob(f"PK_Flame{i}"), f, True)
    # attachments
    def att(o, n, bone, off, rot=(0, 0, 0)):
        attach(o, n, bone, off, rot); k = 1 / sc_of(n); o.scale = (k, k, k)
    att(ob("MK_ROOT"), "Grandma", "Head", (0, 0, 0.75))
    att(ob("MK_ArmL"), "Grandma", "Upperarm.L", (0, -0.4, 0), (90, 0, 0))
    att(ob("MK_Tail"), "Grandma", "Hips", (0, 0.5, -0.3), (-90, 0, 0))
    pg = ob("PAW_G_ROOT"); pg.parent = ob("MK_ArmL"); pg.location = (0, 0, -0.6); pg.rotation_euler = (math.pi, 0, 0)
    att(ob("PAW_H_ROOT"), "Narrator", "Hand.R", (0, 0.42, 0.05), (-90, 0, 0))
    att(ob("CLOUD_ROOT"), "Coach", "Head", (0, 0, 2.7))
    att(ob("MAIL_Cap"), "Coach", "Head", (0, 0, 1.47))
    att(ob("MAIL_Bag"), "Coach", "Hips", (1.3, 0, 0.1))
    att(ob("HAT_K"), "Sister", "Head", (0, -0.2, 2.0))
    att(ob("BANANA"), "Grandma", "Hand.R", (0, 0.45, 0.15), (0, 0, 90))
    att(ob("SUITCASE"), "Teacher", "Hand.R", (0, 0.42, 0.0))
    # visibility windows
    show(ob("CLOUD_ROOT"), 0.0, 29.62)
    for n in ("MAIL_Cap", "MAIL_Bag"): show(ob(n), 0.0)
    show(ob("HAT_K"), 0.0)
    show(ob("BANANA"), 6.38, 11.60)
    ph = ob("PAW_H_ROOT")
    for m in meshes(ph): key_vis(m, f, False)
    show(ph, 14.88, 37.95)
    sp = ob("PAW_S_ROOT")
    # rain cycle under the mailman's cloud
    cy = ob("CL_Cyc"); key_obj(cy, 1, loc=(0, 0, 0)); key_obj(cy, 5, loc=(0, 0, -0.3))
    for fc in fcurves(cy):
        for k in fc.keyframe_points: k.interpolation = 'LINEAR'
        fc.modifiers.new('CYCLES')
    # paws: the window paw stays open; Max's + the insert paw curl on the beat; hers arrives fully curled
    curl_to("PAW_W", f, (0, 0, 0))
    paw_track("PAW_H"); paw_track("PAW_I"); paw_track("PAW_G", start=3); paw_track("PAW_S", start=3)
    # the snatched paw rides in her right hand until she clicks it on
    att(sp, "Grandma", "Hand.R", (0, 0.45, 0.1), (-90, 0, 0))
    for m in meshes(sp): key_vis(m, f, False)
    show(sp, 37.95, 38.84)
    ft = bpy.data.objects.get("FT_ROOT")
    if ft: key_obj(ft, f, loc=(0, 900, -80))


def build_paw():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); paw_init()
    s_rules(); s_townsfolk(); s_shop(); s_fly(); s_school(); s_normal(); s_monkey()
    finalize_cuts(); const_lights()
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
