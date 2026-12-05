"""
world_whistle.py: extra sets/props for "In this town, it's ILLEGAL to whistle" on top of world_my.build_world().
exec AFTER world_my.py:  build_whistle_world()

Geography (home street from world_my: our house (-2,-9.7), lawn top 0.29, street y -28..-36, houses across at y -45)
  HILL_ROOT   giant dog head disguised as a grassy hill, north of the house (0, 80); snout points -Y (at the town)
  TAIL_PIV    grassy ridge = the tail, south behind the houses across the street; wags into the water tower
  WT_PIV      water tower (14, -66) — tips over (rotate X) when the tail hits it
  POLES/wires along the street (y -26.6), birds sit on the wire facing the hill (+Y)
  PUP_<i>     small pet dogs (root -> HIP -> body/head/tail), in the front yards; face +Y at yaw 0 like the rigs
  KITCHEN     kettle on a hob at (99.6, -1.85, 0.93)
  YARD        swing set (12, 206); fire truck hidden
  DIO_ROOT    reveal model at (-800, 0): the whole town sitting on a giant dog's back (head + ears + tail)
Props (hidden, shown by scenes): PR_Bell, PR_Mug, PR_Note.
"""
import bpy, math
from mathutils import Vector

FUR, MUZ, EAR, NOSE = "#c8955a", "#e8c495", "#8a5a32", "#141416"


def empty(C, name, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, None); C.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o


def par(objs, p):
    for o in objs: o.parent = p
    return objs


# ---------------------------------------------------------------- sky: dusk + night controls
def dusk_sky():
    sc = bpy.context.scene; w = sc.world; N = w.node_tree.nodes
    ramp = next(n for n in N if n.type == 'VALTORGB')
    ramp.color_ramp.elements[0].color = (*hexc("#f0b08a"), 1)          # warm horizon
    ramp.color_ramp.elements[1].color = (*hexc("#33467e"), 1)          # deep blue top
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.75
    sun = bpy.data.objects["SUN"]
    sun.data.energy = 3.0; sun.data.color = (1.0, 0.78, 0.6)
    sun.rotation_euler = (math.radians(66), 0, math.radians(-34))
    moon = bpy.data.objects.get("MOON") or bpy.data.objects.new("MOON", bpy.data.lights.new("MOON", 'SUN'))
    if moon.name not in sc.collection.objects: sc.collection.objects.link(moon)
    moon.data.energy = 0.0; moon.data.color = (0.55, 0.66, 1.0); moon.data.angle = math.radians(2)
    moon.rotation_euler = (math.radians(50), 0, math.radians(20))
    # warm street-lamp glow for the night shots (energy keyed by scenes)
    for x in (-12, 14):
        L = bpy.data.objects.get(f"LT_Lamp{x}") or bpy.data.objects.new(f"LT_Lamp{x}", bpy.data.lights.new(f"LT_Lamp{x}", 'POINT'))
        if L.name not in sc.collection.objects: sc.collection.objects.link(L)
        L.location = (x, -27.8, 3.0); L.data.energy = 0.0; L.data.color = (1.0, 0.75, 0.45); L.data.shadow_soft_size = 0.3
    win = bpy.data.objects.get("LT_HouseWin") or bpy.data.objects.new("LT_HouseWin", bpy.data.lights.new("LT_HouseWin", 'AREA'))
    if win.name not in sc.collection.objects: sc.collection.objects.link(win)
    win.data.size = 6; win.data.energy = 0.0; win.data.color = (1.0, 0.72, 0.4)
    win.location = (-2.0, -16.5, 2.4); win.rotation_euler = (math.radians(90), 0, 0)


