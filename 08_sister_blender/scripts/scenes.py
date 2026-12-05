"""
scenes.py — every shot of "My little sister copies people", timed to VO_full_Roger.mp3 (48.33 s, 24 fps).
exec order inside Blender:  sister_chars.py -> anim_core.py -> scenes.py ; then build_all()
"""
import bpy, math, random
from mathutils import Vector, Matrix

V = Vector
Z_LAWN = 0.29
ROOF_Z = 9.51

# ------------------------------------------------------------------ copy-FX: timer above Sister, ring burst, borrowed looks
def make_timer():
    c = prop_coll()
    font = None
    for p in ("/System/Library/Fonts/Supplemental/Arial Black.ttf", "/System/Library/Fonts/Supplemental/Arial Bold.ttf"):
        try:
            font = bpy.data.fonts.load(p, check_existing=True); break
        except Exception:
            pass
    mat = emission_mat("M_Timer", (1.0, 0.82, 0.12), 6.0)
    out = []
    for i in range(11):
        n = f"TIMER_{i}"
        o = bpy.data.objects.get(n)
        if not o:
            cu = bpy.data.curves.new(n, 'FONT'); cu.body = str(i) + "s"; cu.align_x = 'CENTER'; cu.align_y = 'CENTER'
            cu.size = 0.22; cu.extrude = 0.012; cu.bevel_depth = 0.004
            if font: cu.font = font
            o = bpy.data.objects.new(n, cu); c.objects.link(o)
            o.data.materials.append(mat)
        o.animation_data_clear()
        attach(o, "Sister", "Head", offset=(0, 1.9, 0))
        con = o.constraints.get("Face") or o.constraints.new('TRACK_TO'); con.name = "Face"
        con.target = bpy.data.objects["CAM"]; con.track_axis = 'TRACK_Z'; con.up_axis = 'UP_Y'
        key_vis(o, 1, False)
        out.append(o)
    ring = bpy.data.objects.get("FX_RING")
    if not ring:
        bpy.ops.mesh.primitive_torus_add(major_radius=0.5, minor_radius=0.012)
        ring = bpy.context.object; ring.name = "FX_RING"
        for cc in list(ring.users_collection): cc.objects.unlink(ring)
        c.objects.link(ring); ring.data.materials.append(emission_mat("M_Ring", (1.0, 0.8, 0.25), 3.0))
    ring.animation_data_clear(); key_vis(ring, 1, False)
    return out


def timer(t0, t1, start=10):
    """show the countdown above Sister from t0..t1 (starting at `start`)."""
    for i in range(11):
        o = bpy.data.objects[f"TIMER_{i}"]
    t = t0
    while t < t1 - 1e-3:
        n = max(0, int(math.ceil(start - (t - t0))))
        nxt = min(t1, t0 + (start - n) + 1)
        o = bpy.data.objects[f"TIMER_{n}"]
        key_vis(o, F(t), True); key_vis(o, F(nxt), False)
        # pop scale on each tick
        key_obj(o, F(t), scale=(1.5, 1.5, 1.5)); key_obj(o, F(t) + 3, scale=(1, 1, 1))
        t = nxt


def burst(t, loc):
    """expanding golden ring at the moment she copies someone."""
    r = bpy.data.objects["FX_RING"]; f = F(t)
    r.rotation_euler = (math.radians(90), 0, 0)
    key_vis(r, f, True); key_obj(r, f, loc=loc, scale=(0.2, 0.2, 0.2))
    key_obj(r, f + 7, loc=loc, scale=(1.3, 1.3, 1.3)); key_vis(r, f + 8, False)


def sister_extra(name, src_obj, bone="Head.001"):
    """duplicate a mesh from another character onto Sister (rigid, head bone) — used for borrowed hats/masks/glasses."""
    o = bpy.data.objects.get(name)
    if o: return o
    src = bpy.data.objects[src_obj]
    o = src.copy(); o.data = src.data; o.name = name
    bpy.data.collections["CHR_Sister"].objects.link(o)
    S = rig("Sister"); H = bpy.data.objects["Sister_Head"]
    srcrig = src.parent
    # relative transform: same placement relative to the head, scaled to Sister's head
    hs = bpy.data.objects[src_obj.split("_Acc_")[0] + "_Head"]
    bpy.context.view_layer.update()
    rel = hs.matrix_world.inverted() @ src.matrix_world
    o.parent = S; o.parent_type = 'BONE'; o.parent_bone = bone
    bpy.context.view_layer.update()
    o.matrix_world = H.matrix_world @ rel
    return o


def sister_jacket():
    """Sister wearing the bully's jacket: duplicate torso/arms meshes with the bully's shirt material."""
    out = []
    for part, src in (("Torso", "Bully_Torso"), ("LeftArm", "Bully_LeftArm"), ("RightArm", "Bully_RightArm")):
        n = f"Sister_{part}_JACKET"
        o = bpy.data.objects.get(n)
        if not o:
            base = bpy.data.objects[f"Sister_{part}"]
            o = base.copy(); o.data = base.data.copy(); o.name = n
            bpy.data.collections["CHR_Sister"].objects.link(o)
            o.data.materials.clear(); o.data.materials.append(bpy.data.objects[src].data.materials[0])
            o.scale = [s * 1.04 for s in base.scale]
        out.append(o)
    return out


def looks(t_on, t_off, objs, hide_base=None):
    for o in objs:
        key_vis(o, 1, False); key_vis(o, F(t_on), True); key_vis(o, F(t_off), False)
    for o in hide_base or []:
        key_vis(o, 1, True); key_vis(o, F(t_on), False); key_vis(o, F(t_off), True)


# ------------------------------------------------------------------ props helpers
def show_prop(n, t0, t1, parent=None, bone=None, offset=(0, 0, 0), rot=(0, 0, 0), world=None, copy_name=None):
    src = bpy.data.objects[n]
    o = bpy.data.objects.get(copy_name) if copy_name else src
    if copy_name and not o:
        o = src.copy(); o.name = copy_name; prop_coll().objects.link(o)
    if parent:
        attach(o, parent, bone, offset, rot)
        o.scale = src.scale
    elif world:
        o.parent = None; o.location = world[0]; o.rotation_euler = [math.radians(v) for v in world[1]]
    key_vis(o, 1, False); key_vis(o, F(t0), True); key_vis(o, F(t1), False)
    return o


# ------------------------------------------------------------------ water / tears FX
def water_stream(name, loc, length=0.5, radius=0.03, tilt=(0, 0, 0)):
    o = bpy.data.objects.get(name)
    if not o:
        bpy.ops.mesh.primitive_cone_add(vertices=16, radius1=radius * 2.2, radius2=radius * 0.6, depth=length)
        o = bpy.context.object; o.name = name
        for cc in list(o.users_collection): cc.objects.unlink(o)
        prop_coll().objects.link(o)
        m = bpy.data.materials.get("M_Water") or bpy.data.materials.new("M_Water"); m.use_nodes = True
        b = m.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.55, 0.8, 1.0, 1); b.inputs["Roughness"].default_value = 0.05
        b.inputs["Transmission Weight"].default_value = 0.6; b.inputs["Alpha"].default_value = 0.65
        b.inputs["Emission Color"].default_value = (0.5, 0.8, 1.0, 1); b.inputs["Emission Strength"].default_value = 0.6
        o.data.materials.append(m)
    o.location = loc; o.rotation_euler = [math.radians(v) for v in tilt]
    return o


