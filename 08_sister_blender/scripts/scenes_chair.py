"""
scenes_chair.py: "In this town, we always set one EXTRA chair", timed to 17_chair/audio/narration_words.json.
exec after: my_chars, world_* (my, whistle, gremlin, court, paw, snow, xmas, lucia, chair), anim_core, autocam2, scenes, scenes2.
build_chair() -> REPORT
Cast: Narrator = me (the hero), Sister, Brother, Dad, Grandma = the thing that is not Grandma, Coach = the man in the cupboard.
Monster: the Grumbelow (CHAIR_GRUMB), a guardian that counts who is at the table.
Twist: the fifth person is not Grandma: the real one phones, she missed her train. Clues to plant: it always counts four;
Grandma never stops smiling, never touches her soup, and is there from the first dinner shot after "Friday".
"""
import bpy, math, random, os, json
from mathutils import Vector, Euler

_R = os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
_WJ = os.path.join(_R, "17_chair", "audio", "narration_words.json")
WORDS = json.load(open(_WJ)) if os.path.exists(_WJ) else []
END_T = round(WORDS[-1][2] + 0.9, 2) if WORDS else 6.0     # last word + ~1 s of tail
REPORT = []
D2R = math.radians
ZL = 0.29        # front lawns
ZW = 0.14        # sidewalk
SWY = -27.8      # sidewalk centre line
PARK = (0, 5000, -5000)
FILL = "CHAIR_FILL"
MAXP = (-1.0, -17.0)            # a spot on Max's front lawn
NEXT_DOOR = (10.5, -12.65)      # doorstep of the red house next door (H_Next_E)

WAVE = {"Upperarm.R": (160, 0, -30), "Lowerarm.R": (25, 0, 0)}
WAVE2 = {"Upperarm.R": (160, 0, -5), "Lowerarm.R": (35, 0, 0)}
LOOKUP = {"Head": (-28, 0, 0)}
CLAP = {"Upperarm.R": (70, 0, 25), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (70, 0, -25), "Lowerarm.L": (60, 0, 0)}
CLAP2 = {"Upperarm.R": (70, 0, 5), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (70, 0, -5), "Lowerarm.L": (60, 0, 0)}


def ob(n): return bpy.data.objects[n]


_walk_core = walk


def walk(arm, f0, f1, p0, p1, **kw):
    return _walk_core(arm, f0, f1 - 1, p0, p1, **kw)


def sc_of(n): return 0.27 * CAST[n]["scale"]


def head_h(n): return 4.75 * sc_of(n)


def face_cheat(src, dst, cam, k=0.45):
    return ang_lerp(yaw_to2(src, dst), yaw_to2(src, cam), k)


def look(src, cam): return yaw_to2(src, cam)


def fwd(yaw):
    a = D2R(yaw); return Vector((-math.sin(a), math.cos(a)))


def right(yaw):
    a = D2R(yaw); return Vector((math.cos(a), math.sin(a)))


def rel(p, yaw, off):
    """world point from a character root p=(x,y,z) facing yaw, local off=(right, fwd, up)"""
    v = right(yaw) * off[0] + fwd(yaw) * off[1]
    return (p[0] + v.x, p[1] + v.y, p[2] + off[2])


def meshes(o, skip=()):
    return [c for c in [o] + list(o.children_recursive) if c.type == 'MESH' and not c.name.startswith(skip)]


def show(o, t0, t1=None):
    for m in meshes(o):
        key_vis(m, F(t0), True)
        if t1 is not None: key_vis(m, F(t1), False)


def hide_all(o, f=1):
    for m in meshes(o): key_vis(m, f, False)


def coll_meshes(name):
    c = bpy.data.collections.get(name)
    return [o for o in list(c.all_objects) if o and o.type == 'MESH'] if c else []


def park(o, f=1): key_obj(o, f, loc=PARK)


def place(o, t, loc, rot=(0, 0, 0), scale=None):
    key_obj(o, F(t), loc=loc, rot=tuple(D2R(a) for a in rot), scale=scale)


def prop_at(o, t, t1, loc, rot=(0, 0, 0), scale=None):
    """visible + placed for [t, t1), parked after. The placement key is CONSTANT so the prop holds still instead of
    gliding toward the park key (two place() keys interpolate otherwise)."""
    place(o, t, loc, rot, scale); show(o, t, t1); park(o, F(t1))
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if abs(k.co.x - F(t)) < 0.5: k.interpolation = 'CONSTANT'


def linear(o, f0, f1):
    for fc in fcurves(o):
        for k in fc.keyframe_points:
            if f0 <= k.co.x <= f1: k.interpolation = 'LINEAR'


def key_energy(n, f, e):
    L = ob(n).data; L.energy = e; L.keyframe_insert("energy", frame=f)


def head_scale(n, f, s):
    pb = rig(n).pose.bones["Head"]; pb.scale = (s, s, s); pb.keyframe_insert("scale", frame=f)


def shake(t0, t1, amp=0.05, rot=0.6, scale=1.6):
    f0, f1 = F(t0), F(t1) - 1
    for fc in fcurves(CAM):
        if fc.data_path not in ("location", "rotation_euler"): continue
        m = fc.modifiers.new('NOISE'); m.scale = scale; m.phase = random.random() * 50
        m.strength = amp * 2 if fc.data_path == "location" else math.radians(rot) * 2
        m.use_restricted_range = True; m.frame_start = f0; m.frame_end = f1; m.blend_in = 1; m.blend_out = 1


def night(t, on, fill=None, e=0.0):
    set_night(F(t), on)
    L = ob(FILL)
    if fill: L.location = fill; L.keyframe_insert("location", frame=F(t))
    key_energy(FILL, F(t), e)


def mood(t, nightly=False):
    night(t, nightly)