def set_night(f, on):
    """key day/night at frame f (on=True -> night)."""
    sc = bpy.context.scene; bg = next(n for n in sc.world.node_tree.nodes if n.type == 'BACKGROUND')
    bg.inputs["Strength"].default_value = 0.16 if on else 1.0; bg.inputs["Strength"].keyframe_insert("default_value", frame=f)
    sun = bpy.data.objects["SUN"].data; sun.energy = 0.0 if on else 3.0; sun.keyframe_insert("energy", frame=f)
    moon = bpy.data.objects["MOON"].data; moon.energy = 1.1 if on else 0.0; moon.keyframe_insert("energy", frame=f)
    for n, e in (("LT_Lamp-12", 900), ("LT_Lamp14", 900), ("LT_HouseWin", 500)):
        L = bpy.data.objects[n].data; L.energy = e if on else 0.0; L.keyframe_insert("energy", frame=f)
    for idb in [sc.world.node_tree] + [bpy.data.objects[n].data for n in ("SUN", "MOON", "LT_Lamp-12", "LT_Lamp14", "LT_HouseWin")]:
        for fc in fcurves(idb):
            for k in fc.keyframe_points: k.interpolation = 'CONSTANT'


# ---------------------------------------------------------------- the giant dog head (hill)
def dog_head(C, name, loc, s=1.0, yaw=0.0, grassy=True, coat=None):
    """root empty at the back-bottom of the skull; snout points local -Y. Returns dict of parts."""
    root = empty(C, name + "_ROOT", loc); root.rotation_euler = (0, 0, math.radians(yaw)); root.scale = (s, s, s)
    fur, muz, ear, nose = mat(FUR, 0.85), mat(MUZ, 0.85), mat(EAR, 0.85), mat(NOSE, 0.12)
    grass = tmat("grass", 1.6)
    if coat == "grass": fur = muz = grass          # the hill: grass grows all over it
    P = {"root": root}
    P["skull"] = box(C, name + "_Skull", (40, 34, 26), (0, 0, 13), fur, 4.0)
    P["snout"] = box(C, name + "_Snout", (24, 20, 14), (0, -24, 8), muz, 3.0)
    P["nose"] = box(C, name + "_Nose", (9, 5, 6), (0, -34.2, 12), nose, 1.6)
    P["mouth"] = box(C, name + "_Mouth", (12, 0.6, 0.8), (0, -34.1, 4.2), mat("#4a2a1a", 0.6), 0.2)
    P["tongue"] = box(C, name + "_Tongue", (7, 7, 1.2), (0, -36.5, 3.5), mat("#ff7f9a", 0.5), 0.5)
    if grassy:
        P["grassS"] = box(C, name + "_GrassSkull", (41, 35, 2.2), (0, 0, 26.2), grass, 1.0)
        P["grassN"] = box(C, name + "_GrassSnout", (24.6, 20.6, 1.6), (0, -24, 15.1), grass, 0.6)
    for side, sx in (("L", -1), ("R", 1)):
        pv = empty(C, f"{name}_EarPiv{side}", (sx * 17.5, 4, 24), root)
        e = box(C, f"{name}_Ear{side}", (4, 13, 17), (0, 0, 8.5), ear, 1.6); e.parent = pv
        if grassy:
            g = box(C, f"{name}_EarGrass{side}", (1.2, 13.4, 17.4), (sx * 2.3, 0, 8.5), grass, 0.4); g.parent = pv
        P["ear" + side] = pv
        lid = box(C, f"{name}_Lid{side}", (8, 0.8, 1.4), (sx * 9.5, -17.3, 18), mat("#2a1a12", 0.5), 0.5)
        ew = box(C, f"{name}_EyeW{side}", (8, 0.8, 7), (sx * 9.5, -17.3, 18.5), mat("#ffffff", 0.3), 1.5)
        ep = box(C, f"{name}_EyeP{side}", (4.4, 0.9, 5), (sx * 9.0, -17.6, 18.2), mat("#111114", 0.2), 1.2)
        es = box(C, f"{name}_EyeS{side}", (1.4, 1.0, 1.4), (sx * 8.0, -17.9, 19.6), mat("#ffffff", 0.2, emit=1.0), 0.3)
        P["lid" + side] = lid; P["eye" + side] = (ew, ep, es)
        brow = box(C, f"{name}_Brow{side}", (7, 1.0, 1.6), (sx * 9.5, -17.2, 23.5), mat(EAR, 0.8), 0.5)
        brow.rotation_euler = (0, sx * math.radians(-8), 0); P["brow" + side] = brow
    for k, o in P.items():
        if k in ("root",) or k.startswith("ear"): continue
        for x in (o if isinstance(o, tuple) else (o,)):
            if x.parent is None: x.parent = root
    if grassy:                                     # a few trees + bushes growing on it
        for i, (x, y) in enumerate(((-12, 4), (8, -6), (14, 9), (-4, -14), (0, 12), (-15, -8))):
            t = kit(C, f"{name}_Tree{i}", "tree", (x, y, 27.2), i * 40, KIT * (1.3 + 0.25 * (i % 3)))
            t.parent = root
    return P


