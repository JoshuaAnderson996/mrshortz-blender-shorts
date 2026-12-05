"""
scenes_lucia.py: "In this town, everyone is trying to crack Lucia... except me", timed to 16_lucia/audio/narration_words.json.
exec after: my_chars, world_* (my, whistle, gremlin, court, paw, snow, xmas, lucia), anim_core, autocam2, scenes, scenes2.
build_lucia() -> REPORT
Cast: Narrator = Max, Kid2 = Lucia, Bully = Jake, Kid1 = Leo, Kid3 = Sam, Coach = the mayor, Brother = another boy.
Twist: Max put the cat on the roof himself (ladder by his house, treat bag on him from shot 1).
"""
import bpy, math, random
from mathutils import Vector, Euler

END_T = 45.30
REPORT = []
D2R = math.radians
ZL = 0.29        # front lawns
ZW = 0.14        # sidewalk
SWY = -27.8      # sidewalk centre line
PARK = (0, 5000, -5000)
LX, LY = 10.5, -12.65           # Lucia's doorstep
WALL_Y = -12.05                 # front wall of Lucia's house

PLAY = {"Upperarm.R": (40, 0, -20), "Lowerarm.R": (70, 0, 0), "Upperarm.L": (75, 0, 35), "Lowerarm.L": (25, 0, 0), "Head": (10, 0, 0)}
PLAY2 = mix(PLAY, {"Lowerarm.R": (-35, 0, 0)})
EARS = {"Upperarm.R": (105, 0, -75), "Lowerarm.R": (115, 0, 0), "Upperarm.L": (105, 0, 75), "Lowerarm.L": (115, 0, 0), "Head": (6, 0, 0)}
WAVE = {"Upperarm.R": (160, 0, -30), "Lowerarm.R": (25, 0, 0)}
WAVE2 = {"Upperarm.R": (160, 0, -5), "Lowerarm.R": (35, 0, 0)}
LEASH = {"Upperarm.R": (65, 0, -6), "Lowerarm.R": (15, 0, 0), "Upperarm.L": (30, 0, 10)}
DRAG = {"Upperarm.R": (95, 0, -6), "Upperarm.L": (95, 0, 6), "Upperleg.R": (45, 0, 0), "Upperleg.L": (30, 0, 0), "Lowerleg.R": (-10, 0, 0),
        "Head": (-10, 0, 0)}
CLAP = {"Upperarm.R": (70, 0, 25), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (70, 0, -25), "Lowerarm.L": (60, 0, 0)}
CLAP2 = {"Upperarm.R": (70, 0, 5), "Lowerarm.R": (60, 0, 0), "Upperarm.L": (70, 0, -5), "Lowerarm.L": (60, 0, 0)}
LOOKUP = {"Head": (-28, 0, 0)}
REACH = {"Upperarm.R": (175, 0, -4), "Upperarm.L": (165, 0, 8), "Head": (-35, 0, 0), "Uppertorso": (-6, 0, 0)}
SHAKE_A = {"Upperarm.R": (120, 0, -10), "Lowerarm.R": (30, 0, 0), "Head": (-24, 0, 0)}
SHAKE_B = {"Upperarm.R": (100, 0, -10), "Lowerarm.R": (55, 0, 0), "Head": (-24, 0, 0)}
CATCH = {"Upperarm.R": (75, 0, 20), "Lowerarm.R": (55, 0, 0), "Upperarm.L": (75, 0, -20), "Lowerarm.L": (55, 0, 0), "Head": (-20, 0, 0)}
CRADLE = {"Upperarm.R": (55, 0, 30), "Lowerarm.R": (70, 0, 0), "Upperarm.L": (55, 0, -30), "Lowerarm.L": (70, 0, 0), "Head": (8, 0, 0)}
CLING = {"Upperarm.R": (120, 0, -30), "Upperarm.L": (120, 0, 30), "Upperleg.R": (70, 0, 0), "Upperleg.L": (70, 0, 0), "Lowerleg.R": (-70, 0, 0), "Lowerleg.L": (-70, 0, 0)}
SHUSH = {"Upperarm.R": (120, 0, 28), "Lowerarm.R": (115, 0, 0), "Head": (0, 0, 0)}
CLIMB = {"Upperarm.R": (150, 0, -8), "Upperarm.L": (120, 0, 8), "Upperleg.R": (40, 0, 0), "Lowerleg.R": (-50, 0, 0)}
SNEEZE_A = {"Head": (-30, 0, 0), "Uppertorso": (-12, 0, 0), "Upperarm.R": (40, 0, -15), "Upperarm.L": (40, 0, 15)}
SNEEZE_B = {"Head": (8, 0, 0), "Uppertorso": (8, 0, 0), "Upperarm.R": (20, 0, -15), "Upperarm.L": (20, 0, 15)}
CARRY = {"Upperarm.R": (70, 0, 12), "Lowerarm.R": (40, 0, 0), "Upperarm.L": (70, 0, -12), "Lowerarm.L": (40, 0, 0)}
UNVEIL = {"Upperarm.R": (130, 0, -40), "Lowerarm.R": (10, 0, 0), "Upperarm.L": (30, 0, 20)}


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
    """visible + placed for [t, t1), parked after"""
    place(o, t, loc, rot, scale); show(o, t, t1); park(o, F(t1))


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
    L = ob("LU_FILL")
    if fill: L.location = fill; L.keyframe_insert("location", frame=F(t))
    key_energy("LU_FILL", F(t), e)


def mood(t, nightly=False):
    night(t, nightly)


def roof_z(x, y):
    dg = bpy.context.evaluated_depsgraph_get()
    hit, loc, nrm, idx, o, M = bpy.context.scene.ray_cast(dg, Vector((x, y, 30)), Vector((0, 0, -1)))
    return loc.z if hit else 4.3


def cat_at(t, loc, yaw=0.0, pitch=0.0):
    key_obj(ob("CAT"), F(t), loc=loc, rot=(D2R(pitch), 0, D2R(yaw)))


def cat_meow(t0, t1, every=6):
    hd, tl = ob("CAT_HEAD"), ob("CAT_TAIL")
    f, s = F(t0), 1
    while f < F(t1):
        key_obj(hd, f, rot=(D2R(-18 if s > 0 else 4), 0, D2R(8 * s)))
        key_obj(tl, f, rot=(D2R(-40), D2R(22 * s), 0))
        f += every; s = -s


def head_pt(n, p, up=0.0):
    return Vector((p[0], p[1], p[2] + head_h(n) + up))


def close(t0, t1, n, p, yaw_cam, d0=1.35, d1=1.15, lens=(30, 32), up=0.0, side=0.0, fstop=2.2):
    """close-up on character n at root p, camera in direction yaw_cam (deg) from the head"""
    hc = head_pt(n, p, up)
    d = fwd(yaw_cam).to_3d(); s = right(yaw_cam).to_3d() * side
    shot(t0, t1, (tuple(hc + d * d0 + s + Vector((0, 0, 0.05))), tuple(hc)), (tuple(hc + d * d1 + s + Vector((0, 0, 0.05))), tuple(hc)), lens=lens, fstop=fstop)


# ---------------------------------------------------------------- dogs + leashes
PUPS = [f"DG{i}" for i in range(21)]
PACK_DOGS = {"M": PUPS[0:6], "L": PUPS[6:9], "S": PUPS[9:12], "J": PUPS[12:21]}


def trot(dn, f0, f1, step=3, amp=32):
    legs = [ob(f"{dn}_FLegL"), ob(f"{dn}_FLegR"), ob(f"{dn}_BLegL"), ob(f"{dn}_BLegR")]
    hd, tl = ob(f"{dn}_HEAD"), ob(f"{dn}_TAIL")
    f, s = f0, 1
    while f <= f1:
        for i, lg in enumerate(legs):
            sg = s if i in (0, 3) else -s
            key_obj(lg, f, rot=(D2R(amp * sg), 0, 0))
        key_obj(hd, f, rot=(D2R(6 * s), 0, 0)); key_obj(tl, f, rot=(D2R(-35), D2R(25 * s), 0))
        f += step; s = -s


def sit_still(dn, f):
    for side in ("FLegL", "FLegR", "BLegL", "BLegR"): key_obj(ob(f"{dn}_{side}"), f, rot=(0, 0, 0))


PACKS = {}