def roof_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nrm, idx, o, M = bpy.context.scene.ray_cast(dg, Vector((x, y, 30)), Vector((0, 0, -1)))
    return loc.z if hit else 4.3


def head_pt(n, p, up=0.0):
    return Vector((p[0], p[1], p[2] + head_h(n) + up))


def close(t0, t1, n, p, yaw_cam, d0=1.35, d1=1.15, lens=(30, 32), up=0.0, side=0.0, fstop=2.2):
    """close-up on character n at root p, camera in direction yaw_cam (deg) from the head"""
    hc = head_pt(n, p, up)
    d = fwd(yaw_cam).to_3d(); s = right(yaw_cam).to_3d() * side
    shot(t0, t1, (tuple(hc + d * d0 + s + Vector((0, 0, 0.05))), tuple(hc)), (tuple(hc + d * d1 + s + Vector((0, 0, 0.05))), tuple(hc)), lens=lens, fstop=fstop)



def w(i):
    """start time of word i (falls back to 0.8 s per word when there is no narration yet)"""
    return WORDS[i][1] if i < len(WORDS) else i * 0.8


# ====================================================================== SHOTS
# LOOK TEST ONLY: two shots that prove the set, the monster and the light. The full shot list needs the narration timings.
def s_look():
    X, Y, Z = ROOM
    names = {"Dad": (-1.35, "Friendly Smile"), "Sister": (-.62, "Concerned"), "Narrator": (.62, "Nervous"), "Grandma": (1.35, "Super Happy Joy")}

    def dress(t0, t1, gx, gy, turn=0.0):
        night(t0, True, fill=(X - 1.5, Y - 3.4, 2.4), e=90)
        key_obj(ob("CHAIR_LAMP"), F(t0), loc=(X + .5, Y - 1.5, 2.7)); key_energy("CHAIR_LAMP", F(t0), 260)   # keyed: init parks it
        prop_at(ob("CHAIR_ROOM"), t0, t1, ROOM)
        prop_at(ob("CHAIR_EXTRA"), t0, t1, (X + gx, Y + gy + .25, Z))
        prop_at(ob("CHAIR_GRUMB"), t0, t1, (X + gx, Y + gy, Z + .5), (0, 0, turn))
    # 1) the count: everyone behind the table, the Grumbelow in the extra chair
    t0, t1 = 0.0, 3.0
    dress(t0, t1, 0, 1.85)
    stage(t0, {n: (X + x, Y + (.8 if abs(x) < 1 else 1.15), Z + .12, 180) for n, (x, _) in names.items()})
    for n, (_, fc) in names.items(): hold(rig(n), F(t0), F(t1), REST, amp=.4); set_face(rig(n), F(t0), fc)
    shot(t0, t1, ((X, Y - 4.1, 1.75), (X, Y + 1, 1.3)), ((X, Y - 3.7, 1.7), (X, Y + 1, 1.3)), lens=(30, 31), fstop=5.6)
    # 2) the chair goes down between the hero and "Grandma"
    t0, t1 = 3.0, 6.0
    dress(t0, t1, .35, 1.75, 14)
    stage(t0, {"Narrator": (X - .5, Y + .95, Z + .12, 180), "Grandma": (X + 1.2, Y + .95, Z + .12, 172)})
    for n, fc in (("Narrator", "Aghast"), ("Grandma", "Super Happy Joy")): hold(rig(n), F(t0), F(t1), REST, amp=.4); set_face(rig(n), F(t0), fc)
    shot(t0, t1, ((X + .3, Y - 2.9, 1.2), (X + .35, Y + 1, 1.6)), ((X + .3, Y - 2.5, 1.15), (X + .35, Y + 1, 1.65)), lens=(30, 32), fstop=4)


# ====================================================================== build
KEEP = {"CAST", "STREET", "YARD", "H_Main", "CHAIR"}


def chair_init():
    f = 1
    hide_snow()
    # hide every other film's set / props (collections that are not the street, the cast or this film)
    for c in list(bpy.data.collections):
        if c.name in KEEP or c.name.startswith("CHR_"): continue
        for m in coll_meshes(c.name): key_vis(m, f, False)
    for nm in ("SN_Disc", "BIGFLAKES_M", "Coach_Acc_607702162", "CL_Rain", "MAIL_Puddle", "FLAKES", "FLAKES_STILL"):
        o = bpy.data.objects.get(nm)
        if o:
            for m in meshes(o): key_vis(m, f, False)
            if o.type == 'MESH': key_vis(o, f, False)
    if bpy.data.objects.get("CLOUD_ROOT"):
        for m in meshes(ob("CLOUD_ROOT")): key_vis(m, f, False)
    # attach accessories to bones HERE (before the park loop), e.g.:
    # attach(ob("CHAIR_HAT"), "Coach", "Head", (0, 0, 1.4))
    C = bpy.data.collections["CHAIR"]
    for o in list(C.objects):
        if o.parent is None: key_obj(o, f, loc=PARK)
    for o in [x for x in list(C.all_objects) if x and x.type == 'MESH']: key_vis(o, f, False)
    if not bpy.data.objects.get(FILL):
        Ld = bpy.data.lights.new(FILL, 'POINT'); Ld.color = (0.75, 0.82, 1.0); Ld.shadow_soft_size = 1.5
        lo = bpy.data.objects.new(FILL, Ld); C.objects.link(lo)
    key_energy(FILL, 1, 0.0)


def build_chair():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); CAM.data.clip_end = 900
    chair_init()
    night(0.0, False)
    s_look()
    finalize_cuts()
    for idb in [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT']:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    sc["cuts"] = sorted(set(CUTS))
    REPORT.append(("end_t", END_T, "words", len(WORDS)))
    return REPORT