def eyes_open(P, f, opened):
    """key closed lids vs open eyes at frame f."""
    for side in ("L", "R"):
        key_vis(P["lid" + side], f, not opened)
        for o in P["eye" + side]: key_vis(o, f, opened)


# ---------------------------------------------------------------- tail ridge + water tower
def tail_ridge(C, name, base, length=58.0, yaw=0.0, s=1.0):
    piv = empty(C, name + "_PIV", base); piv.rotation_euler = (0, 0, math.radians(yaw)); piv.scale = (s, s, s)
    t = box(C, name + "_Body", (9, length, 9), (0, -length / 2, 3.5), mat(FUR, 0.85), 3.5); t.parent = piv
    g = box(C, name + "_Grass", (9.6, length - 1, 1.6), (0, -length / 2, 8.2), tmat("grass", 1.6), 0.6); g.parent = piv
    tip = box(C, name + "_Tip", (8, 8, 8), (0, -length + 1, 3.5), mat("#f2e2c2", 0.85), 3.0); tip.parent = piv
    return piv


def water_tower(C, loc):
    piv = empty(C, "WT_PIV", loc)
    steel, tank = mat("#9aa3ad", 0.4, metal=0.5), mat("#7fb7e8", 0.45)
    parts = [cyl(C, f"WT_Leg{i}", 0.35, 14.0, (x, y, 7.0), steel, n=12) for i, (x, y) in enumerate(((-3, -3), (3, -3), (-3, 3), (3, 3)))]
    parts += [box(C, "WT_Brace1", (6.4, 0.25, 0.25), (0, -3, 6), steel, 0.0), box(C, "WT_Brace2", (6.4, 0.25, 0.25), (0, 3, 6), steel, 0.0),
              box(C, "WT_Brace3", (0.25, 6.4, 0.25), (-3, 0, 6), steel, 0.0), box(C, "WT_Brace4", (0.25, 6.4, 0.25), (3, 0, 6), steel, 0.0),
              cyl(C, "WT_Tank", 5.0, 7.0, (0, 0, 17.5), tank, n=32), cyl(C, "WT_Roof", 5.4, 2.6, (0, 0, 22.3), mat("#e9eef2", 0.5), n=32, r2=0.4),
              box(C, "WT_Band", (10.2, 10.2, 0.4), (0, 0, 15.2), mat("#f2f2f2", 0.5), 0.0)]
    parts[-1].scale = (1, 1, 1)
    for o in parts:
        o.location = Vector(o.location); o.parent = piv
    return piv


# ---------------------------------------------------------------- street poles + wires + birds
def power_lines():
    C = coll("WIRES")
    xs = (-34, -17, 0, 17, 34); wood = mat("#6b4a2e", 0.8)
    for x in xs:
        cyl(C, f"WI_Pole{x}", 0.18, 8.5, (x, -26.6, 4.25), wood, n=10)
        box(C, f"WI_Arm{x}", (0.16, 1.8, 0.16), (x, -26.6, 8.0), wood, 0.02)
    for k, dy in enumerate((-0.7, 0.7)):
        for a, b in zip(xs, xs[1:]):
            cyl(C, f"WI_Wire{k}_{a}", 0.025, b - a, ((a + b) / 2, -26.6 + dy, 8.12), mat("#1d1d20", 0.5), n=6, rot=(0, 90, 0))
    src = bpy.data.objects["mesh_0"]
    birds = []
    for i, x in enumerate((-12.5, -10.8, -9.4, -6.6, -4.9, -3.1, 2.4, 4.0, 6.1, 9.0)):
        b = src.copy(); b.parent = None; C.objects.link(b); b.name = f"WI_Bird{i}"
        b.location = (x, -26.6 + 0.7, 8.15); b.rotation_euler = (0, 0, math.radians(180 + (i % 3 - 1) * 6)); b.scale = (0.22, 0.22, 0.22)
        birds.append(b)
    return birds