# ------------------------------------------------------------------ the pigeon
def pigeon_setup():
    for o in bpy.data.collections["PIGEON_A"].objects:
        o.hide_render = True; o.hide_viewport = True
    pc = bpy.data.collections["PIGEON_B"]
    arm = next(o for o in pc.objects if o.type == 'ARMATURE')
    root = bpy.data.objects.get("PIGEONB_ROOT")
    for o in pc.objects:
        if o.name.startswith("Icosphere"): o.hide_render = True; o.hide_viewport = True
    root.animation_data_clear()
    if "z0" not in root:
        root["z0"] = root.location.z - 0.01
    return root, arm


def pigeon_nla(arm, clips):
    """clips: [(action_name, t_start, t_end)] laid on NLA, looping each clip to fill its span."""
    ad = arm.animation_data or arm.animation_data_create()
    ad.action = None
    for tr in list(ad.nla_tracks): ad.nla_tracks.remove(tr)
    tr = ad.nla_tracks.new()
    for an, t0, t1 in clips:
        act = bpy.data.actions[an]
        s = tr.strips.new(an, F(t0), act)
        L = act.frame_range[1] - act.frame_range[0]
        s.repeat = max(0.1, (F(t1) - F(t0) - 1) / max(1, L))
        s.extrapolation = 'NOTHING'; s.blend_in = 2; s.blend_out = 2


# ==================================================================== SCENES
def sc1_intro():
    # A1 0.00-1.80  front yard establishing, slow push-in, Sister proud
    t0, t1 = 0.0, 1.80
    stage(t0, {"Sister": (-2.0, -18.6, Z_LAWN, 185), "Narrator": (-3.3, -18.1, Z_LAWN, 160)})
    S, N = rig("Sister"), rig("Narrator")
    set_face(S, F(t0), "Smug"); set_face(N, F(t0), "Default Roblox Face")
    hold(S, F(t0), F(t1), HIPS, amp=0.8); hold(N, F(t0), F(t1), CROSS, amp=0.6)
    auto_shot(t0, t1, ["Sister", "Narrator"], az=12, el=5, lens=30, push=0.82, roll=(-4, -2))
    # A2 1.80-2.75  she points at YOU (camera) — snap zoom on "points"
    t0, t1 = 1.80, 2.75
    stage(t0, {"Sister": (-2.0, -18.6, Z_LAWN, 185), "Narrator": (-3.3, -18.1, Z_LAWN, 160)})
    set_face(S, F(t0), "Mischievous")
    pose(S, F(t0), HIPS); pose(S, F(1.95), POINT); hold(S, F(2.0), F(t1), POINT, amp=0.4)
    idle(N, F(t0), F(t1), CROSS)
    auto_shot(t0, t1, ["Sister"], az=5, el=3, lens=32, push=0.9, snap=(1.92, "Sister", 0.55))
    # A3 2.75-5.20  Narrator spins a basketball; she points -> timer -> she does it better, he's shocked
    t0, t1 = 2.75, 5.20
    stage(t0, {"Sister": (-1.4, -18.9, Z_LAWN, yaw_to((-1.4, -18.9), (-3.4, -18.3)) - 25), "Narrator": (-3.4, -18.3, Z_LAWN, yaw_to((-3.4, -18.3), (-1.4, -18.9)) + 25)})
    set_face(N, F(t0), "Awkward Grin"); set_face(N, F(3.6), "Aghast"); set_face(N, F(4.4), "Disbelief")
    set_face(S, F(t0), "Know It All Grin"); set_face(S, F(3.6), "Daring")
    pose(S, F(t0), POINT); pose(S, F(3.2), POINT)
    burst(2.95, (-1.4, -18.9, Z_LAWN + 0.6)); timer(2.95, 5.2)
    # she spins the ball on one finger, arm up, little bounce
    for i, t in enumerate((3.35, 3.7, 4.05, 4.4, 4.75, 5.1)):
        pose(S, F(t), mix(POINT_UP, {"Uppertorso": (0, 0, 6 if i % 2 else -6), "Head": (-12, 0, 4 if i % 2 else -4)}), hip=(0, 0, 0.12 if i % 2 else 0))
    hold(N, F(t0), F(3.5), HOLD, amp=0.8)
    pose(N, F(3.6), SHOCK); hold(N, F(3.7), F(t1), SHOCK, amp=1.2)
    ball = show_prop("PR_Ball", t0, 3.35, parent="Narrator", bone="Hand.R", offset=(0, 0.25, 0))
    ball2 = show_prop("PR_Ball", 3.35, t1, parent="Sister", bone="Hand.R", offset=(0, 0.45, 0), copy_name="PR_Ball_S")
    ball2.animation_data.action.fcurves if False else None
    for i in range(0, int((t1 - 3.35) * FPS), 2):   # spin
        ball2.rotation_euler = (0, 0, i * 0.9); ball2.keyframe_insert("rotation_euler", frame=F(3.35) + i)
    auto_shot(t0, t1, ["Sister", "Narrator"], az=-8, el=6, lens=30, push=0.84, roll=(3, 5), snap=(3.6, "Narrator", 0.6))