def make_pack(name, n_dogs, hand=(0.32, 0.42, 0.78), spread=1.0):
    """an empty that carries dogs at local offsets ahead of a walker, + leash boxes from the hand"""
    C = bpy.data.collections.get("LUCIA")
    pk = bpy.data.objects.new("PACK_" + name, None); C.objects.link(pk); pk.location = PARK
    offs = []
    rows = [(1.25, 3), (1.95, 3), (2.65, 3)]
    k = 0
    for fy, cnt in rows:
        for j in range(cnt):
            if k >= n_dogs: break
            offs.append((((j - (cnt - 1) / 2) * 0.62 + (0.12 if fy > 1.5 else 0)) * spread, fy)); k += 1
    lm = bpy.data.materials.get("LU_Leash") or mat("#d8342c", 0.5)
    leashes = []
    for i, (ox, oy) in enumerate(offs):
        a = Vector(hand); b = Vector((ox, oy + 0.12, 0.42))
        d = b - a; L = d.length
        me = bpy.data.meshes.new(f"LSH_{name}{i}")
        import bmesh as _bm
        bm = _bm.new(); _bm.ops.create_cube(bm, size=1.0)
        for v in bm.verts: v.co = Vector((v.co.x * 0.018, v.co.y * L, v.co.z * 0.018))
        bm.to_mesh(me); bm.free(); me.materials.append(lm)
        lo = bpy.data.objects.new(f"LSH_{name}{i}", me); C.objects.link(lo); lo.parent = pk
        lo.location = (a + b) / 2
        lo.rotation_euler = d.to_track_quat('Y', 'Z').to_euler()
        leashes.append(lo)
    PACKS[name] = dict(empty=pk, offs=offs, leashes=leashes)
    for lo in leashes: key_vis(lo, 1, False)
    return pk


def use_pack(name, t0, t1, p0, p1, yaw, trot_step=3, run=True, still=False):
    """the pack's own dogs follow its empty from p0 to p1 between t0..t1 (pack parked after t1)"""
    P = PACKS[name]; pk = P["empty"]; f0, f1 = F(t0), F(t1); dogs = PACK_DOGS[name]
    key_obj(pk, f0, loc=p0, rot=(0, 0, D2R(yaw))); key_obj(pk, f1 - 1, loc=p1, rot=(0, 0, D2R(yaw))); key_obj(pk, f1, loc=PARK)
    linear(pk, f0, f1 - 1)
    for i, dn in enumerate(dogs):
        d = ob(dn); ox, oy = P["offs"][i]
        key_obj(d, f0, loc=(ox, oy, 0.0), rot=(0, 0, D2R(random.uniform(-12, 12))))
        bob = 0.08 if (run and not still) else 0.0
        if bob:
            f = f0 + i % 2
            while f < f1:
                key_obj(d, f, loc=(ox, oy, bob)); key_obj(d, f + 2, loc=(ox, oy, 0.0)); f += 4
        if still:
            sit_still(dn, f0); key_obj(ob(f"{dn}_HEAD"), f0, rot=(D2R(-10), 0, D2R(random.uniform(-20, 20))))
            key_obj(ob(f"{dn}_HEAD"), f0 + 12, rot=(D2R(5), 0, D2R(random.uniform(-20, 20))))
        else:
            trot(dn, f0, f1 - 1, step=trot_step)
        show(d, t0, t1)
    for j, lo in enumerate(P["leashes"]):
        if j < len(dogs): key_vis(lo, f0, True); key_vis(lo, f1, False)