# ---------------------------------------------------------------- pet dogs
PUP_COLS = [("#b5783f", "#e9cfa8", "#6b3f1e"), ("#f2efe8", "#ffffff", "#3a3a3a"), ("#2c2c30", "#5a5a60", "#18181a"), ("#e0b05a", "#f5dca8", "#a8782e"), ("#8a8f98", "#d6d9de", "#4b4f57")]


def pup(C, name, col=0, s=1.0):
    a, b, c = PUP_COLS[col % len(PUP_COLS)]
    A, B, Cc, N = mat(a, 0.8), mat(b, 0.8), mat(c, 0.8), mat(NOSE, 0.2)
    root = empty(C, name)
    hip = empty(C, name + "_HIP", (0, -0.22, 0.3), root)
    body = box(C, name + "_Body", (0.34, 0.62, 0.3), (0, 0.24, 0.1), A, 0.08); body.parent = hip
    for side, sx in (("L", -1), ("R", 1)):
        fl = empty(C, f"{name}_FLeg{side}", (sx * 0.11, 0.43, 0.02), hip)
        box(C, f"{name}_FLegM{side}", (0.1, 0.1, 0.3), (0, 0, -0.15), B, 0.03).parent = fl
        bl = empty(C, f"{name}_BLeg{side}", (sx * 0.11, 0.02, 0.02), hip)
        box(C, f"{name}_BLegM{side}", (0.1, 0.12, 0.3), (0, 0, -0.15), A, 0.03).parent = bl
    head = empty(C, name + "_HEAD", (0, 0.5, 0.28), hip)
    for o in (box(C, name + "_Skull", (0.32, 0.3, 0.3), (0, 0.04, 0.08), A, 0.07), box(C, name + "_Snout", (0.18, 0.18, 0.13), (0, 0.24, 0.02), B, 0.04),
              box(C, name + "_Nose", (0.08, 0.05, 0.06), (0, 0.335, 0.06), N, 0.02),
              box(C, name + "_EyeL", (0.05, 0.02, 0.06), (-0.075, 0.195, 0.13), N, 0.01), box(C, name + "_EyeR", (0.05, 0.02, 0.06), (0.075, 0.195, 0.13), N, 0.01),
              box(C, name + "_EarL", (0.07, 0.12, 0.17), (-0.17, 0.02, 0.17), Cc, 0.02), box(C, name + "_EarR", (0.07, 0.12, 0.17), (0.17, 0.02, 0.17), Cc, 0.02)):
        o.parent = head
    tail = empty(C, name + "_TAIL", (0, -0.06, 0.2), hip)
    t = box(C, name + "_TailM", (0.06, 0.06, 0.28), (0, 0, 0.13), Cc, 0.02); t.parent = tail
    tail.rotation_euler = (math.radians(-35), 0, 0)
    root.scale = (s, s, s); root.location = (0, 900, 0)
    return root