def sc2_dad():
    K = 101.0
    # B1 5.20-6.55  Dad panicking at the leaking sink, Sister points
    t0, t1 = 5.20, 6.55
    stage(t0, {"Dad": (100.85, -0.85, 0.0, 55), "Sister": (99.75, -1.7, 0.0, yaw_to((99.75, -1.7), (100.85, -0.85)))})
    D, S = rig("Dad"), rig("Sister")
    set_face(D, F(t0), "Aghast"); set_face(S, F(t0), "Smug")
    for i, t in enumerate([5.2, 5.45, 5.7, 5.95, 6.2, 6.45]):
        pose(D, F(t), mix(PANIC, {"Uppertorso": (0, 0, 14 if i % 2 else -14), "Head": (0, 0, 20 if i % 2 else -20)}), hip=(0, 0, 0.1 if i % 2 else 0))
    pose(S, F(t0), HIPS); pose(S, F(5.5), POINT); hold(S, F(5.55), F(t1), POINT, amp=0.3)
    burst(5.55, (99.0, -1.75, 0.6)); timer(5.55, 7.45)
    jet = water_stream("FX_SinkJet", (101.55, -0.87, 1.25), length=0.7, radius=0.035, tilt=(0, -35, 0))
    key_vis(jet, 1, False); key_vis(jet, F(t0), True); key_vis(jet, F(6.95), False)
    for i in range(0, 42, 2):
        jet.scale = (1, 1, 1 + 0.25 * math.sin(i)); jet.keyframe_insert("scale", frame=F(t0) + i)
    auto_shot(t0, t1, ["Dad", "Sister"], az=-125, el=12, lens=22, push=0.88, roll=(-3, -3))
    # B2 6.55-7.40  she fixes the sink in 0.8 s, sparkle, jet stops
    t0, t1 = 6.55, 7.40
    stage(t0, {"Sister": (100.95, -0.85, 0.0, -90), "Dad": (100.2, -2.0, 0.0, yaw_to((100.2, -2.0), (100.95, -0.85)))})
    set_face(S, F(t0), "Daring"); set_face(S, F(7.0), "Know It All Grin"); set_face(D, F(t0), "Absolutely Shocked" if False else "Aghast")
    for i, t in enumerate([6.55, 6.65, 6.75, 6.85, 6.95]):
        pose(S, F(t), {"Upperarm.R": (95 + (15 if i % 2 else -10), 0, 10), "Lowerarm.R": (30, 0, 0), "Upperarm.L": (95 + (-10 if i % 2 else 15), 0, -10), "Lowerarm.L": (30, 0, 0), "Uppertorso": (12, 0, 0)})
    pose(S, F(7.05), {"Upperarm.R": (150, 0, -20), "Head": (-8, 0, 0)}); hold(S, F(7.1), F(t1), {"Upperarm.R": (150, 0, -20), "Head": (-8, 0, 0)}, amp=0.4)
    hold(D, F(t0), F(t1), SHOCK, amp=0.8)
    auto_shot(t0, t1, ["Sister"], az=170, el=14, lens=24, push=0.86, roll=(4, 4))
    # B3 7.40-8.25  Dad cried
    t0, t1 = 7.40, 8.25
    stage(t0, {"Dad": (100.4, -0.6, 0.0, 45), "Sister": (100.9, 0.5, 0.0, 70)})
    set_face(D, F(t0), "Crying"); set_face(S, F(t0), "Super Happy Joy")
    for i, t in enumerate([7.4, 7.55, 7.7, 7.85, 8.0, 8.15]):
        pose(D, F(t), mix(CRY, {"Uppertorso": (6 if i % 2 else 0, 0, 0)}), hip=(0, 0, -0.06 if i % 2 else 0))
    hold(S, F(t0), F(t1), HIPS, amp=0.5)
    auto_shot(t0, t1, ["Dad"], az=-135, el=8, lens=28, push=0.84, roll=(-5, -6))


