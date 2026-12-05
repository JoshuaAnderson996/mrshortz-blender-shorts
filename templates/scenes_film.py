"""
scenes_{{film}}.py: "{{TITLE}}", timed to {{NN}}_{{film}}/audio/narration_words.json.
exec after: my_chars, world_* (my, whistle, gremlin, court, paw, snow, xmas, lucia, {{film}}), anim_core, autocam2, scenes, scenes2.
build_{{film}}() -> REPORT
Cast: Narrator = the hero (Max). Recast the others in this docstring (e.g. Kid2 = the girl next door).
Twist: <write the twist and the clue shots here>

This file started from templates/scenes_film.py: three example shots. Replace them with one function per story beat
(see 08_sister_blender/scripts/scenes_lucia.py for a full 34-shot film: dog packs, a cat rig, roof POVs, night flashback).
"""
import bpy, math, random, os, json
from mathutils import Vector, Euler

_R = os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
_WJ = os.path.join(_R, "{{NN}}_{{film}}", "audio", "narration_words.json")
WORDS = json.load(open(_WJ)) if os.path.exists(_WJ) else []
END_T = round(WORDS[-1][2] + 0.9, 2) if WORDS else 6.0     # last word + ~1 s of tail
REPORT = []
D2R = math.radians
ZL = 0.29        # front lawns
ZW = 0.14        # sidewalk
SWY = -27.8      # sidewalk centre line
PARK = (0, 5000, -5000)
FILL = "{{FILM}}_FILL"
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


# ====================================================================== SHOTS (examples: replace)
def s_example():
    N, G = rig("Narrator"), rig("Kid2")
    # 1) wide: Max waves on his lawn, the red house behind
    t0, t1 = 0.0, min(2.4, END_T / 3)
    cam = (1.2, -21.0)
    stage(t0, {"Narrator": (*MAXP, ZL, look(MAXP, cam))})
    gest(N, F(t0), F(t1), [WAVE, WAVE2], every=7); set_face(N, F(t0), "Default Roblox Face")
    shot(t0, t1, ((cam[0], cam[1], 1.9), (MAXP[0] + 0.6, MAXP[1], 1.1)), ((cam[0] - 0.3, cam[1] + 0.6, 1.85), (MAXP[0] + 0.6, MAXP[1], 1.1)), lens=(24, 26), fstop=5.6)
    # 2) close-up: Max looks at us (every face to camera)
    t0, t1 = t1, min(t1 + 1.6, END_T * 2 / 3)
    stage(t0, {"Narrator": (*MAXP, ZL, look(MAXP, cam))})
    hold(N, F(t0), F(t1), {"Head": (4, 0, 0)}, amp=0.4); set_face(N, F(t0), "Mischievous")
    close(t0, t1, "Narrator", (*MAXP, ZL), look(MAXP, cam), d0=1.45, d1=1.25, lens=(30, 32))
    # 3) the girl next door with the example sign prop, cheated toward camera
    t0, t1 = t1, END_T
    cam = (12.6, -16.4); gp = (NEXT_DOOR[0] - 0.3, NEXT_DOOR[1] - 0.9)
    stage(t0, {"Kid2": (*gp, ZL, face_cheat(gp, (8.0, -14.0), cam, 0.6))})
    gest(G, F(t0), F(t1), [CLAP, CLAP2], every=6); set_face(G, F(t0), "Smiling Girl")
    prop_at(ob("{{FILM}}_SIGN"), t0, t1, (gp[0] - 1.2, gp[1] + 0.2, ZL), (0, 0, yaw_to2((gp[0] - 1.2, gp[1] + 0.2), cam)))
    shot(t0, t1, ((cam[0], cam[1], 1.5), (gp[0] - 0.5, gp[1], 1.1)), ((cam[0] - 0.3, cam[1] + 0.4, 1.5), (gp[0] - 0.5, gp[1], 1.1)), lens=(26, 28), fstop=4.0)


# ====================================================================== build
KEEP = {"CAST", "STREET", "YARD", "H_Main", "{{FILM}}"}


def {{film}}_init():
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
    # attach(ob("{{FILM}}_HAT"), "Coach", "Head", (0, 0, 1.4))
    C = bpy.data.collections["{{FILM}}"]
    for o in list(C.objects):
        if o.parent is None: key_obj(o, f, loc=PARK)
    for o in [x for x in list(C.all_objects) if x and x.type == 'MESH']: key_vis(o, f, False)
    if not bpy.data.objects.get(FILL):
        Ld = bpy.data.lights.new(FILL, 'POINT'); Ld.color = (0.75, 0.82, 1.0); Ld.shadow_soft_size = 1.5
        lo = bpy.data.objects.new(FILL, Ld); C.objects.link(lo)
    key_energy(FILL, 1, 0.0)


def build_{{film}}():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); CAM.data.clip_end = 900
    {{film}}_init()
    night(0.0, False)
    s_example()
    finalize_cuts()
    for idb in [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT']:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    sc["cuts"] = sorted(set(CUTS))
    REPORT.append(("end_t", END_T, "words", len(WORDS)))
    return REPORT