# ---------------------------------------------------------------- small props
def small_props():
    C = coll("PROPS")
    # kettle on a hob (kitchen counter)
    K = coll("SET_Kitchen")
    slab(K, "KI_Hob", 99.1, 100.1, -2.1, -1.55, 0.93, 0.95, mat("#222226", 0.3), 0.01)
    kpiv = empty(K, "KETTLE", (99.6, -1.82, 0.95))
    body = cyl(K, "KE_Body", 0.17, 0.26, (0, 0, 0.14), mat("#d8342c", 0.3), n=32, r2=0.12); body.parent = kpiv
    lid = cyl(K, "KE_Lid", 0.1, 0.04, (0, 0, 0.29), mat("#c5ccd4", 0.25, metal=0.8), n=24); lid.parent = kpiv
    knob = cyl(K, "KE_Knob", 0.03, 0.05, (0, 0, 0.33), mat("#222222", 0.4), n=12); knob.parent = kpiv
    sp = cyl(K, "KE_Spout", 0.035, 0.18, (0.0, 0.2, 0.16), mat("#d8342c", 0.3), n=12, r2=0.02, rot=(-55, 0, 0)); sp.parent = kpiv
    hd = box(K, "KE_Handle", (0.04, 0.26, 0.05), (0, -0.02, 0.36), mat("#222222", 0.4), 0.02); hd.parent = kpiv
    glow = mat("#ff8a2a", 0.4, emit=0.0); glow.name = "KE_GlowMat"
    g = cyl(K, "KE_Glow", 0.172, 0.08, (0, 0, 0.06), glow, n=32, r2=0.165); g.parent = kpiv
    ring = cyl(K, "KE_HobRing", 0.2, 0.012, (0, 0, -0.005), glow, n=32); ring.parent = kpiv
    kpiv.rotation_euler = (0, 0, math.radians(200))
    # hand bell (studs: held by a rig hand)
    parts = [cyl(C, "be1", 0.45, 0.6, (0, 0, 0), mat("#e8c24a", 0.25, metal=0.85), n=24, r2=0.22),
             cyl(C, "be2", 0.1, 0.9, (0, 0, 0.7), mat("#5a3a22", 0.6), n=12), cyl(C, "be3", 0.12, 0.1, (0, 0, -0.33), mat("#c9a020", 0.3, metal=0.8), n=12)]
    single("PR_Bell", parts, C)
    parts = [cyl(C, "mu1", 0.32, 0.7, (0, 0, 0), mat("#f4f2ee", 0.3), n=24), cyl(C, "mu2", 0.27, 0.05, (0, 0, 0.33), mat("#5a3518", 0.3), n=24),
             box(C, "mu3", (0.1, 0.28, 0.42), (0, 0.4, 0), mat("#f4f2ee", 0.3), 0.04)]
    single("PR_Mug", parts, C)
    # musical note (world units, emissive white)
    nm = mat("#ffffff", 0.3, emit=2.0)
    parts = [cyl(C, "no1", 0.12, 0.08, (0, 0, 0), nm, n=16, rot=(90, 0, 0)), box(C, "no2", (0.035, 0.035, 0.42), (0.1, 0, 0.2), nm, 0.0),
             box(C, "no3", (0.16, 0.035, 0.05), (0.17, 0, 0.39), nm, 0.0)]
    single("PR_Note", parts, C)
    for n in ("PR_Bell", "PR_Mug", "PR_Note"):
        o = bpy.data.objects[n]; o.location = (0, 0, -50); o.hide_render = True; o.hide_viewport = True
    # swing set in the yard
    Y = coll("YARD")
    st = mat("#d8342c", 0.4)
    for x in (9.0, 15.0):
        for dy in (-0.9, 0.9):
            leg = box(Y, f"SW_Leg{x}{dy}", (0.14, 0.14, 2.75), (x, 206.0 + dy * 0.5, 1.3), st, 0.03)
            leg.rotation_euler = (math.radians(-18 if dy < 0 else 18), 0, 0)
    box(Y, "SW_Top", (6.3, 0.16, 0.16), (12.0, 206.0, 2.6), st, 0.03)
    for i, x in enumerate((10.6, 13.4)):
        pv = empty(Y, f"SWING{i}", (x, 206.0, 2.55))
        for dx in (-0.28, 0.28):
            r = box(Y, f"SW_Rope{i}{dx}", (0.03, 0.03, 1.95), (dx, 0, -0.98), mat("#3a3a3a", 0.6), 0.0); r.parent = pv
        sbx = box(Y, f"SW_Seat{i}", (0.7, 0.3, 0.06), (0, 0, -1.98), mat("#2f5fd0", 0.5), 0.02); sbx.parent = pv
    for o in bpy.data.objects:
        if o.name.startswith("FT_"): o.hide_render = True; o.hide_viewport = True