def sc3_teacher():
    seats = [(199.5, 2.18), (201.15, 2.18), (199.5, 0.82), (201.15, 0.82), (202.8, 0.82), (202.8, 2.18)]
    kids = ["Kid1", "Kid2", "Narrator", "Kid3", "Sister"]
    # C1 8.25-9.70  teacher at board, she points from her desk
    t0, t1 = 8.25, 9.70
    pl = {"Teacher": (200.0, -4.25, 0.01, 0)}
    for k, s in zip(kids, [(199.5, 0.82), (201.15, 0.82), (199.5, 2.18), (201.15, 2.18), (202.8, 0.82)]):
        pl[k] = (s[0], s[1] + 0.05, 0.03, 180)
    stage(t0, pl)
    T, S = rig("Teacher"), rig("Sister")
    set_face(T, F(t0), "Skeptic"); set_face(S, F(t0), "Smug")
    for k in kids:
        if k != "Sister": idle(rig(k), F(t0), F(t1), SIT, amp=0.6)
    hold(T, F(t0), F(8.9), {"Upperarm.R": (100, 0, -60), "Head": (0, 0, -20)}, amp=0.8)
    pose(T, F(9.0), mix(SHOCK, {})); hold(T, F(9.05), F(t1), SHOCK, amp=0.6)
    set_face(T, F(9.0), "Disbelief")
    pose(S, F(t0), SIT); pose(S, F(8.55), mix(SIT, POINT)); hold(S, F(8.6), F(t1), mix(SIT, POINT), amp=0.3)
    burst(8.6, (202.8, 0.87, 0.5)); timer(8.6, 12.15)
    auto_shot(t0, t1, ["Sister", "Teacher"], az=-35, el=14, lens=24, push=0.9, roll=(-4, -4), snap=(8.6, "Sister", 0.8))
    # C2 9.70-10.80 she solves the whole board (frantic writing), teacher stunned
    t0, t1 = 9.70, 10.80
    stage(t0, {"Sister": (200.9, -4.35, 0.01, 180), "Teacher": (199.3, -3.2, 0.01, 30)})
    set_face(S, F(t0), "Daring"); set_face(T, F(t0), "Absolutely Shocked")
    for i in range(0, int((t1 - t0) * FPS), 2):
        pose(S, F(t0) + i, {"Upperarm.R": (120 + (12 if (i // 2) % 2 else -6), 0, -10 + (i % 7) * 4), "Lowerarm.R": (25, 0, 0), "Head": (-8, 0, 0)},
             hip=(0, 0, 0.0))
    hold(T, F(t0), F(t1), SHOCK, amp=1.0)
    board_fx(t0, t1)
    auto_shot(t0, t1, ["Sister", "Teacher"], az=165, el=8, lens=26, push=0.86, roll=(5, 6))
    # C3 10.80-12.15 then gave HIM detention: teacher squeezed in a kid desk, she points (snap on HIM)
    t0, t1 = 10.80, 12.15
    stage(t0, {"Teacher": (201.15, 0.87, 0.03, 180), "Sister": (200.6, -1.7, 0.01, yaw_to((200.6, -1.7), (201.15, 0.87))),
               "Narrator": (199.5, 2.23, 0.03, 180), "Kid1": (199.5, 0.87, 0.03, 180)})
    set_face(T, F(t0), "Sad"); set_face(T, F(11.4), "Crying"); set_face(S, F(t0), "Know It All Grin")
    idle(T, F(t0), F(t1), mix(SIT, {"Head": (16, 0, 0), "Uppertorso": (10, 0, 0)}), amp=0.5)
    pose(S, F(t0), HIPS); pose(S, F(11.0), POINT); hold(S, F(11.05), F(t1), POINT, amp=0.3)
    idle(rig("Narrator"), F(t0), F(t1), SIT); idle(rig("Kid1"), F(t0), F(t1), SIT)
    set_face(rig("Narrator"), F(t0), "Aghast"); set_face(rig("Kid1"), F(t0), "Laughing Fun Face")
    auto_shot(t0, t1, ["Teacher", "Sister"], az=15, el=10, lens=26, push=0.88, roll=(-3, -2), snap=(11.0, "Teacher", 0.7))


def board_fx(t0, t1):
    """chalk scribbles appearing on the board: thin emissive strokes revealed over time (scale X 0->1)."""
    c = prop_coll()
    m = emission_mat("M_Chalk", (0.95, 0.95, 0.9), 1.2)
    r = random.Random(3)
    rows = 6
    for i in range(rows * 3):
        n = f"CHALK_{i}"
        o = bpy.data.objects.get(n)
        if not o:
            bpy.ops.mesh.primitive_plane_add(size=1)
            o = bpy.context.object; o.name = n
            for cc in list(o.users_collection): cc.objects.unlink(o)
            c.objects.link(o); o.data.materials.append(m)
        row, col = i // 3, i % 3
        x0 = 198.0 + col * 1.9
        o.location = (x0, -4.76, 2.25 - row * 0.24); o.rotation_euler = (math.radians(90), 0, 0)
        o.animation_data_clear()
        w = r.uniform(1.1, 1.7)
        ts = t0 + (i / (rows * 3)) * (t1 - t0) * 0.9
        o.scale = (0.001, 0.035, 1); o.keyframe_insert("scale", frame=F(ts))
        o.scale = (w, 0.035, 1); o.keyframe_insert("scale", frame=F(ts) + 2)
        o.location.x = x0 + w / 2
        key_vis(o, 1, False); key_vis(o, F(ts), True); key_vis(o, F(20.0), False)


def sc4_bully():
    Y = 202.0
    # D1 12.15-14.25 bully snatches the backpack and holds it overhead
    t0, t1 = 12.15, 14.25
    stage(t0, {"Bully": (1.0, Y, 0.01, -140), "Narrator": (2.4, Y - 0.3, 0.01, 130), "Sister": (3.2, Y + 1.4, 0.01, 150),
               "Kid1": (-3.0, Y + 3.5, 0.01, 200), "Kid2": (-4.2, Y + 2.4, 0.01, 160)})
    B, N, S = rig("Bully"), rig("Narrator"), rig("Sister")
    set_face(B, F(t0), "Sinister"); set_face(N, F(t0), "Default Roblox Face"); set_face(N, F(12.9), "Aghast")
    set_face(S, F(t0), "Absolutely Shocked")
    pose(B, F(t0), HOLD); pose(B, F(12.8), {"Upperarm.R": (90, 0, 0)}); pose(B, F(13.05), HOLD_UP); hold(B, F(13.1), F(t1), HOLD_UP, amp=0.8)
    pose(N, F(t0), REST); pose(N, F(13.1), {"Upperarm.R": (150, 0, -10), "Upperarm.L": (150, 0, 10), "Head": (-14, 0, 0)}, hip=(0, 0, 0.2))
    pose(N, F(13.5), {"Upperarm.R": (160, 0, -10), "Upperarm.L": (140, 0, 10), "Head": (-14, 0, 0)}, hip=(0, 0, 0.45))
    pose(N, F(13.9), {"Upperarm.R": (150, 0, -10), "Upperarm.L": (150, 0, 10), "Head": (-14, 0, 0)}, hip=(0, 0, 0.0))
    idle(S, F(t0), F(t1), SHOCK); idle(rig("Kid1"), F(t0), F(t1), LAUGH); idle(rig("Kid2"), F(t0), F(t1), LAUGH)
    set_face(rig("Kid1"), F(t0), "Laughing Fun Face"); set_face(rig("Kid2"), F(t0), "Laughing Fun Face")
    show_prop("PR_Backpack", t0, 13.0, parent="Narrator", bone="Uppertorso", offset=(0, -1.0, 0.2), rot=(0, 0, 180), copy_name="PR_Backpack_N")
    show_prop("PR_Backpack", 13.0, 20.47, parent="Bully", bone="Hand.R", offset=(0, 0.6, 0), rot=(0, 0, 0), copy_name="PR_Backpack_B")
    auto_shot(t0, t1, ["Bully", "Narrator"], az=0, el=6, lens=28, push=0.84, roll=(-4, -6))
    # D2 14.25-15.15 she points at him (low hero angle)
    t0, t1 = 14.25, 15.15
    stage(t0, {"Sister": (2.6, Y - 1.0, 0.01, yaw_to((2.6, Y - 1.0), (1.0, Y))), "Bully": (1.0, Y, 0.01, -60)})
    set_face(S, F(t0), "Daring"); set_face(B, F(t0), "Meanie")
    pose(S, F(t0), HIPS); pose(S, F(14.4), POINT); hold(S, F(14.45), F(t1), POINT, amp=0.4)
    hold(B, F(t0), F(t1), HOLD_UP, amp=0.6)
    burst(14.45, (2.6, Y - 1.0, 0.6)); timer(14.45, 18.45)
    auto_shot(t0, t1, ["Sister"], az=-110, el=-6, lens=24, push=0.9, roll=(8, 8), snap=(14.4, "Sister", 0.7))
    # D3 15.15-17.05 ten seconds later... he's IN the trash can (only head+arms out), lid on head
    t0, t1 = 15.15, 17.05
    stage(t0, {"Bully": (5.0, 203.0, -0.5, 180), "Sister": (6.1, 202.3, 0.01, 150)})
    set_face(B, F(t0), "Crying"); set_face(S, F(t0), "Smug")
    for i, t in enumerate([15.15, 15.5, 15.85, 16.2, 16.55, 16.9]):
        pose(B, F(t), {"Upperarm.R": (160, 0, -25 + (10 if i % 2 else 0)), "Upperarm.L": (160, 0, 25 - (10 if i % 2 else 0)), "Head": (-10, 0, 8 if i % 2 else -8)})
    idle(S, F(t0), F(t1), CROSS)
    auto_shot(t0, t1, ["Bully", "Sister"], az=5, el=10, lens=28, push=0.84, roll=(-5, -5))
    # D4 17.05-18.45 she's wearing his hoodie/jacket now, swagger
    t0, t1 = 17.05, 18.45
    stage(t0, {"Sister": (3.0, Y, 0.01, 190), "Bully": (5.0, 203.0, -0.5, 160), "Kid1": (0.8, Y + 1.4, 0.01, 200), "Kid2": (1.4, Y + 2.2, 0.01, 170)})
    set_face(S, F(t0), "Meanie" if "Meanie" in S["faces"] else "Smug")
    hold(S, F(t0), F(t1), CROSS, amp=1.0)
    for i, t in enumerate([17.05, 17.4, 17.75, 18.1, 18.45]):
        pose(B, F(t), {"Upperarm.R": (160, 0, -20), "Upperarm.L": (150, 0, 20), "Head": (-10, 0, 0)})
    set_face(B, F(t0), "Crying")
    idle(rig("Kid1"), F(t0), F(t1), SHOCK); idle(rig("Kid2"), F(t0), F(t1), SHOCK)
    set_face(rig("Kid1"), F(t0), "Aghast"); set_face(rig("Kid2"), F(t0), "Aghast")
    auto_shot(t0, t1, ["Sister"], az=10, el=-4, lens=28, push=0.82, roll=(-6, -3))
    # D5 18.45-20.47 [laughs] bro got bullied by a first grader — narrator + kids laughing
    t0, t1 = 18.45, 20.47
    stage(t0, {"Narrator": (2.0, Y - 0.6, 0.01, 200), "Kid1": (0.6, Y + 0.4, 0.01, 190), "Kid2": (3.4, Y + 0.3, 0.01, 175),
               "Bully": (5.0, 203.0, -0.5, 150), "Sister": (4.0, Y + 1.0, 0.01, 210)})
    for n in ("Narrator", "Kid1", "Kid2"):
        a = rig(n); set_face(a, F(t0), "Laughing Fun Face")
        for i, t in enumerate([18.45, 18.7, 18.95, 19.2, 19.45, 19.7, 19.95, 20.2, 20.45]):
            pose(a, F(t), mix(LAUGH, {"Uppertorso": (10 if i % 2 else -4, 0, 0)}), hip=(0, 0, -0.08 if i % 2 else 0))
    set_face(rig("Bully"), F(t0), "Embarrassed")
    hold(rig("Bully"), F(t0), F(t1), {"Head": (20, 0, 0)})
    hold(S, F(t0), F(t1), CROSS)
    auto_shot(t0, t1, ["Narrator", "Kid1", "Kid2"], az=20, el=6, lens=26, push=0.84, roll=(3, 6))


def trash_lid():
    c = bpy.data.collections["P_Trash"]
    for o in c.objects:
        if o.type == 'MESH' and "lid" in o.name.lower():
            return o
    return None


def attach_lid(lid, t0, t1):
    pass   # lid stays on the can by default; bully's head pops through (comedic)


def sc5_pigeon():
    root, parm = PIGEON
    Y = 206.0
    # E1 20.47-21.95 pigeon pecking, she points (ground-level)
    t0, t1 = 20.47, 21.95
    stage(t0, {"Sister": (1.8, Y - 1.6, 0.01, yaw_to((1.8, Y - 1.6), (0.6, Y)))})
    S = rig("Sister"); set_face(S, F(t0), "Mischievous")
    z0 = root["z0"]
    key_obj(root, F(t0), loc=(0.6, Y, z0), rot=(0, 0, math.radians(-60)))
    key_obj(root, F(t1) - 1, loc=(0.5, Y + 0.12, z0), rot=(0, 0, math.radians(-40)))
    pose(S, F(t0), HIPS); pose(S, F(20.85), POINT); hold(S, F(20.9), F(t1), POINT, amp=0.4)
    burst(20.9, (1.8, Y - 1.6, 0.6)); timer(20.9, 25.2)
    auto_shot(t0, t1, ["Sister", "mesh_0"], az=-120, el=4, lens=24, push=0.9, roll=(6, 6), fstop=2.4)
    # E2 21.95-23.70 she flaps up onto the school roof next to the pigeon
    t0, t1 = 21.95, 23.70
    p0 = V((1.2, 214.0, 0.01)); p1 = V((1.2, 222.6, ROOF_Z))
    stage(t0, {"Sister": (p0.x, p0.y, p0.z, 0)})
    set_face(S, F(t0), "Super Happy Joy")
    n = 12
    for i in range(n + 1):
        k = i / n; t = t0 + k * (t1 - t0 - 0.3)
        p = p0.lerp(p1, k); p.z = p0.z + (p1.z - p0.z) * (1 - (1 - k) ** 2) + math.sin(k * math.pi) * 1.0
        key_obj(S, F(t), loc=tuple(p), rot=(0, 0, 0))
        pose(S, F(t), FLAP_UP if i % 2 else FLAP_DN, hip=(0, 0, 0))
    key_obj(root, F(t0), loc=(0, 900, 0))
    shot(t0, t1, ((4.2, 209.5, 0.9), (1.2, 214.2, 1.4)), ((4.6, 212.0, 9.0), (1.2, 217.6, 11.9)), lens=(22, 22), roll=(-6, 4))
    # E3 23.70-25.20 on the roof, timer hits 0, she remembers she can't fly
    t0, t1 = 23.70, 25.20
    stage(t0, {"Sister": (1.2, 222.6, ROOF_Z, 180)})
    set_face(S, F(t0), "Super Happy Joy"); set_face(S, F(24.1), "Absolutely Shocked")
    pose(S, F(t0), FLAP_UP); pose(S, F(23.9), FLAP_DN); pose(S, F(24.1), SHOCK); hold(S, F(24.15), F(t1), SHOCK, amp=1.6)

    auto_shot(t0, t1, ["Sister"], az=20, el=24, lens=24, push=0.85, roll=(4, -4), snap=(24.1, "Sister", 0.7))
    # E4 25.20-26.29 the fire department came (truck, ladder, firefighter carrying her down)
    t0, t1 = 25.20, 26.29
    stage(t0, {"Fire1": (-2.5, 214.0, 0.01, 165), "Fire2": (-3.6, 213.6, 0.01, 200), "Sister": (1.2, 222.6, ROOF_Z, 180)})
    for n2 in ("Fire1", "Fire2"):
        a = rig(n2); set_face(a, F(t0), "Disbelief"); idle(a, F(t0), F(t1), mix(HIPS, {"Head": (-25, 0, 0)}))
    set_face(S, F(t0), "Crying"); hold(S, F(t0), F(t1), CRY, amp=1.0)
    auto_shot(t0, t1, ["Fire1", "Fire2"], az=-25, el=10, lens=20, push=0.86, roll=(-3, -3), aim_z=1.0)


def sc6_coach():
    CX, CY = 100.0, 100.0
    # F1 26.29-28.80 coach on his knees begging, players watch
    t0, t1 = 26.29, 28.80
    stage(t0, {"Coach": (CX, CY - 3.0, 0.2, 20), "Sister": (CX - 0.4, CY - 1.7, 0.2, 200), "Kid1": (CX - 2.2, CY + 0.5, 0.2, 200), "Kid3": (CX + 2.0, CY + 0.8, 0.2, 160)})
    C, S = rig("Coach"), rig("Sister")
    set_face(C, F(t0), "Joyous Surprise"); set_face(S, F(t0), "Smug")
    for i, t in enumerate([26.29, 26.6, 26.9, 27.2, 27.5, 27.8, 28.1, 28.4, 28.7]):
        pose(C, F(t), mix(BEG, {"Upperarm.R": (10 if i % 2 else 0, 0, 0), "Upperarm.L": (10 if i % 2 else 0, 0, 0)}), hip=(0, 0, -1.4))
    hold(S, F(t0), F(t1), CROSS, amp=0.8)
    idle(rig("Kid1"), F(t0), F(t1), HOLD); idle(rig("Kid3"), F(t0), F(t1), REST)
    show_prop("PR_Ball", t0, t1, parent="Kid1", bone="Hand.R", offset=(0, 0.25, 0), copy_name="PR_Ball_K")
    auto_shot(t0, t1, ["Coach", "Sister"], az=150, el=8, lens=26, push=0.86, roll=(-4, -4))
    # F2 28.80-29.85 she points at the coach
    t0, t1 = 28.80, 29.85
    stage(t0, {"Coach": (CX, CY - 3.0, 0.2, 10), "Sister": (CX - 0.5, CY - 1.6, 0.2, 200)})
    set_face(S, F(t0), "Mischievous"); set_face(C, F(28.95), "Aghast")
    pose(C, F(t0), BEG, hip=(0, 0, -1.4)); hold(C, F(t0) + 1, F(t1), BEG, amp=0.4)
    pose(S, F(t0), CROSS); pose(S, F(28.95), POINT); hold(S, F(29.0), F(t1), POINT, amp=0.3)
    burst(29.0, (CX, CY - 1.7, 0.6)); timer(29.0, 32.25)
    auto_shot(t0, t1, ["Sister", "Coach"], az=-25, el=5, lens=26, push=0.9, roll=(6, 6), snap=(28.95, "Sister", 0.75))
    # F3 29.85-30.55 BENCH: she sits on the bench like a coach, cap on
    t0, t1 = 29.85, 30.55
    stage(t0, {"Sister": (95.2, 93.05, 0.24, 0)})
    set_face(S, F(t0), "Drill Sergeant" if "Drill Sergeant" in S["faces"] else "Daring")
    hold(S, F(t0), F(t1), mix(SIT, CROSS), amp=0.6)
    auto_shot(t0, t1, ["Sister"], az=180, el=8, lens=30, push=0.9, snap=(29.95, "Sister", 0.75))
    # F4 30.55-31.15 CHIPS
    t0, t1 = 30.55, 31.15
    stage(t0, {"Sister": (95.2, 93.05, 0.24, 0)})
    set_face(S, F(t0), "Know It All Grin")
    for i, t in enumerate([30.55, 30.7, 30.85, 31.0]):
        pose(S, F(t), mix(SIT, {"Upperarm.R": (100 if i % 2 else 70, 0, 25), "Lowerarm.R": (90 if i % 2 else 40, 0, 0), "Upperarm.L": (40, 0, -10), "Lowerarm.L": (60, 0, 0)}))
    show_prop("PR_Chips", t0, t1, parent="Sister", bone="Hand.L", offset=(0, 0.2, 0), rot=(90, 0, 0), copy_name="PR_Chips_S")
    auto_shot(t0, t1, ["Sister"], az=160, el=4, lens=34, push=0.9, roll=(-5, -5), snap=(30.6, "Sister", 0.6))
    # F5 31.15-32.25 yelling at everyone (players flinch)
    t0, t1 = 31.15, 32.25
    stage(t0, {"Sister": (98.0, 95.4, 0.2, 30), "Kid1": (96.4, 98.4, 0.2, 200), "Kid3": (99.2, 98.7, 0.2, 160), "Coach": (100.5, 97.2, 0.2, 120)})
    set_face(S, F(t0), "Drill Sergeant" if "Drill Sergeant" in S["faces"] else "Daring")
    for i, t in enumerate([31.15, 31.35, 31.55, 31.75, 31.95, 32.15]):
        pose(S, F(t), mix(YELL, {"Upperarm.R": (20 if i % 2 else -10, 0, 0), "Uppertorso": (0, 0, 10 if i % 2 else -10)}), hip=(0, 0, 0.12 if i % 2 else 0))
    for n2 in ("Kid1", "Kid3", "Coach"):
        a = rig(n2); idle(a, F(t0), F(t1), SHOCK, amp=1.5); set_face(a, F(t0), "Aghast")
    auto_shot(t0, t1, ["Sister"], az=-150, el=2, lens=24, push=0.86, roll=(5, 7))


def sc7_robber():
    # store: counter/register around (205.5, 101.15); entrance on the west (x~193)
    t0, t1 = 32.25, 33.95
    stage(t0, {"Robber": (195.0, 98.40, 0.0, -90), "Cashier": (206.4, 101.15, 0.0, 90), "Kid2": (199.0, 98.00, 0.0, 100), "Sister": (201.0, 97.80, 0.0, 60), "Narrator": (200.2, 97.00, 0.0, 30)})
    R, Ca, S, N = rig("Robber"), rig("Cashier"), rig("Sister"), rig("Narrator")
    set_face(R, F(t0), "Sinister"); set_face(Ca, F(t0), "Cheerful Grin"); set_face(Ca, F(33.2), "Absolutely Shocked")
    walk(R, F(t0), F(33.9), (195.0, 98.40, 0.0), (204.4, 100.80, 0.0), run=True)
    hold(Ca, F(t0), F(33.1), REST); pose(Ca, F(33.2), HANDS_UP); hold(Ca, F(33.25), F(t1), HANDS_UP, amp=1.2)
    for n2 in ("Kid2", "Sister", "Narrator"):
        idle(rig(n2), F(t0), F(t1), REST)
    show_prop("PR_Money", 33.2, 40.34, parent="Robber", bone="Hand.R", offset=(0, 0.35, 0), copy_name="PR_Money_R")
    auto_shot(t0, t1, ["Robber", "Cashier"], az=-30, el=10, lens=20, push=0.9, roll=(-4, 4))
    # G2 33.95-35.45 everyone screams, "copy a cop!"
    t0, t1 = 33.95, 35.45
    stage(t0, {"Robber": (204.4, 100.80, 0.0, -110), "Cashier": (206.4, 101.15, 0.0, 90), "Kid2": (199.0, 98.00, 0.0, 60), "Sister": (201.0, 97.80, 0.0, 20), "Narrator": (200.2, 97.00, 0.0, -40)})
    for n2 in ("Kid2", "Cashier"):
        a = rig(n2); set_face(a, F(t0), "Absolutely Shocked" if n2 == "Cashier" else "Aghast")
        for i, t in enumerate([33.95, 34.2, 34.45, 34.7, 34.95, 35.2]):
            pose(a, F(t), mix(PANIC, {"Head": (0, 0, 15 if i % 2 else -15)}), hip=(0, 0, 0.15 if i % 2 else 0))
    set_face(N, F(t0), "Aghast"); pose(N, F(t0), PANIC); pose(N, F(34.75), {"Upperarm.R": (92, 0, 40), "Upperarm.L": (40, 0, 10), "Head": (-6, 0, 0)}); hold(N, F(34.8), F(t1), {"Upperarm.R": (92, 0, 40)}, amp=1.0)
    set_face(S, F(t0), "Smiling Girl"); hold(S, F(t0), F(t1), REST)
    hold(R, F(t0), F(t1), mix(HOLD, {"Head": (0, 0, 25)}))
    set_face(R, F(t0), "Sly Guy Face")
    auto_shot(t0, t1, ["Kid2", "Narrator", "Sister"], az=10, el=6, lens=22, push=0.88, roll=(6, 6), snap=(34.75, "Narrator", 0.7))
    # G3 35.45-36.65 she points at the ROBBER (not a cop)
    t0, t1 = 35.45, 36.65
    stage(t0, {"Sister": (201.0, 97.80, 0.0, yaw_to((201.0, 97.80), (204.4, 100.80))), "Robber": (204.4, 100.80, 0.0, -130), "Narrator": (200.2, 97.00, 0.0, -40)})
    set_face(S, F(t0), "Mischievous"); set_face(N, F(35.8), "Disbelief")
    pose(S, F(t0), REST); pose(S, F(35.7), POINT); hold(S, F(35.75), F(t1), POINT, amp=0.3)
    burst(35.75, (201.0, 97.80, 0.6)); timer(35.75, 40.34)
    hold(N, F(t0), F(t1), SHRUG); hold(R, F(t0), F(t1), HOLD)
    auto_shot(t0, t1, ["Sister", "Robber"], az=120, el=4, lens=24, push=0.9, roll=(-7, -7), snap=(35.7, "Sister", 0.75))
    # G4 36.65-37.95 now there were two robbers (she has the mask + hat)
    t0, t1 = 36.65, 37.95
    stage(t0, {"Sister": (203.2, 100.00, 0.0, -140), "Robber": (204.4, 100.80, 0.0, -150), "Cashier": (206.4, 101.15, 0.0, 90)})
    set_face(S, F(t0), "Sly Guy Face" if "Sly Guy Face" in S["faces"] else "Mischievous"); set_face(R, F(t0), "Aghast")
    hold(S, F(t0), F(t1), mix(HIPS, {"Head": (0, 0, -30)}), amp=0.8); hold(R, F(t0), F(t1), SHOCK)
    auto_shot(t0, t1, ["Sister", "Robber"], az=20, el=6, lens=24, push=0.86, roll=(4, 4))
    # G5 37.95-38.85 she was faster — snatches the bag (whip)
    t0, t1 = 37.95, 38.85
    stage(t0, {"Sister": (199.5, 97.40, 0.0, 0), "Robber": (204.4, 100.80, 0.0, -150)})
    walk(S, F(t0), F(38.5), (199.5, 97.40, 0.0), (203.8, 100.30, 0.0), run=True)
    pose(S, F(38.55), HOLD_UP); hold(S, F(38.6), F(t1), HOLD_UP)
    hold(R, F(t0), F(t1), mix(SHOCK, {"Head": (0, 0, 30)}))
    auto_shot(t0, t1, ["Sister", "Robber"], az=-20, el=4, lens=20, push=0.9, roll=(-8, 6))
    # G6 38.85-40.34 robbed the robber and gave it all back
    t0, t1 = 38.85, 40.34
    stage(t0, {"Sister": (205.15, 100.40, 0.0, -90), "Cashier": (206.4, 101.15, 0.0, 90), "Robber": (203.2, 99.80, 0.0, -60)})
    set_face(Ca, F(t0), "Super Happy Joy"); set_face(R, F(t0), "Crying"); set_face(S, F(t0), "Super Happy Joy")
    pose(S, F(t0), HOLD); pose(S, F(39.3), GIVE); hold(S, F(39.35), F(t1), GIVE, amp=0.4)
    pose(Ca, F(t0), REST); pose(Ca, F(39.35), GIVE); hold(Ca, F(39.4), F(t1), mix(ARMS_UP, {}), amp=1.0)
    hold(R, F(t0), F(t1), CRY)
    show_prop("PR_Money", t0, 39.35, parent="Sister", bone="Hand.R", offset=(0, 0.35, 0), copy_name="PR_Money_S")
    show_prop("PR_Money", 39.35, t1, world=((206.0, 101.15, 1.05), (0, 0, 0)), copy_name="PR_Money_C")
    auto_shot(t0, t1, ["Sister", "Cashier"], az=-100, el=12, lens=22, push=0.86, roll=(3, 3))


def sc8_grandma():
    # H1 40.34-41.65 Grandma walks up the front path
    t0, t1 = 40.34, 41.65
    stage(t0, {"Grandma": (-2.2, -24.0, Z_LAWN, 0), "Sister": (-2.3, -14.0, 0.95, 180), "Narrator": (-3.4, -14.2, 0.95, 160)})
    G, S, N = rig("Grandma"), rig("Sister"), rig("Narrator")
    set_face(G, F(t0), "Friendly Smile"); set_face(S, F(t0), "Smiling Girl"); set_face(N, F(t0), "Default Roblox Face")
    walk(G, F(t0), F(t1), (-2.2, -24.0, Z_LAWN), (-2.2, -19.8, Z_LAWN))
    idle(S, F(t0), F(t1), REST); idle(N, F(t0), F(t1), {"Upperarm.R": (140, 0, -30), "Lowerarm.R": (20, 0, 0)}, amp=1.4)
    auto_shot(t0, t1, ["Grandma"], az=172, el=6, lens=28, push=0.86, roll=(-3, -1))
    # H2 41.65-42.65 she points at Grandma (living room)
    t0, t1 = 41.65, 42.65
    stage(t0, {"Grandma": (290.0, -2.4, 0.0, yaw_to((290.0, -2.4), (291.6, -5.0))), "Sister": (291.6, -5.0, 0.0, yaw_to((291.6, -5.0), (290.0, -2.4)))})
    set_face(G, F(t0), "Optimist"); set_face(S, F(t0), "Mischievous")
    idle(G, F(t0), F(t1), REST)
    pose(S, F(t0), REST); pose(S, F(41.85), POINT); hold(S, F(41.9), F(t1), POINT, amp=0.3)
    burst(41.9, (291.6, -5.0, 0.6)); timer(41.9, 43.4)
    auto_shot(t0, t1, ["Sister"], az=205, el=6, lens=26, push=0.9, roll=(4, 4), snap=(41.85, "Sister", 0.8))
    # H3 42.65-43.40 ...and took a nap (instantly asleep on the couch, with Grandma's glasses)
    t0, t1 = 42.65, 43.40
    stage(t0, {"Sister": (287.75, -6.2, 0.06, -90)})
    set_face(S, F(t0), "Don't Wake Me Up")
    hold(S, F(t0), F(t1), SLEEP_SIT, amp=0.4)
    auto_shot(t0, t1, ["Sister"], az=90, el=8, lens=30, push=0.84)
    zzz(42.8, 45.59, (287.8, -6.2, 1.2))
    # H4 43.40-44.35 "ten seconds." (timer runs out, still asleep)
    t0, t1 = 43.40, 44.35
    stage(t0, {"Sister": (287.75, -6.2, 0.06, -90), "Grandma": (290.0, -5.4, 0.0, 120), "Narrator": (290.3, -7.0, 0.0, 70)})
    hold(S, F(t0), F(t1), SLEEP_SIT, amp=0.4)
    timer(43.40, 44.35, start=1)
    set_face(G, F(t0), "Concerned"); set_face(N, F(t0), "Disbelief")
    idle(G, F(t0), F(t1), REST); idle(N, F(t0), F(t1), CROSS)
    auto_shot(t0, t1, ["Sister", "Grandma", "Narrator"], az=95, el=12, lens=22, push=0.9)
    # H5 44.35-45.59 then three hours (time-lapse: light goes orange)
    t0, t1 = 44.35, 45.59
    stage(t0, {"Sister": (287.75, -6.2, 0.06, -90), "Grandma": (288.3, -3.6, 0.06, 180), "Narrator": (290.3, -7.0, 0.0, 70)})
    hold(S, F(t0), F(t1), SLEEP_SIT, amp=0.4)
    set_face(G, F(t0), "Don't Wake Me Up"); hold(G, F(t0), F(t1), SLEEP_SIT, amp=0.3)
    set_face(N, F(t0), "Disbelief"); idle(N, F(t0), F(t1), SHRUG)
    auto_shot(t0, t1, ["Sister", "Grandma", "Narrator"], az=65, el=16, lens=20, push=0.9, roll=(-3, -3))
    golden_shift(t0, t1)


def zzz(t0, t1, loc):
    c = prop_coll(); m = emission_mat("M_Zzz", (0.85, 0.9, 1.0), 3.0)
    for i in range(3):
        n = f"ZZZ_{i}"
        o = bpy.data.objects.get(n)
        if not o:
            cu = bpy.data.curves.new(n, 'FONT'); cu.body = "Z"; cu.size = 0.12 + i * 0.05; cu.extrude = 0.01
            o = bpy.data.objects.new(n, cu); c.objects.link(o); o.data.materials.append(m)
            con = o.constraints.new('TRACK_TO'); con.target = bpy.data.objects["CAM"]; con.track_axis = 'TRACK_Z'; con.up_axis = 'UP_Y'
        o.animation_data_clear()
        key_vis(o, 1, False); key_vis(o, F(t0), True); key_vis(o, F(t1), False)
        per = 1.2
        t = t0 + i * 0.4
        while t < t1:
            key_obj(o, F(t), loc=(loc[0] + 0.1, loc[1], loc[2]), scale=(0.2, 0.2, 0.2))
            key_obj(o, F(min(t1, t + per)) - 1, loc=(loc[0] + 0.3, loc[1] + 0.25, loc[2] + 0.7), scale=(1.2, 1.2, 1.2))
            t += per


def golden_shift(t0, t1):
    sun = bpy.data.objects["SUN"]; f0, f1 = F(t0), F(t1)
    sun.data.color = (1, 0.95, 0.88); sun.data.keyframe_insert("color", frame=f0)
    sun.data.color = (1.0, 0.55, 0.3); sun.data.keyframe_insert("color", frame=f1 - 1)
    sun.data.color = (1, 0.95, 0.88); sun.data.keyframe_insert("color", frame=f1)


def sc9_outro():
    # I1 45.59-47.20 nobody points at Grandma anymore — family hides their hands
    t0, t1 = 45.59, 47.20
    stage(t0, {"Grandma": (-2.2, -16.6, Z_LAWN, 180), "Dad": (-3.7, -17.6, Z_LAWN, 160), "Narrator": (-0.7, -17.7, Z_LAWN, 200), "Sister": (-2.0, -18.8, Z_LAWN, 150)})
    G, D, N, S = rig("Grandma"), rig("Dad"), rig("Narrator"), rig("Sister")
    set_face(G, F(t0), "Joyous Surprise"); set_face(D, F(t0), "Concerned"); set_face(N, F(t0), "Nervous"); set_face(S, F(t0), "Mischievous")
    for a in (D, N): hold(a, F(t0), F(t1), HIDE_HANDS, amp=0.8)
    idle(G, F(t0), F(t1), {"Upperarm.R": (120, 0, -40), "Lowerarm.R": (30, 0, 0)}, amp=1.4)
    idle(S, F(t0), F(t1), {"Upperarm.R": (70, 0, 0), "Head": (0, 0, 20)}, amp=1.2)
    auto_shot(t0, t1, ["Grandma", "Dad", "Narrator", "Sister"], az=0, el=6, lens=24, push=0.86, roll=(-3, -3))
    # I2 47.20-48.33 who should she copy next? she points at YOU
    t0, t1 = 47.20, 48.33
    stage(t0, {"Sister": (-2.2, -18.6, Z_LAWN, 185), "Grandma": (-2.2, -16.5, Z_LAWN, 180)})
    set_face(S, F(t0), "Mischievous"); set_face(S, F(47.8), "Know It All Grin")
    pose(S, F(t0), HIPS); pose(S, F(47.45), POINT); hold(S, F(47.5), F(t1) + 2, POINT, amp=0.3)
    idle(G, F(t0), F(t1), REST)
    burst(47.5, (-2.2, -18.6, Z_LAWN + 0.6))
    auto_shot(t0, t1 + 0.1, ["Sister"], az=5, el=3, lens=30, push=0.9, snap=(47.45, "Sister", 0.55))


# ==================================================================== build
PIGEON = None


def clear_anim():
    for o in bpy.data.objects:
        if o.name.startswith(("RIG_", "CAM", "TIMER_", "FX_", "PR_", "CHALK_", "ZZZ_", "PIGEON_ROOT", "Sister_")):
            o.animation_data_clear()
            if o.name.startswith(("PR_", "FX_", "CHALK_", "ZZZ_", "TIMER_")) or o.name.endswith("_JACKET") or "_COPY" in o.name:
                o.hide_render = True; o.hide_viewport = True
    sun = bpy.data.objects.get("SUN")
    if sun: sun.data.animation_data_clear()
    for o in bpy.data.objects:
        if o.name.startswith("RIG_"):
            for pb in o.pose.bones:
                pb.location = (0, 0, 0); pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0)
    bpy.context.view_layer.update()


def build_all():
    global PIGEON
    sc = bpy.context.scene
    sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = F(END_T) + 1
    CUTS.clear()
    ALL_CAST.clear(); ALL_CAST.extend([n for n in CAST if bpy.data.objects.get("RIG_" + n)])
    clear_anim()
    for n in ALL_CAST: prep_rig(rig(n)); rig(n)["face"] = 0
    camera()
    make_timer()
    PIGEON = pigeon_setup()
    # borrowed looks
    jacket = sister_jacket()
    base = [bpy.data.objects[f"Sister_{p}"] for p in ("Torso", "LeftArm", "RightArm")]
    looks(17.05, 20.47, jacket, hide_base=base)
    hat = sister_extra("Sister_COPY_RobberHat", "Robber_Acc_4904891637")
    mask = sister_extra("Sister_COPY_RobberMask", "Robber_Acc_5700137935")
    looks(36.65, 40.34, [hat, mask])
    cap = sister_extra("Sister_COPY_CoachCap", "Coach_Acc_607702162")
    looks(29.0, 32.25, [cap])
    gl = sister_extra("Sister_COPY_TeacherGlasses", "Teacher_Acc_11884330")
    looks(8.6, 12.15, [gl])
    gg = sister_extra("Sister_COPY_GrandmaGlasses", "Grandma_Acc_4197739997")
    looks(41.9, 45.59, [gg])
    sc1_intro(); sc2_dad(); sc3_teacher(); sc4_bully(); sc5_pigeon(); sc6_coach(); sc7_robber(); sc8_grandma(); sc9_outro()
    # pigeon clips + off-screen when not in its scene
    root, parm = PIGEON
    key_obj(root, 1, loc=(0, 900, 0)); key_obj(root, F(20.47) - 1, loc=(0, 900, 0)); key_obj(root, F(21.95), loc=(0, 900, 0))
    pigeon_nla(parm, [("Animation", 20.47, 27.0)])
    CUTS.append(F(25.2))
    finalize_cuts()
    sc["cuts"] = sorted(set(CUTS))
    return {"frames": sc.frame_end, "shots": len(CUTS)}