# ====================================================================== SHOTS
def s_intro():
    N, L, J, Leo, Sam, B = rig("Narrator"), rig("Kid2"), rig("Bully"), rig("Kid1"), rig("Kid3"), rig("Brother")
    # 0.00-2.40 "In this town, everyone is trying to crack Lucia." Lucia waves on her doorstep, love-struck boys all over the lawn
    t0, t1 = 0.0, 2.40
    mood(t0, False)
    cam = (10.9, -21.4)
    boys = {"Bully": (8.6, -16.0), "Kid1": (9.8, -17.0), "Kid3": (11.6, -17.0), "Brother": (12.8, -15.9)}
    st = {"Kid2": (LX, LY, ZL, face_cheat((LX, LY), (10.5, -17), cam, 0.5))}
    for n, p in boys.items(): st[n] = (*p, ZL, face_cheat(p, (LX, LY), cam, 0.82))
    stage(t0, st)
    gest(L, F(t0), F(t1), [WAVE, WAVE2], every=7); set_face(L, F(t0), "Smiling Girl")
    for n in boys:
        a = rig(n); pose(a, F(t0), CLAP); gest(a, F(t0), F(t1), [CLAP, CLAP2], every=5 + len(n) % 3)
        set_face(a, F(t0), "Joyous Surprise" if n != "Bully" else "Super Happy Joy")
    for i, (n, p) in enumerate(boys.items()):
        h = ob(f"HEART{i}"); z0 = ZL + head_h(n) + 0.55
        place(h, t0, (p[0], p[1], z0)); place(h, t1 - 0.05, (p[0], p[1], z0 + 0.45), scale=(1.2, 1.2, 1.2)); show(h, t0, t1); park(h, F(t1))
        linear(h, F(t0), F(t1))
    shot(t0, t1, ((cam[0], cam[1], 2.9), (10.6, -14.8, 1.3)), ((cam[0] - 0.2, cam[1] + 0.7, 2.7), (10.6, -14.8, 1.3)), lens=(22, 23), fstop=8.0)
    # 2.40-3.18 "Except me." Max on his porch, treat bag in hand; his ladder leans by the house
    t0, t1 = 2.40, 3.18
    mp = (-0.4, -13.7); cam = (1.6, -17.6)
    stage(t0, {"Narrator": (*mp, 0.95, face_cheat(mp, (10, -14), cam, 0.7))})
    pose(N, F(t0), mix(HOLD, {"Upperarm.L": (-55, 0, 12)})); hold(N, F(t0) + 1, F(t1), mix(HOLD, {"Upperarm.L": (-55, 0, 12)}), amp=0.3)
    set_face(N, F(t0), "Default Roblox Face")
    shot(t0, t1, ((cam[0], cam[1], 1.95), (-0.3, -13.7, 2.0)), ((cam[0] - 0.2, cam[1] + 0.35, 1.95), (-0.3, -13.7, 2.0)), lens=(28, 30), fstop=4.0)
    # 3.18-5.66 "The day she moved in, every boy lost his mind." she walks up with a box; boys pop out of the bushes
    t0, t1 = 3.18, 5.66
    cam = (10.4, -14.2)
    p0, p1 = (10.6, -21.0), (10.6, -17.4)
    boys = {"Bully": (8.9, -18.6), "Kid1": (12.3, -18.4), "Kid3": (9.3, -20.4), "Brother": (11.9, -20.7)}
    st = {"Kid2": (*p0, ZL, 0.0)}
    for n, p in boys.items(): st[n] = (*p, ZL, face_cheat(p, p1, cam, 0.35))
    stage(t0, st)
    key_obj(L, F(t0), loc=(*p0, ZL), rot=(0, 0, 0)); key_obj(L, F(t1) - 1, loc=(*p1, ZL), rot=(0, 0, 0)); linear(L, F(t0), F(t1) - 1)
    for f in range(F(t0), F(t1), 4): pose(L, f, mix(CARRY, {"Upperleg.R": (20 * (1 if (f // 4) % 2 else -1), 0, 0), "Upperleg.L": (-20 * (1 if (f // 4) % 2 else -1), 0, 0)}))
    set_face(L, F(t0), "Smiling Girl")
    mb = ob("MOVEBOX")
    place(mb, t0, (p0[0], p0[1] + 0.38, ZL + 0.78)); place(mb, t1 - 1 / 24, (p1[0], p1[1] + 0.38, ZL + 0.78)); show(mb, t0, t1); park(mb, F(t1)); linear(mb, F(t0), F(t1))
    for i, (n, p) in enumerate(boys.items()):
        a = rig(n); fz = F(t0 + 0.25 + i * 0.3)
        CROUCH = {"Upperleg.R": (75, 0, 0), "Lowerleg.R": (-110, 0, 0), "Upperleg.L": (75, 0, 0), "Lowerleg.L": (-110, 0, 0), "Uppertorso": (25, 0, 0)}
        dz = -0.38 * CAST[n]["scale"]
        key_obj(a, F(t0), loc=(*p, ZL + dz)); key_obj(a, fz, loc=(*p, ZL + dz)); key_obj(a, fz + 4, loc=(*p, ZL + 0.1)); key_obj(a, fz + 7, loc=(*p, ZL))
        pose(a, F(t0), CROUCH); pose(a, fz, CROUCH); hold(a, fz + 4, F(t1), mix(SHOCK, {"Head": (0, 0, 0)}), amp=0.6)
        set_face(a, F(t0), "Aghast"); set_face(a, fz + 6, "Joyous Surprise")
        h = ob(f"HEART{i}"); hz = ZL + head_h(n) + 0.5
        place(h, t0 + 0.45 + i * 0.3, (p[0], p[1], hz - 0.3), scale=(0.3, 0.3, 0.3)); place(h, t0 + 0.75 + i * 0.3, (p[0], p[1], hz), scale=(1.1, 1.1, 1.1))
        place(h, t1 - 0.05, (p[0], p[1], hz + 0.35), scale=(1.2, 1.2, 1.2)); show(h, t0 + 0.45 + i * 0.3, t1); park(h, F(t1))
    shot(t0, t1, ((cam[0], cam[1], 1.7), (10.5, -19.0, 0.95)), ((cam[0], cam[1] - 0.4, 1.65), (10.5, -18.8, 0.95)), lens=(20, 21), fstop=5.6)


def s_suitors():
    N, L, J, Leo, Sam, M = rig("Narrator"), rig("Kid2"), rig("Bully"), rig("Kid1"), rig("Kid3"), rig("Coach")
    # 5.66-7.06 "Jake bought her four hundred roses." Jake at her door with a giant bouquet; a mountain of roses behind him
    t0, t1 = 5.66, 7.06
    cam = (14.3, -16.9)
    jp = (10.2, -14.15); lp = (LX + 0.1, LY)
    jy = face_cheat(jp, lp, cam, 0.45)
    stage(t0, {"Bully": (*jp, ZL, jy), "Kid2": (*lp, ZL, face_cheat(lp, jp, cam, 0.45))})
    pose(J, F(t0), GIVE); hold(J, F(t0) + 1, F(t1), GIVE, amp=0.4)
    set_face(J, F(t0), "Know It All Grin")
    pose(L, F(t0), {}); hold(L, F(t0) + 1, F(t1), {"Head": (4, 0, 0)}, amp=0.4); set_face(L, F(t0), "Skeptic")
    prop_at(ob("ROSES"), t0, 9.40, rel((*jp, ZL), jy, (0.0, 0.62, 0.82)), (0, 0, jy))
    prop_at(ob("ROSE_PILE"), t0, 9.40, (8.3, -14.6, ZL))
    shot(t0, t1, ((cam[0], cam[1], 1.55), (10.0, -13.6, 1.1)), ((cam[0] - 0.4, cam[1] + 0.35, 1.5), (10.0, -13.6, 1.1)), lens=(24, 26), fstop=4.0)
    # 7.06-7.76 "He's allergic." close, the sneeze
    t0, t1 = 7.06, 7.76
    jy2 = face_cheat(jp, lp, cam, 0.85)
    stage(t0, {"Bully": (*jp, ZL, jy2), "Kid2": (*lp, ZL, face_cheat(lp, jp, cam, 0.45))})
    pose(J, F(t0), {"Head": (0, 0, 0)}); pose(J, F(7.35), SNEEZE_A); pose(J, F(7.5), SNEEZE_B); pose(J, F(7.7), SNEEZE_B)
    set_face(J, F(t0), "Nervous"); set_face(J, F(7.35), "Aghast"); set_face(J, F(7.5), "Absolutely Shocked")
    sn = ob("SNEEZE"); hz = ZL + head_h("Bully")
    sy = jy2 + 70
    place(sn, 7.5, rel((*jp, ZL), sy, (0.0, 0.45, head_h("Bully") - 0.05)), (0, 0, sy), scale=(0.4, 0.4, 0.4))
    place(sn, t1 - 1 / 24, rel((*jp, ZL), sy, (0.0, 0.9, head_h("Bully") - 0.1)), (0, 0, sy), scale=(1.1, 1.1, 1.1)); show(sn, 7.5, t1); park(sn, F(t1))
    close(t0, t1, "Bully", (*jp, ZL), jy2 - 10, d0=1.7, d1=1.5, lens=(28, 30))
    # 7.76-9.40 "His face swelled up like a beach ball." head inflates; Lucia backs off
    t0, t1 = 7.76, 9.40
    stage(t0, {"Bully": (*jp, ZL, face_cheat(jp, lp, (13.0, -17.3), 0.8)), "Kid2": (*lp, ZL, face_cheat(lp, jp, (13.0, -17.3), 0.55))})
    head_scale("Bully", F(t0) - 1, 1.0); head_scale("Bully", F(t0), 1.0); head_scale("Bully", F(8.2), 2.25); head_scale("Bully", F(8.32), 1.95); head_scale("Bully", F(8.45), 2.1)
    head_scale("Bully", F(t1) - 1, 2.15); head_scale("Bully", F(t1), 1.0)
    pose(J, F(t0), SHOCK); hold(J, F(t0) + 1, F(t1), mix(SHOCK, {"Head": (-8, 0, 0)}), amp=0.5)
    set_face(J, F(t0), "Embarrassed")
    pose(L, F(t0), {}); pose(L, F(8.3), SHOCK); hold(L, F(8.32), F(t1), SHOCK, amp=0.4)
    key_obj(L, F(8.2), loc=(*lp, ZL)); key_obj(L, F(8.8), loc=(lp[0] + 0.35, lp[1] + 0.1, ZL))
    set_face(L, F(t0), "Skeptic"); set_face(L, F(8.3), "Disbelief")
    shot(t0, t1, ((13.0, -17.3, 1.6), (10.3, -13.5, 1.45)), ((12.8, -17.0, 1.6), (10.3, -13.5, 1.55)), lens=(26, 27), fstop=4.0)
    # 9.40-10.84 "Leo learned guitar in one night." night, Leo below her window with a guitar
    t0, t1 = 9.40, 10.84
    cam = (12.0, -18.8)
    gp = (10.7, -15.3); gy = face_cheat(gp, (10.5, -12), cam, 0.62)
    night(t0, True, fill=(11.6, -17.0, 2.6), e=260)
    stage(t0, {"Kid1": (*gp, ZL, gy)})
    gest(Leo, F(t0), F(t1), [PLAY, PLAY2], every=6); set_face(Leo, F(t0), "Daring")
    g = ob("GUITAR"); prop_at(g, t0, 12.94, rel((*gp, ZL), gy, (-0.05, 0.2, 0.62)), (0, -25, 180 + gy))
    shot(t0, t1, ((cam[0], cam[1], 1.25), (10.6, -14.2, 1.6)), ((cam[0] - 0.3, cam[1] + 0.6, 1.25), (10.6, -14.2, 1.6)), lens=(24, 25), fstop=4.0)
    # 10.84-11.80 "He knows one note." close: one note floats up
    t0, t1 = 10.84, 11.80
    gy2 = look(gp, cam)
    stage(t0, {"Kid1": (*gp, ZL, gy2)})
    pose(Leo, F(t0), PLAY); pose(Leo, F(11.2), PLAY2); pose(Leo, F(11.3), PLAY); hold(Leo, F(11.32), F(t1), PLAY, amp=0.3)
    set_face(Leo, F(t0), "Concerned"); set_face(Leo, F(11.3), "Super Happy Joy")
    nt = ob("NOTE0"); hp = rel((*gp, ZL), gy2, (0.45, 0.3, 0.55))
    place(nt, 11.25, hp, (0, 0, gy2), scale=(0.6, 0.6, 0.6)); place(nt, t1 - 1 / 24, (hp[0] , hp[1], hp[2] + 0.9), (0, 0, gy2), scale=(1.2, 1.2, 1.2)); show(nt, 11.25, t1); park(nt, F(t1))
    g = ob("GUITAR"); place(g, t0 - 1 / 24, rel((*gp, ZL), gy, (-0.05, 0.2, 0.62)), (0, -25, 180 + gy))
    place(g, t0, rel((*gp, ZL), gy2, (-0.05, 0.2, 0.62)), (0, -25, 180 + gy2)); place(g, t1 - 1 / 24, rel((*gp, ZL), gy2, (-0.05, 0.2, 0.62)), (0, -25, 180 + gy2))
    place(g, t1, rel((*gp, ZL), gy, (-0.05, 0.2, 0.62)), (0, -25, 180 + gy))
    close(t0, t1, "Kid1", (*gp, ZL), gy2 + 18, d0=1.75, d1=1.5, lens=(28, 30), up=-0.1)
    # 11.80-12.94 "He plays it very loud." Lucia at the door, hands over her ears; huge notes, shaking picture
    t0, t1 = 11.80, 12.94
    cam = (14.4, -16.4)
    stage(t0, {"Kid1": (*gp, ZL, face_cheat(gp, (LX, LY), cam, 0.5)), "Kid2": (LX, LY, ZL, face_cheat((LX, LY), gp, cam, 0.6))})
    gest(Leo, F(t0), F(t1), [PLAY, PLAY2], every=3); set_face(Leo, F(t0), "Super Happy Joy")
    pose(L, F(t0), EARS); hold(L, F(t0) + 1, F(t1), EARS, amp=0.8); set_face(L, F(t0), "Absolutely Shocked")
    for i in range(3):
        nt = ob(f"NOTE{i}"); ts = t0 + i * 0.3
        a = rel((*gp, ZL), gy, (0.3, 0.4, 0.6)); b = (a[0] - 0.4 + i * 0.4, a[1] + 1.4, a[2] + 1.4 + i * 0.3)
        place(nt, ts, a, (0, 0, 20), scale=(1.2, 1.2, 1.2)); place(nt, min(ts + 0.6, t1 - 0.05), b, (0, 0, -10), scale=(2.4, 2.4, 2.4)); show(nt, ts, t1); park(nt, F(t1))
    shot(t0, t1, ((cam[0], cam[1], 1.45), (10.6, -13.8, 1.2)), ((cam[0] - 0.2, cam[1] + 0.2, 1.45), (10.6, -13.8, 1.2)), lens=(24, 24), fstop=4.0)
    shake(t0, t1, amp=0.03, rot=0.8, scale=0.5)
    # 12.94-14.48 "Sam wrote her name in fireworks." Sam lights the rockets, bursts over the house
    t0, t1 = 12.94, 14.48
    cam = (8.6, -21.6)
    sp = (9.4, -18.2)
    night(t0, True, fill=(9.0, -20.0, 2.0), e=220)
    stage(t0, {"Kid3": (*sp, ZL, look(sp, cam))})
    pose(Sam, F(t0), POINT_UP); hold(Sam, F(t0) + 1, F(t1), POINT_UP, amp=0.5); set_face(Sam, F(t0), "Super Happy Joy")
    prop_at(ob("ROCKETS"), t0, 15.42, (10.4, -17.6, ZL), (0, 0, 15))
    for i, (x, z, ts) in enumerate(((5.5, 11.5, 13.2), (15.5, 13.5, 13.55), (10.0, 17.0, 13.9))):
        b = ob(f"FW_B{i}")
        place(b, ts, (x, -2.0, z), (90, 0, 0), scale=(0.15, 0.15, 0.15)); place(b, ts + 0.35, (x, -2.0, z), (90, 0, 0), scale=(1.0, 1.0, 1.0))
        place(b, t1 - 1 / 24, (x, -2.0, z - 0.6), (90, 0, 0), scale=(1.15, 1.15, 1.15)); show(b, ts, t1); park(b, F(t1))
    shot(t0, t1, ((cam[0], cam[1], 0.75), (10.3, -10.0, 6.2)), ((cam[0] + 0.2, cam[1] + 0.4, 0.75), (10.3, -10.0, 6.6)), lens=(18, 19), fstop=5.6)
    # 14.48-15.42 "He spelled it wrong." LUSHA in the sky, Lucia unimpressed; Sam proud
    t0, t1 = 14.48, 15.42
    cam = (10.6, -24.2)
    stage(t0, {"Kid2": (LX, LY, ZL, 180 + 8), "Kid3": (8.3, -17.6, ZL, look((8.3, -17.6), cam))})
    pose(L, F(t0), mix(CROSS, {"Head": (-12, 0, 0)})); hold(L, F(t0) + 1, F(t1), mix(CROSS, {"Head": (-12, 0, 0)}), amp=0.3); set_face(L, F(t0), "Mildly Irritated Face")
    pose(Sam, F(t0), TADA if "TADA" in globals() else HANDS_UP); hold(Sam, F(t0) + 1, F(t1), HANDS_UP, amp=0.6); set_face(Sam, F(t0), "Super Happy Joy")
    prop_at(ob("FW_TEXT"), t0, t1, (10.5, -1.0, 13.0), (90, 0, 0), scale=(0.82, 0.82, 0.82))
    shot(t0, t1, ((cam[0], cam[1], 1.3), (10.5, -9.0, 7.6)), ((cam[0], cam[1] + 0.5, 1.3), (10.5, -9.0, 7.8)), lens=(18, 18), fstop=8.0)
    # 15.42-16.98 "Even the mayor built her a statue." daylight, the mayor whips off the sheet
    t0, t1 = 15.42, 16.98
    night(t0, False)
    stx = (2.6, -21.2); cam = (2.7, -26.6)
    mp_ = (1.2, -21.9); lp2 = (4.0, -22.7); k1, k3 = (0.3, -23.3), (4.7, -23.9)
    stage(t0, {"Coach": (*mp_, ZL, face_cheat(mp_, stx, cam, 0.6)), "Kid2": (*lp2, ZL, face_cheat(lp2, stx, cam, 0.55)),
               "Kid1": (*k1, ZL, face_cheat(k1, stx, cam, 0.6)), "Kid3": (*k3, ZL, face_cheat(k3, stx, cam, 0.6))})
    pose(M, F(t0), POINT); pose(M, F(15.9), UNVEIL); hold(M, F(15.95), F(t1), UNVEIL, amp=0.4)
    set_face(M, F(t0), "Joyous Surprise"); set_face(M, F(15.9), "Super Happy Joy")
    for a in (Leo, Sam): pose(a, F(t0), CLAP); gest(a, F(15.95), F(t1), [CLAP, CLAP2], every=5); set_face(a, F(t0), "Joyous Surprise")
    pose(L, F(t0), {}); hold(L, F(t0) + 1, F(t1), {"Head": (-6, 0, 0)}, amp=0.3); set_face(L, F(t0), "Smiling Girl"); set_face(L, F(16.1), "Concerned")
    prop_at(ob("STATUE"), t0, 18.36, (*stx, ZL))
    sh = ob("SHEET"); place(sh, t0, (*stx, ZL)); place(sh, 15.9, (stx[0], stx[1], ZL)); place(sh, 16.05, (stx[0] - 1.2, stx[1], ZL + 1.2), (0, -40, 0)); show(sh, t0, 16.06); park(sh, F(16.06))
    prop_at(ob("SHEET_PILE"), 16.06, 18.36, (stx[0] - 1.05, stx[1] - 0.6, ZL))
    shot(t0, t1, ((cam[0], cam[1], 1.75), (2.5, -22.0, 1.5)), ((cam[0] - 0.1, cam[1] + 0.5, 1.75), (2.5, -22.0, 1.55)), lens=(20, 21), fstop=5.6)
    # 16.98-18.36 "It looks like a potato." close on the potato, Lucia beside it, unimpressed
    t0, t1 = 16.98, 18.36
    cam = (4.05, -25.0)
    lp3 = (3.85, -22.1)
    stage(t0, {"Kid2": (*lp3, ZL, face_cheat(lp3, stx, cam, 0.7)), "Coach": (*mp_, ZL, face_cheat(mp_, stx, cam, 0.6))})
    pose(L, F(t0), mix(CROSS, {"Head": (0, 0, 8)})); hold(L, F(t0) + 1, F(t1), CROSS, amp=0.3); set_face(L, F(t0), "Skeptic")
    pose(M, F(t0), UNVEIL); hold(M, F(t0) + 1, F(t1), UNVEIL, amp=0.3); set_face(M, F(t0), "Super Happy Joy")
    shot(t0, t1, ((cam[0], cam[1], 1.65), (3.05, -21.4, 1.75)), ((cam[0] - 0.15, cam[1] + 0.35, 1.7), (3.05, -21.4, 1.8)), lens=(26, 28), fstop=4.0)


def s_dogs():
    N, L, J, Leo, Sam, B = rig("Narrator"), rig("Kid2"), rig("Bully"), rig("Kid1"), rig("Kid3"), rig("Brother")
    six = PUPS[:6]
    # 18.36-18.80 "Me?" Max deadpan, leashes in hand
    t0, t1 = 18.36, 18.80
    mp = (-5.2, SWY); cam = (-2.0, SWY - 0.3)
    stage(t0, {"Narrator": (*mp, ZW, look(mp, cam))})
    pose(N, F(t0), LEASH); hold(N, F(t0) + 1, F(t1), LEASH, amp=0.3); set_face(N, F(t0), "Default Roblox Face")
    use_pack("M", t0, t1, (*mp, ZW), (mp[0] + 0.3, mp[1], ZW), look(mp, cam), run=False, trot_step=5)
    close(t0, t1, "Narrator", (*mp, ZW), look(mp, cam), d0=1.4, d1=1.25, lens=(30, 32))
    # 18.80-20.44 "I just walk dogs after school." walking toward us behind six dogs
    t0, t1 = 18.80, 20.44
    p0, p1 = (-7.4, SWY), (-4.4, SWY)
    stage(t0, {"Narrator": (*p0, ZW, -90)})
    walk(N, F(t0), F(t1), (*p0, ZW), (*p1, ZW))
    for f in range(F(t0), F(t1), 8): pass
    set_face(N, F(t0), "Default Roblox Face")
    use_pack("M", t0, t1, (*p0, ZW), (*p1, ZW), -90)
    shot(t0, t1, ((-0.9, SWY - 1.7, 1.35), (-6.4, SWY, 0.95)), ((-0.5, SWY - 1.7, 1.35), (-3.8, SWY, 0.9)), lens=(28, 30), fstop=4.0)
    # 20.44-21.08 "Six of them." the six, low and close
    t0, t1 = 20.44, 21.08
    stage(t0, {"Narrator": (-3.0, SWY, ZW, -90)})
    pose(N, F(t0), LEASH)
    use_pack("M", t0, t1, (-3.0, SWY, ZW), (-2.95, SWY, ZW), -90, still=True)
    shot(t0, t1, ((0.95, SWY - 0.15, 0.55), (-1.2, SWY, 0.42)), ((0.8, SWY - 0.15, 0.52), (-1.2, SWY, 0.42)), lens=(24, 25), fstop=2.8)
    # 21.08-22.22 "Mostly, they walk me." Max skiing along behind them, heels dragging
    t0, t1 = 21.08, 22.22
    p0, p1 = (-7.6, SWY), (-3.6, SWY)
    stage(t0, {"Narrator": (*p0, ZW + 0.05, -90)})
    key_obj(N, F(t0), loc=(*p0, ZW + 0.05), rot=(D2R(22), 0, D2R(-90))); key_obj(N, F(t1) - 1, loc=(*p1, ZW + 0.05), rot=(D2R(22), 0, D2R(-90)))
    for i, f in enumerate(range(F(t0) + 3, F(t1) - 2, 7)):
        key_obj(N, f, loc=(p0[0] + (p1[0] - p0[0]) * (f - F(t0)) / (F(t1) - 1 - F(t0)), SWY, ZW + (0.28 if i % 2 else 0.05)), rot=(D2R(22 + (6 if i % 2 else 0)), 0, D2R(-90)))
    linear(N, F(t0), F(t1))
    pose(N, F(t0), DRAG); gest(N, F(t0), F(t1), [DRAG, mix(DRAG, {"Upperleg.R": (-20, 0, 0), "Upperleg.L": (20, 0, 0)})], every=4)
    set_face(N, F(t0), "Absolutely Shocked")
    use_pack("M", t0, t1, (p0[0], p0[1], ZW), (p1[0], p1[1], ZW), -90, trot_step=2)
    shot(t0, t1, ((0.3, SWY - 1.9, 1.15), (-6.0, SWY, 0.8)), ((0.8, SWY - 1.9, 1.15), (-2.6, SWY, 0.8)), lens=(28, 30), fstop=4.0)
    shake(t0, t1, amp=0.02, rot=0.6, scale=0.5)
    # 22.22-23.58 "Everyone laughs at the dog hair." covered in fur; the boys howl; Lucia looks over
    t0, t1 = 22.22, 23.58
    mp = (-0.6, SWY); cam = (-0.4, -33.4)
    kids = {"Bully": (-2.4, -24.9), "Kid1": (-0.9, -24.2), "Kid3": (0.9, -24.8)}
    st = {"Narrator": (*mp, ZW, look(mp, cam) + 10), "Kid2": (3.6, -22.2, ZL, face_cheat((3.6, -22.2), mp, cam, 0.5))}
    for n, p in kids.items(): st[n] = (*p, ZL, face_cheat(p, mp, cam, 0.6))
    stage(t0, st)
    pose(N, F(t0), mix(SHRUG, {"Head": (14, 0, 0)})); hold(N, F(t0) + 1, F(t1), mix(SHRUG, {"Head": (12, 0, 0)}), amp=0.3)
    set_face(N, F(t0), "Mildly Irritated Face")
    for n in kids:
        a = rig(n); gest(a, F(t0), F(t1), [LAUGH, mix(POINT, {"Uppertorso": (12, 0, 0)})], every=6); set_face(a, F(t0), "Laughing Fun Face")
    pose(L, F(t0), {}); hold(L, F(t0) + 1, F(t1), {"Head": (6, 0, -10)}, amp=0.3); set_face(L, F(t0), "Smiling Girl")
    show(ob("FUR"), t0, t1)
    use_pack("M", t0, t1, (*mp, ZW), (*mp, ZW), look(mp, cam) + 10, still=True)
    shot(t0, t1, ((cam[0], cam[1], 1.45), (-0.4, -25.6, 1.0)), ((cam[0], cam[1] + 0.5, 1.45), (-0.4, -25.6, 1.0)), lens=(22, 23), fstop=5.6)


def s_cat():
    N, L, J, Leo, Sam, B = rig("Narrator"), rig("Kid2"), rig("Bully"), rig("Kid1"), rig("Kid3"), rig("Brother")
    C = ob("CAT")
    c0 = (10.9, -11.55); c0z = roof_z(*c0)
    top = (10.6, -9.3); topz = roof_z(*top)
    REPORT.append(("roof", round(c0z, 2), round(topz, 2)))
    # 23.58-25.40 "Then Lucia's cat got stuck on the roof." cat at the edge, meowing; Lucia below
    t0, t1 = 23.58, 25.40
    cam = (12.9, -18.2)
    lp = (10.9, -14.6)
    stage(t0, {"Kid2": (*lp, ZL, face_cheat(lp, c0, cam, 0.72))})
    pose(L, F(t0), mix(LOOKUP, {"Upperarm.R": (60, 0, 10), "Lowerarm.R": (90, 0, 0)})); hold(L, F(t0) + 1, F(t1), mix(LOOKUP, {"Upperarm.R": (60, 0, 10), "Lowerarm.R": (90, 0, 0)}), amp=0.4)
    set_face(L, F(t0), "Concerned")
    show(C, t0); cat_at(t0, (c0[0], c0[1], c0z), 180, -20); cat_meow(t0, t1)
    shot(t0, t1, ((cam[0], cam[1], 1.1), (10.9, -12.6, 3.2)), ((cam[0] - 0.2, cam[1] + 0.6, 1.15), (10.9, -12.6, 3.4)), lens=(22, 23), fstop=5.6)
    # 25.40-26.78 "Every boy in town showed up." they sprint onto the lawn toward us (camera over the door)
    t0, t1 = 25.40, 26.78
    runs = {"Bully": ((7.4, -20.0), (9.2, -15.9)), "Kid1": ((13.8, -19.8), (11.9, -16.1)), "Kid3": ((9.6, -22.5), (10.0, -17.0)),
            "Brother": ((12.6, -22.8), (11.2, -17.8))}
    st = {}
    for n, (a, b) in runs.items(): st[n] = (*a, ZL, 0)
    stage(t0, st)
    for n, (a, b) in runs.items():
        walk(rig(n), F(t0), F(t1 - 0.25), (*a, ZL), (*b, ZL), run=True)
        pose(rig(n), F(t1 - 0.2), mix(LOOKUP, SHOCK)); set_face(rig(n), F(t0), "Daring")
    shot(t0, t1, ((10.5, -13.3, 2.3), (10.6, -18.6, 0.95)), ((10.5, -13.3, 2.35), (10.6, -18.0, 0.95)), lens=(22, 23), fstop=5.6)
    # 26.78-28.30 "Jake's ladder was too short." from the cat's view: Jake stretching off a tiny ladder
    t0, t1 = 26.78, 28.30
    lad = (9.75, -12.95)
    jp = (9.75, -12.55)
    stage(t0, {"Bully": (*jp, ZL + 1.05, 180.0), "Kid1": (11.9, -14.4, ZL, 25), "Kid2": (8.4, -14.6, ZL, -20)})
    prop_at(ob("LADDER_S"), t0, t1, (lad[0], lad[1], ZL), (-18, 0, 0))
    RJ = mix(REACH, {"Head": (22, 0, 0), "Uppertorso": (6, 0, 0), "Upperarm.R": (165, 0, -25), "Upperarm.L": (155, 0, 25)})
    gest(J, F(t0), F(t1), [RJ, mix(RJ, {"Upperarm.R": (-15, 0, 0)})], every=5)
    set_face(J, F(t0), "Daring"); set_face(J, F(27.6), "Absolutely Shocked")
    for a in (Leo, L): pose(a, F(t0), LOOKUP); hold(a, F(t0) + 1, F(t1), LOOKUP, amp=0.4)
    set_face(Leo, F(t0), "Concerned"); set_face(L, F(t0), "Nervous")
    cat_at(t0, (c0[0], c0[1], c0z), 200, -20); cat_meow(t0, t1, 8)
    shot(t0, t1, ((10.6, -17.2, 2.4), (10.1, -12.4, 3.7)), ((10.55, -16.8, 2.45), (10.1, -12.4, 3.8)), lens=(19, 20), fstop=5.6)
    # 28.30-29.08 "Leo played his note." from the roof: Leo strums, a note flies up
    t0, t1 = 28.30, 29.08
    gp = (11.4, -13.9)
    stage(t0, {"Kid1": (*gp, ZL, 0.0), "Bully": (9.4, -14.6, ZL, -15), "Kid2": (10.3, -15.2, ZL, 0)})
    pose(Leo, F(t0), mix(PLAY, {"Head": (-30, 0, 0)})); pose(Leo, F(28.55), mix(PLAY2, {"Head": (-30, 0, 0)})); hold(Leo, F(28.6), F(t1), mix(PLAY, {"Head": (-30, 0, 0)}), amp=0.3)
    set_face(Leo, F(t0), "Super Happy Joy")
    for a in (J, L): pose(a, F(t0), LOOKUP)
    set_face(J, F(t0), "Absolutely Shocked"); set_face(L, F(t0), "Concerned")
    head_scale("Bully", F(t0), 1.0)
    prop_at(ob("GUITAR"), t0, t1, rel((*gp, ZL), 0.0, (-0.05, 0.2, 0.62)), (0, -25, 180))
    nt = ob("NOTE1"); a = rel((*gp, ZL), 0.0, (0.3, 0.35, 0.8))
    place(nt, 28.5, a, (0, 0, 180), scale=(1.4, 1.4, 1.4)); place(nt, t1 - 1 / 24, (a[0], a[1] + 0.8, a[2] + 1.6), (0, 0, 180), scale=(2.2, 2.2, 2.2)); show(nt, 28.5, t1); park(nt, F(t1))
    cat_at(t0, (c0[0], c0[1], c0z), 180, -20)
    shot(t0, t1, ((11.65, -11.45, c0z + 0.4), (11.0, -14.3, 1.3)), ((11.65, -11.5, c0z + 0.3), (11.0, -14.3, 1.3)), lens=(32, 34), fstop=5.6)
    # 29.08-30.50 "The cat climbed higher." up the roof to the very top, then looks down at us
    t0, t1 = 29.08, 30.50
    cam = (11.8, -18.6)
    stage(t0, {})
    n = 6
    for i in range(n + 1):
        k = i / n; x = c0[0] + (top[0] - c0[0]) * k; y = c0[1] + (top[1] - c0[1]) * k
        cat_at(t0 + (29.95 - t0) * k, (x, y, roof_z(x, y)), 0, 28 if i < n else 0)
    rc = (12.7, -11.6, topz + 0.55)
    cat_at(30.15, (top[0], top[1], topz), yaw_to2(top, rc), 0); cat_meow(30.15, t1, 6)
    shot(t0, t1, (rc, (c0[0], c0[1] + 0.3, c0z + 0.25)), ((rc[0], rc[1] + 0.3, rc[2]), (top[0], top[1], topz + 0.25)), lens=(24, 26), fstop=4.0)
    # 30.50-31.80 "Sam bounced up on a trampoline." boing boing BOING
    t0, t1 = 30.50, 31.80
    tp = (12.6, -14.6); cam = (14.6, -18.6)
    stage(t0, {"Kid3": (*tp, ZL + 0.7, look(tp, cam)), "Kid2": (9.2, -16.6, ZL, face_cheat((9.2, -16.6), tp, cam, 0.6))})
    prop_at(ob("TRAMPOLINE"), t0, t1, (*tp, ZL))
    zs = [(30.5, 0.7), (30.75, 2.4), (31.0, 0.7), (31.3, 3.3), (31.6, 0.7), (31.79, 2.6)]
    for tt, zz in zs: key_obj(Sam, F(tt), loc=(*tp, ZL + zz))
    pose(Sam, F(t0), ARMS_UP); gest(Sam, F(t0), F(t1), [ARMS_UP, mix(ARMS_UP, {"Upperleg.R": (40, 0, 0), "Lowerleg.R": (-60, 0, 0)})], every=6)
    set_face(Sam, F(t0), "Super Happy Joy")
    pose(L, F(t0), LOOKUP); hold(L, F(t0) + 1, F(t1), LOOKUP, amp=0.3); set_face(L, F(t0), "Disbelief")
    cat_at(t0, (top[0], top[1], topz), 185, 0)
    shot(t0, t1, ((cam[0], cam[1], 1.8), (12.3, -14.4, 2.3)), ((cam[0] - 0.2, cam[1] + 0.3, 2.0), (12.3, -14.4, 2.7)), lens=(20, 20), fstop=5.6)
    # 31.80-32.76 "Now he's stuck too." Sam clinging on the roof beside the cat
    t0, t1 = 31.80, 32.76
    sp = (10.75, -11.2); spz = roof_z(*sp)
    cam = (11.9, -15.4)
    stage(t0, {"Kid3": (sp[0], sp[1], spz - 0.15, look(sp, cam))})
    pose(Sam, F(t0), CLING); hold(Sam, F(t0) + 1, F(t1), CLING, amp=0.8); set_face(Sam, F(t0), "Nervous")
    cpt = (11.3, -10.9); cat_at(t0, (cpt[0], cpt[1], roof_z(*cpt)), yaw_to2(cpt, cam), 0); cat_meow(t0, t1, 8)
    shot(t0, t1, ((cam[0], cam[1], 4.6), (10.7, -10.6, spz + 0.45)), ((cam[0] - 0.15, cam[1] + 0.4, 4.7), (10.7, -10.6, spz + 0.5)), lens=(30, 32), fstop=4.0)


def s_win():
    N, L, J, Leo, Sam, B = rig("Narrator"), rig("Kid2"), rig("Bully"), rig("Kid1"), rig("Kid3"), rig("Brother")
    C = ob("CAT")
    top = (10.6, -9.3); topz = roof_z(*top)
    edge = (10.4, -11.75); edgez = roof_z(*edge)
    mp = (10.25, -15.0)
    # 32.76-34.12 "I just shook a bag of treats." from the roof: Max calmly shakes the bag
    t0, t1 = 32.76, 34.12
    stage(t0, {"Narrator": (*mp, ZL, 0.0), "Bully": (8.6, -16.4, ZL, 20), "Kid1": (12.0, -16.6, ZL, -20), "Kid2": (9.1, -15.3, ZL, 30)})
    gest(N, F(t0), F(t1), [SHAKE_A, SHAKE_B], every=3); set_face(N, F(t0), "Default Roblox Face")
    for a in (J, Leo): pose(a, F(t0), mix(CROSS, LOOKUP)); set_face(a, F(t0), "Skeptic")
    pose(L, F(t0), {"Head": (-10, 0, -20)}); set_face(L, F(t0), "Concerned")
    show(ob("TREATBAG"), t0, 36.20)
    cat_at(t0, (top[0], top[1], topz), 180, 0)
    for k, tt in enumerate((33.3, 33.6, 33.9)):
        x = top[0] + (edge[0] - top[0]) * (k + 1) / 3; y = top[1] + (edge[1] - top[1]) * (k + 1) / 3
        cat_at(tt, (x, y, roof_z(x, y)), 180, -25)
    shot(t0, t1, ((9.7, -11.6, edgez + 0.5), (10.2, -15.1, 1.05)), ((9.7, -11.7, edgez + 0.4), (10.2, -15.1, 1.05)), lens=(26, 27), fstop=4.0)
    # 34.12-36.20 "The cat jumped straight into my arms." the leap
    t0, t1 = 34.12, 36.20
    cam = (15.6, -16.2)
    my = face_cheat(mp, edge, cam, 0.45)
    stage(t0, {"Narrator": (*mp, ZL, my), "Kid2": (8.4, -15.9, ZL, face_cheat((8.4, -15.9), mp, cam, 0.55))})
    arms = rel((*mp, ZL), my, (0.0, 0.36, 0.78))
    cat_at(t0, (edge[0], edge[1], edgez), 180, -25); cat_at(34.55, (edge[0], edge[1] - 0.05, edgez - 0.05), 180, -10)
    for i in range(1, 7):
        k = i / 6; x = edge[0] + (arms[0] - edge[0]) * k; y = edge[1] + (arms[1] - edge[1]) * k
        z = edgez + (arms[2] - edgez) * k + 1.4 * math.sin(math.pi * k) * (1 - k * 0.3)
        cat_at(34.55 + 0.6 * k, (x, y, z), 180 + my * 0, -35 + 50 * k)
    cat_at(35.2, arms, my + 90, 0); cat_at(t1 - 1 / 24, arms, my + 90, 0)
    pose(N, F(t0), mix(SHAKE_A, {"Head": (-30, 0, 0)})); pose(N, F(34.9), CATCH); pose(N, F(35.2), CRADLE); hold(N, F(35.22), F(t1), CRADLE, amp=0.3)
    set_face(N, F(t0), "Default Roblox Face"); set_face(N, F(35.2), "Awkward Grin")
    pose(L, F(t0), LOOKUP); pose(L, F(35.25), SHOCK); set_face(L, F(t0), "Nervous"); set_face(L, F(35.25), "Absolutely Shocked")
    shot(t0, t1, ((cam[0], cam[1], 2.6), (10.8, -13.6, 2.9)), ((cam[0] - 0.4, cam[1] + 0.2, 2.2), (10.4, -14.6, 1.6)), lens=(22, 24), fstop=5.6)
    # 36.20-37.02 "Lucia stared at me." close on her
    t0, t1 = 36.20, 37.02
    lp = (9.15, -15.35); cam = (8.6, -18.6)
    stage(t0, {"Kid2": (*lp, ZL, face_cheat(lp, mp, cam, 0.55)), "Narrator": (*mp, ZL, face_cheat(mp, lp, cam, 0.3))})
    pose(L, F(t0), {"Head": (4, 0, 0)}); hold(L, F(t0) + 1, F(t1), {"Head": (4, 0, 0)}, amp=0.2); set_face(L, F(t0), "Absolutely Shocked"); set_face(L, F(36.7), "Smiling Girl")
    pose(N, F(t0), CRADLE)
    cy = face_cheat(mp, lp, cam, 0.3)
    cat_at(t0, rel((*mp, ZL), cy, (0.0, 0.36, 0.78)), cy + 90, 0)
    close(t0, t1, "Kid2", (*lp, ZL), look(lp, cam), d0=1.3, d1=1.1, lens=(30, 32))
    # 37.02-38.14 "You didn't even try." the two of them, cat purring
    t0, t1 = 37.02, 38.14
    cam = (9.9, -19.0)
    ly, myy = face_cheat(lp, mp, cam, 0.5), face_cheat(mp, lp, cam, 0.5)
    stage(t0, {"Kid2": (*lp, ZL, ly), "Narrator": (*mp, ZL, myy)})
    pose(L, F(t0), {"Upperarm.R": (30, 0, -10)}); hold(L, F(t0) + 1, F(t1), {"Head": (0, 0, 0)}, amp=0.4); set_face(L, F(t0), "Smiling Girl")
    pose(N, F(t0), CRADLE); hold(N, F(t0) + 1, F(t1), CRADLE, amp=0.3); set_face(N, F(t0), "Awkward Grin")
    cat_at(t0, rel((*mp, ZL), myy, (0.0, 0.36, 0.78)), myy + 90, 0)
    h = ob("HEART4"); hp = (lp[0], lp[1], ZL + head_h("Kid2") + 0.5)
    place(h, 37.4, hp, scale=(0.3, 0.3, 0.3)); place(h, 37.6, hp, scale=(0.9, 0.9, 0.9)); place(h, t1 - 1 / 24, (hp[0], hp[1], hp[2] + 0.25), scale=(1.0, 1.0, 1.0)); show(h, 37.4, t1); park(h, F(t1))
    shot(t0, t1, ((cam[0], cam[1], 1.35), (9.7, -15.2, 1.15)), ((cam[0], cam[1] + 0.45, 1.35), (9.7, -15.2, 1.15)), lens=(28, 30), fstop=2.8)
    park(C, F(38.14))


def s_after():
    N, L, J, Leo, Sam, B = rig("Narrator"), rig("Kid2"), rig("Bully"), rig("Kid1"), rig("Kid3"), rig("Brother")
    # 38.14-39.98 "Now every boy in town walks dogs." Leo and Sam towed down the street by packs
    t0, t1 = 38.14, 39.98
    a0, a1 = (-7.0, SWY), (-3.6, SWY)
    b0, b1 = (-8.6, -26.2), (-5.2, -26.2)
    stage(t0, {"Kid1": (*a0, ZW, -90), "Kid3": (*b0, ZL, -90)})
    for a, p0, p1, z in ((Leo, a0, a1, ZW), (Sam, b0, b1, ZL)):
        walk(a, F(t0), F(t1), (*p0, z), (*p1, z), run=True)
    set_face(Leo, F(t0), "Aghast"); set_face(Sam, F(t0), "Nervous")
    use_pack("L", t0, t1, (*a0, ZW), (*a1, ZW), -90, trot_step=2)
    use_pack("S", t0, t1, (*b0, ZL), (*b1, ZL), -90, trot_step=2)
    shot(t0, t1, ((0.4, SWY - 1.9, 1.3), (-5.8, -27.0, 0.85)), ((0.9, SWY - 1.9, 1.3), (-3.6, -27.0, 0.85)), lens=(30, 32), fstop=5.6)
    # 39.98-41.02 "Jake walks nine." nine dogs, one very unhappy Jake
    t0, t1 = 39.98, 41.02
    p0, p1 = (-6.4, SWY), (-3.8, SWY)
    stage(t0, {"Bully": (*p0, ZW + 0.05, -90)})
    key_obj(J, F(t0), loc=(*p0, ZW + 0.05), rot=(D2R(24), 0, D2R(-90))); key_obj(J, F(t1) - 1, loc=(*p1, ZW + 0.05), rot=(D2R(24), 0, D2R(-90))); linear(J, F(t0), F(t1))
    gest(J, F(t0), F(t1), [DRAG, mix(DRAG, {"Upperleg.R": (-20, 0, 0), "Upperleg.L": (20, 0, 0)})], every=4)
    set_face(J, F(t0), "Crying")
    use_pack("J", t0, t1, (*p0, ZW), (*p1, ZW), -90, trot_step=2)
    shot(t0, t1, ((0.6, SWY - 2.1, 1.35), (-4.6, SWY, 0.85)), ((1.0, SWY - 2.1, 1.35), (-3.0, SWY, 0.85)), lens=(30, 32), fstop=4.0)
    shake(t0, t1, amp=0.02, rot=0.5, scale=0.5)
    # 41.02-42.80 "Today, Lucia asked me to the dance." Lucia at Max's porch with a pink card
    t0, t1 = 41.02, 42.80
    mp = (-1.7, -14.1); lp = (-2.15, -16.5); cam = (0.4, -18.9)
    stage(t0, {"Narrator": (*mp, 0.95, face_cheat(mp, lp, cam, 0.55)), "Kid2": (*lp, ZL, face_cheat(lp, mp, cam, 0.5))})
    pose(L, F(t0), GIVE); hold(L, F(t0) + 1, F(t1), GIVE, amp=0.3); set_face(L, F(t0), "Smiling Girl")
    pose(N, F(t0), CRADLE); pose(N, F(41.8), mix(CRADLE, {"Upperarm.R": (30, 0, -30)})); hold(N, F(41.85), F(t1), mix(CRADLE, {"Upperarm.R": (30, 0, -30)}), amp=0.3)
    set_face(N, F(t0), "Nervous"); set_face(N, F(41.9), "Awkward Grin")
    ly = face_cheat(lp, mp, cam, 0.5)
    prop_at(ob("INVITE"), t0, t1, rel((*lp, ZL), ly, (0.0, 0.5, 0.95)), (0, 0, ly + 180))
    my = face_cheat(mp, lp, cam, 0.55)
    cat_at(t0, rel((*mp, 0.95), my, (0.0, 0.36, 0.78)), my + 90, 0); show(ob("CAT"), t0)
    for i in range(2):
        h = ob(f"HEART{i}"); hp = (lp[0] + (i - 0.5) * 0.6, lp[1], ZL + head_h("Kid2") + 0.45)
        ts = 41.6 + i * 0.3
        place(h, ts, hp, scale=(0.3, 0.3, 0.3)); place(h, ts + 0.25, (hp[0], hp[1], hp[2] + 0.15), scale=(0.9, 0.9, 0.9))
        place(h, t1 - 1 / 24, (hp[0], hp[1], hp[2] + 0.5), scale=(1.0, 1.0, 1.0)); show(h, ts, t1); park(h, F(t1))
    shot(t0, t1, ((cam[0], cam[1], 1.75), (-1.9, -15.3, 1.45)), ((cam[0] - 0.35, cam[1] + 0.45, 1.75), (-1.9, -15.3, 1.45)), lens=(26, 28), fstop=4.0)
    # 42.80-END "She can never find out who put that cat on the roof." flashback: last night, Max on his ladder, cat, treats... shh.
    t0, t1 = 42.80, END_T
    night(t0, True, fill=(12.0, -15.5, 3.0), e=320)
    lad = (8.6, -13.75)
    zstep = 2.55
    yl = lad[1] + (zstep - ZL) * math.tan(D2R(19.8)) + 0.15
    mp = (lad[0], yl); cam = (12.2, -17.6)
    my0 = face_cheat(mp, (8.6, -11), cam, 0.35)
    stage(t0, {"Narrator": (*mp, zstep, my0)})
    lg = ob("LADDER_L"); prop_at(lg, t0, t1 + 1, (lad[0], lad[1], ZL), (-19.8, 0, 0), scale=(1, 1, 0.85))
    pose(N, F(t0), mix(CLIMB, {"Upperarm.R": (165, 0, -20)})); pose(N, F(43.6), mix(CLIMB, {"Upperarm.R": (120, 0, -20)}))
    set_face(N, F(t0), "Mischievous")
    # the cat goes from his arm to the roof; treats laid out
    cpos = (8.9, -12.3); cz = roof_z(*cpos)
    cat_at(t0, (mp[0] + 0.25, mp[1] + 0.55, zstep + 1.25), 0, 0); cat_at(43.5, (cpos[0], cpos[1], cz), 20, -20); cat_meow(43.6, t1, 7)
    show(ob("CAT"), t0)
    prop_at(ob("TREATS"), t0, t1 + 1, (cpos[0] - 0.25, cpos[1] + 0.35, roof_z(cpos[0] - 0.25, cpos[1] + 0.35) + 0.02), (0, 0, 60))
    show(ob("TREATBAG"), t0)
    my1 = look(mp, cam)
    key_obj(N, F(43.95), rot=(0, 0, D2R(my0))); key_obj(N, F(44.25), rot=(0, 0, D2R(my1)))
    pose(N, F(44.2), mix(SHUSH, {"Upperleg.R": (40, 0, 0), "Lowerleg.R": (-50, 0, 0)})); hold(N, F(44.25), F(t1), mix(SHUSH, {"Upperleg.R": (40, 0, 0), "Lowerleg.R": (-50, 0, 0)}), amp=0.2)
    set_face(N, F(44.2), "Sly Guy Face")
    hc = Vector((mp[0], mp[1], zstep + head_h("Narrator")))
    shot(t0, t1, ((cam[0], cam[1], 2.2), (9.0, -12.8, 3.6)), ((mp[0] + 1.75, mp[1] - 1.55, zstep + 1.3), tuple(hc)), lens=(24, 30), fstop=2.8)


# ====================================================================== build
def lucia_init():
    f = 1
    hide_snow()
    for cn in ("PARTY_K", "PAWPROPS", "PAW_STREET", "PAW_FX", "PAW_MAIL", "INSERT_PAW", "SET_Junk", "PIGEON_A", "PIGEON_B", "PROPS",
               "CLIMB", "GLOBE", "GIANT_ROOM", "SNOWPROPS", "SNOW", "SET_Court", "SET_Store", "SET_Class", "SET_School"):
        for m in coll_meshes(cn): key_vis(m, f, False)
    for nm in ("SN_Disc", "BIGFLAKES_M", "Coach_Acc_607702162", "CL_Rain", "MAIL_Puddle", "FLAKES", "FLAKES_STILL"):
        o = bpy.data.objects.get(nm)
        if o:
            for m in meshes(o): key_vis(m, f, False)
            if o.type == 'MESH': key_vis(o, f, False)
    if bpy.data.objects.get("CLOUD_ROOT"):
        for m in meshes(ob("CLOUD_ROOT")): key_vis(m, f, False)
    def att(o, n, bone, off, rot=(0, 0, 0), metres=True):
        attach(o, n, bone, off, rot)
        k = 1 / sc_of(n) if metres else 1.0; o.scale = (k, k, k)
    att(ob("TOPHAT"), "Coach", "Head", (0, 0, 1.4), metres=False)
    att(ob("SASH"), "Coach", "Uppertorso", (0, 0, 0.35), metres=False)
    att(ob("FUR"), "Narrator", "Uppertorso", (0, 0, 0.0), metres=False)
    att(ob("TREATBAG"), "Narrator", "Hand.R", (0, 0.55, 0.0), (0, 0, 0))
    # every Lucia prop starts hidden + parked
    LC = bpy.data.collections["LUCIA"]
    for o in list(LC.objects):
        if o.parent is None:
            key_obj(o, f, loc=PARK)
    for o in [x for x in list(LC.all_objects) if x and x.type == 'MESH']: key_vis(o, f, False)
    # fill light for the night shots
    if not bpy.data.objects.get("LU_FILL"):
        Ld = bpy.data.lights.new("LU_FILL", 'POINT'); Ld.color = (0.75, 0.82, 1.0); Ld.shadow_soft_size = 1.5
        lo = bpy.data.objects.new("LU_FILL", Ld); LC.objects.link(lo)
    key_energy("LU_FILL", 1, 0.0)
    # packs (leashes), attachments
    for nm, k in (("M", 6), ("L", 3), ("S", 3), ("J", 9)):
        pk = make_pack(nm, k)
        for i, dn in enumerate(PACK_DOGS[nm]):
            d = ob(dn); d.parent = pk; ox, oy = PACKS[nm]["offs"][i]
            key_obj(d, f, loc=(ox, oy, 0.0))
    for o in (ob("TOPHAT"), ob("SASH")):
        for m in meshes(o): key_vis(m, f, True)
    for n in ("Bully",):
        head_scale(n, 1, 1.0)
    show(ob("TREATBAG"), 2.40, 3.18)


def build_lucia():
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T)
    CUTS.clear(); REPORT.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera(); CAM.data.clip_end = 900
    lucia_init()
    s_intro(); s_suitors(); s_dogs(); s_cat(); s_win(); s_after()
    finalize_cuts()
    for idb in [bpy.context.scene.world.node_tree] + [o.data for o in bpy.data.objects if o.type == 'LIGHT']:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'
    sc["cuts"] = sorted(set(CUTS))
    return REPORT