# ---------------------------------------------------------------- reveal model: town on a giant dog
def diorama():
    C = coll("DIORAMA")
    X0 = -800.0
    root = empty(C, "DIO_ROOT", (X0, 0, 0))
    fur, muz = mat(FUR, 0.85), mat(MUZ, 0.85)
    slab(C, "DIO_Ground", X0 - 400, X0 + 400, -400, 400, -0.5, 0.0, tmat("grass", 3.0), 0)
    body_p = empty(C, "DIO_BODY", (0, 0, 0), root)
    parts = [box(C, "DIO_Body", (150, 64, 34), (0, 0, 17), fur, 10.0),
             box(C, "DIO_Back", (146, 60, 2.5), (0, 0, 34.4), tmat("grass", 2.0), 2.0),
             box(C, "DIO_PawFL", (16, 22, 9), (72, -22, 4.5), muz, 3.5), box(C, "DIO_PawFR", (16, 22, 9), (72, 22, 4.5), muz, 3.5),
             box(C, "DIO_PawBL", (20, 18, 10), (-58, -36, 5), fur, 4.0), box(C, "DIO_PawBR", (20, 18, 10), (-58, 36, 5), fur, 4.0)]
    par(parts, body_p)
    # the town on its back: road, houses, school, trees, fallen water tower
    town = []
    town.append(box(C, "DIO_Road", (130, 7, 0.4), (0, -4, 35.8), tmat("asphalt", 2.0), 0.0))
    hs = ["house_yel", "house_red", "house_blu", "house_grn", "house_pur"]
    for i, x in enumerate((-55, -38, -21, -4, 13, 30, 47)):
        town.append(kit(C, f"DIO_HouseN{i}", hs[i % 5], (x, 9, 35.6), 0, KIT * 0.95))
        if i % 2 == 0: town.append(kit(C, f"DIO_HouseS{i}", hs[(i + 2) % 5], (x + 6, -18, 35.6), 180, KIT * 0.95))
    town.append(box(C, "DIO_School", (24, 10, 9), (52, -20, 40.1), tmat("brick", 1.2), 0.1))
    for i, (x, y) in enumerate(((-64, -16), (-30, 22), (6, 24), (40, 22), (-10, -26), (24, -26), (60, 6))):
        town.append(kit(C, f"DIO_Tree{i}", "tree", (x, y, 35.6), i * 50, KIT * 1.1))
    wt = water_tower(C, (-46, -24, 35.6)); wt.name = "DIO_WT"; wt.rotation_euler = (math.radians(-80), 0, math.radians(20))
    for o in [wt] + town:
        o.parent = body_p
    # head (raised, turned toward the camera side -Y) + tail
    H = dog_head(C, "DIOH", (0, 0, 0), s=1.0, grassy=True)
    H["root"].parent = root; H["root"].location = (86, 0, 26); H["root"].rotation_euler = (math.radians(-8), 0, math.radians(58))
    for side in ("L", "R"): H["ear" + side].rotation_euler = (0, math.radians(-14 if side == "L" else 14), 0)
    tail = tail_ridge(C, "DIOT", (-74, 0, 22), length=46, yaw=-90)
    tail.parent = root; tail.location = (-74, 0, 22); tail.rotation_euler = (math.radians(35), 0, math.radians(-90))
    sun = bpy.data.objects["SUN"]
    return root, H, tail, body_p


def build_whistle_world():
    dusk_sky()
    C = coll("WHISTLE")
    H = dog_head(C, "HILL", (0, 0, 0), s=1.5, coat="grass")
    H["root"].location = (-4.0, 84.0, -14.0)        # sunk: reads as a grassy hill behind the house
    for side, sx in (("L", -1), ("R", 1)): H["earL" if side == "L" else "earR"].rotation_euler = (0, math.radians(sx * 100), 0)
    t = tail_ridge(C, "TAIL", (62.0, -80.0, -6.0), length=62, yaw=-90)   # tail lies along +X->-X behind the far houses
    water_tower(C, (14.0, -66.0, 0.0))
    slab(C, "WH_FarGround", -160, 160, -160, -80, -0.2, 0.0, tmat("grass", 1.2), 0)
    slab(C, "WH_NorthGround", -160, 160, 25, 170, -0.2, 0.0, tmat("grass", 1.2), 0)
    power_lines()
    for i in range(5): pup(coll("PUPS"), f"PUP_{i}", col=i)
    small_props()
    diorama()
    return H
