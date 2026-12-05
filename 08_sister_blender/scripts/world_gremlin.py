"""
world_gremlin.py: extra sets/props for "In this town, only my brother and I can see the GREMLIN".
exec AFTER world_my.py and world_whistle.py (uses its helpers: empty, par, dusk_sky, power_lines, small_props):
    build_gremlin_world()

Geography
  home street (world_my): our house (-2,-9.7), lawn top 0.29, sidewalk y -28.6..-27 (top 0.14), road y -36..-28.6
  STOP sign            hinge at (-9.0, -27.6, 1.25) on the sidewalk, face -Y; HINGE rotates about Y to fold it
  WIRES + 3 pigeons    pole line y -26.6 (whistle power_lines), birds WI_Bird0..2 at x -6..-4
  YARD swings          (12, 206) SWING0/1 (whistle small_props)
  WT2_PIV              hollow water tower in the east field, pivot (48, -57, 0); rotate X negative = falls +Y
  SQUARE  X0=-200      raised stage platform top z 0 (x -280..-120, y -90..40), plaza paving, clock tower (-200, 20)
                       top deck z 20; shops around; SKY_SHEET backdrop y=45 (falls back, shape keys K1..K3)
  STUDIO               dark floor z -3, giant shelves at y 200 with mini towns; truss spot lights STU_Spot*
  GREMLINS             GR0 (hero, clipboard + pencil), GR1, GR2 (crew). Root at feet, faces +Y at yaw 0.
  INSERT  (600, 0)     big clipboard for the close-ups: paper faces -Y, ticks TK0..6, pencil INS_Pencil, hand INS_Hand
"""
import bpy, bmesh, math, os
from mathutils import Vector

GTEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/11_gremlin/tex/"
X0 = -200.0
GS = 0.72                      # gremlin scale -> ~0.5 m tall (knee-high to Dad)
SKIN, BELLY, EARIN = "#8b9199", "#b4b9bf", "#d88c98"


def amat(fn, emit=0.0, alpha=True):
    """image material with alpha (dithered) — signs, ticks, clock face."""
    key = "GA_" + fn + str(emit)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(GTEX + fn, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.7
    if alpha: L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit: L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m


def tri_cyl(C, name, r, h, center, m, n=24, r2=None, rot=(0, 0, 0), caps=True):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=caps, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = center
    o.rotation_euler = [math.radians(a) for a in rot]; me.materials.append(m)
    return o


def ch(o, p):
    o.parent = p
    return o


# ---------------------------------------------------------------- the gremlin
def gremlin(C, name, tools=True):
    """returns dict of pivots. Pivot rotations: arm/leg X+ = swing forward, head X+ = look up, Z = turn."""
    sk, be, dk = mat(SKIN, 0.75), mat(BELLY, 0.8), mat("#2a1418", 0.5)
    root = empty(C, name, (0, 0, 0))
    body = empty(C, name + "_BODY", (0, 0, 0.20), root)                   # lean / bob pivot at the hips
    P = {"root": root, "body": body}
    ch(box(C, name + "_Torso", (0.26, 0.2, 0.25), (0, 0, 0.115), sk, 0.06), body)
    ch(box(C, name + "_Belly", (0.16, 0.03, 0.15), (0, 0.095, 0.11), be, 0.03), body)
    if tools:
        ch(box(C, name + "_Belt", (0.285, 0.225, 0.05), (0, 0, 0.015), mat("#6b4325", 0.7), 0.015), body)
        ch(box(C, name + "_Buckle", (0.05, 0.02, 0.04), (0, 0.118, 0.015), mat("#e8c24a", 0.3, metal=0.8), 0.005), body)
        ch(box(C, name + "_Wrench", (0.025, 0.015, 0.11), (0.085, 0.12, -0.02), mat("#c5ccd4", 0.25, metal=0.8), 0.005), body)
        ch(box(C, name + "_WrenchH", (0.05, 0.015, 0.025), (0.085, 0.12, -0.075), mat("#c5ccd4", 0.25, metal=0.8), 0.005), body)
        ch(box(C, name + "_HamH", (0.02, 0.02, 0.11), (-0.085, 0.125, -0.02), mat("#8a5a32", 0.7), 0.004), body)
        ch(box(C, name + "_HamHd", (0.075, 0.03, 0.03), (-0.085, 0.125, 0.035), mat("#55595f", 0.35, metal=0.6), 0.006), body)
        ch(tri_cyl(C, name + "_Screw", 0.014, 0.07, (-0.03, 0.125, -0.02), mat("#f2c230", 0.5), n=8), body)
        ch(tri_cyl(C, name + "_ScrewT", 0.005, 0.05, (-0.03, 0.125, -0.075), mat("#c5ccd4", 0.25, metal=0.8), n=6), body)
    head = empty(C, name + "_HEAD", (0, 0, 0.245), body); P["head"] = head
    ch(box(C, name + "_Skull", (0.36, 0.28, 0.26), (0, 0, 0.13), sk, 0.07), head)
    ch(box(C, name + "_Nose", (0.06, 0.06, 0.06), (0, 0.15, 0.115), mat("#6f757e", 0.7), 0.02), head)
    for side, sx in (("L", -1), ("R", 1)):
        ch(box(C, f"{name}_Eye{side}", (0.095, 0.02, 0.075), (sx * 0.085, 0.141, 0.165), mat("#ffd23a", 0.3, emit=1.6), 0.015), head)
        ch(box(C, f"{name}_Pup{side}", (0.022, 0.024, 0.062), (sx * 0.08, 0.148, 0.165), mat("#111114", 0.2), 0.004), head)
        br = ch(box(C, f"{name}_Brow{side}", (0.1, 0.02, 0.022), (sx * 0.085, 0.144, 0.222), mat("#3e434a", 0.6), 0.006), head)
        br.rotation_euler = (0, math.radians(sx * -16), 0)
        ear = empty(C, f"{name}_EAR{side}", (sx * 0.17, 0, 0.17), head)
        e = tri_cyl(C, f"{name}_EarM{side}", 0.075, 0.3, (sx * 0.13, 0, 0), sk, n=4, r2=0.0, rot=(0, sx * 90, 0))
        e.scale = (1.0, 0.45, 1.0); ch(e, ear)
        ei = tri_cyl(C, f"{name}_EarI{side}", 0.05, 0.22, (sx * 0.12, 0.022, 0), mat(EARIN, 0.7), n=4, r2=0.0, rot=(0, sx * 90, 0))
        ei.scale = (1.0, 0.3, 1.0); ch(ei, ear)
        ear.rotation_euler = (0, math.radians(sx * -18), 0); P["ear" + side] = ear
        arm = empty(C, f"{name}_ARM{side}", (sx * 0.15, 0, 0.21), body); P["arm" + side] = arm
        ch(box(C, f"{name}_ArmM{side}", (0.065, 0.065, 0.19), (0, 0, -0.09), sk, 0.02), arm)
        ch(box(C, f"{name}_Hand{side}", (0.08, 0.07, 0.065), (0, 0.01, -0.205), sk, 0.02), arm)
        for k, dx in enumerate((-0.025, 0, 0.025)):
            ch(tri_cyl(C, f"{name}_Claw{side}{k}", 0.009, 0.035, (dx, 0.03, -0.25), mat("#e9e4d6", 0.5), n=6, r2=0.0, rot=(180, 0, 0)), arm)
        leg = empty(C, f"{name}_LEG{side}", (sx * 0.07, 0, 0.20), root); P["leg" + side] = leg
        ch(box(C, f"{name}_LegM{side}", (0.075, 0.075, 0.16), (0, 0, -0.08), sk, 0.02), leg)
        ch(box(C, f"{name}_Foot{side}", (0.1, 0.16, 0.045), (0, 0.035, -0.178), sk, 0.02), leg)
    ch(box(C, name + "_Mouth", (0.2, 0.02, 0.045), (0, 0.141, 0.055), dk, 0.012), head)
    for k, dx in enumerate((-0.07, -0.025, 0.025, 0.07)):
        t = ch(tri_cyl(C, f"{name}_Tooth{k}", 0.014, 0.028, (dx, 0.152, 0.07), mat("#ffffff", 0.3), n=4, r2=0.0, rot=(180, 0, 45)), head)
    root.scale = (GS, GS, GS); root.location = (0, 900, -50)
    return P


def clipboard(C, name, arm):
    """small clipboard held in the gremlin's left hand (paper faces back toward the gremlin's face)."""
    piv = empty(C, name, (0.0, 0.07, -0.21), arm)
    ch(box(C, name + "_Board", (0.15, 0.012, 0.2), (0, 0, 0.06), mat("#a8743e", 0.6), 0.008), piv)
    ch(box(C, name + "_Clip", (0.05, 0.02, 0.025), (0, 0, 0.16), mat("#c5ccd4", 0.25, metal=0.8), 0.005), piv)
    pp = plane(C, name + "_Paper", 0.13, 0.17, (0, -0.0075, 0.055), amat("clip_paper.png", alpha=False), rot=(90, 0, 0)); ch(pp, piv)
    piv.rotation_euler = (math.radians(-60), 0, 0)
    return piv


def pencil(C, name, parent, loc=(0, 0.03, -0.24), s=1.0):
    piv = empty(C, name, loc, parent)
    ch(tri_cyl(C, name + "_Wood", 0.007 * s, 0.12 * s, (0, 0, 0), mat("#f2c230", 0.5), n=6), piv)
    ch(tri_cyl(C, name + "_Tip", 0.007 * s, 0.022 * s, (0, 0, -0.071 * s), mat("#e8c9a0", 0.7), n=6, r2=0.0015 * s), piv)
    ch(tri_cyl(C, name + "_Eraser", 0.0072 * s, 0.018 * s, (0, 0, 0.069 * s), mat("#e07f95", 0.7), n=8), piv)
    piv.rotation_euler = (math.radians(70), 0, 0)
    return piv


# ---------------------------------------------------------------- stop sign
def stop_sign():
    C = coll("STOPSIGN")
    steel = mat("#9aa3ad", 0.4, metal=0.6)
    base = (-9.0, -27.6)
    tri_cyl(C, "SS_PoleLo", 0.04, 1.25, (base[0], base[1], 0.14 + 0.62), steel, n=10)
    hinge = empty(C, "SS_HINGE", (base[0], base[1], 1.37))
    ch(tri_cyl(C, "SS_PoleHi", 0.04, 0.9, (0, 0, 0.45), steel, n=10), hinge)
    back = tri_cyl(C, "SS_Back", 0.39, 0.03, (0, 0.03, 1.05), steel, n=8, rot=(90, 22.5, 0)); ch(back, hinge)
    for p_ in back.data.polygons: p_.use_smooth = False
    face = plane(C, "SS_Face", 0.8, 0.8, (0, 0.0, 1.05), amat("stop.png"), rot=(90, 0, 0)); ch(face, hinge)
    return hinge


# ---------------------------------------------------------------- hollow water tower
def hollow_tower(C, loc):
    piv = empty(C, "WT2_PIV", (loc[0], loc[1] - 3.0, 0.0))
    steel, blue, ply = mat("#9aa3ad", 0.4, metal=0.5), mat("#7fb7e8", 0.45), mat("#b08a5a", 0.85)
    parts = [tri_cyl(C, f"WT2_Leg{i}", 0.35, 14.0, (x, y + 3.0, 7.0), steel, n=12) for i, (x, y) in enumerate(((-3, -3), (3, -3), (-3, 3), (3, 3)))]
    parts += [box(C, "WT2_Brace1", (6.4, 0.25, 0.25), (0, 0, 6), steel, 0.0), box(C, "WT2_Brace2", (6.4, 0.25, 0.25), (0, 6, 6), steel, 0.0),
              box(C, "WT2_Brace3", (0.25, 6.4, 0.25), (-3, 3, 6), steel, 0.0), box(C, "WT2_Brace4", (0.25, 6.4, 0.25), (3, 3, 6), steel, 0.0)]
    tank = tri_cyl(C, "WT2_Tank", 5.0, 7.0, (0, 3.0, 17.5), blue, n=40, caps=False)
    tank.data.materials.append(ply)
    so = tank.modifiers.new("solid", 'SOLIDIFY'); so.thickness = 0.14; so.offset = -1; so.material_offset = 1; so.material_offset_rim = 1
    for p in tank.data.polygons: p.use_smooth = False
    parts.append(tank)
    parts.append(tri_cyl(C, "WT2_Bottom", 5.0, 0.2, (0, 3.0, 14.05), blue, n=40))
    parts.append(tri_cyl(C, "WT2_Roof", 5.4, 2.6, (0, 3.0, 22.3), mat("#e9eef2", 0.5), n=40, r2=0.4))
    parts.append(box(C, "WT2_Band", (10.2, 10.2, 0.4), (0, 3.0, 15.2), mat("#f2f2f2", 0.5), 0.0))
    # inside: plywood cross braces (it is a prop)
    parts.append(box(C, "WT2_InX", (9.6, 0.25, 0.4), (0, 3.0, 18.0), ply, 0.02))
    parts.append(box(C, "WT2_InY", (0.25, 9.6, 0.4), (0, 3.0, 18.0), ply, 0.02))
    parts.append(box(C, "WT2_InPost", (0.3, 0.3, 6.6), (0, 3.0, 17.6), ply, 0.02))
    for o in parts: o.parent = piv
    piv.location = (loc[0], loc[1] - 3.0, 0.0)
    return piv


# ---------------------------------------------------------------- main street square
def shop(C, name, loc, yaw, col, sign, w=9.0, d=7.0, h=6.0):
    p = empty(C, name, loc); p.rotation_euler = (0, 0, math.radians(yaw))
    wall = mat(col, 0.8); trim = mat("#f2ece0", 0.7)
    ch(box(C, name + "_Body", (w, d, h), (0, d / 2, h / 2), wall, 0.08), p)
    ch(box(C, name + "_Cap", (w + 0.3, d + 0.3, 0.35), (0, d / 2, h + 0.1), trim, 0.05), p)
    ch(box(C, name + "_Door", (1.3, 0.12, 2.3), (-w * 0.28, -0.03, 1.15), mat("#5a3a22", 0.6), 0.03), p)
    ch(box(C, name + "_Win", (w * 0.42, 0.1, 1.9), (w * 0.15, -0.03, 1.55), mat("#ffe2a0", 0.2, emit=0.9), 0.02), p)
    ch(box(C, name + "_WinTop", (w * 0.36, 0.1, 0.9), (0, -0.03, 4.4), mat("#ffe2a0", 0.2, emit=0.7), 0.02), p)
    aw = ch(box(C, name + "_Awning", (w * 0.9, 1.4, 0.12), (0, -0.62, 3.05), mat("#d8342c" if yaw % 180 else "#2f8a5f", 0.7), 0.03), p)
    aw.rotation_euler = (math.radians(-14), 0, 0)
    ch(plane(C, name + "_Sign", w * 0.62, w * 0.62 / 4, (0, -0.08, 3.85), amat(f"shop_{sign}.png", emit=0.25, alpha=False), rot=(90, 0, 0)), p)
    return p


def clock_tower(C):
    x, y = X0, 15.0
    brick = tmat("brick", 1.0); stone = mat("#d8ccb0", 0.8)
    box(C, "CT_Body", (5, 5, 16), (x, y, 8), brick, 0.05)
    box(C, "CT_Band", (5.4, 5.4, 0.5), (x, y, 15.9), stone, 0.05)
    box(C, "CT_Clock", (5.8, 5.8, 3.8), (x, y, 18.0), stone, 0.08)
    box(C, "CT_Deck", (6.2, 6.2, 0.3), (x, y, 20.05), mat("#8d8f94", 0.8), 0.04)
    for i, (dx, dy) in enumerate(((-2.9, 0), (2.9, 0), (0, -2.9), (0, 2.9))):
        box(C, f"CT_Rail{i}", (0.25 if dx else 6.0, 6.0 if dx else 0.25, 0.55), (x + dx, y + dy, 20.45), stone, 0.04)
    tri_cyl(C, "CT_Spire", 0.07, 3.5, (x + 1.6, y + 1.6, 21.9), mat("#c5ccd4", 0.3, metal=0.7), n=8)
    box(C, "CT_Flag", (0.9, 0.03, 0.55), (x + 2.07, y + 1.6, 23.2), mat("#e23b3b", 0.6), 0.0)
    plane(C, "CT_Face", 3.2, 3.2, (x, y - 2.93, 18.0), amat("clock.png"), rot=(90, 0, 0))
    hm = mat("#1d1d22", 0.4)
    hh = box(C, "CT_HandH", (0.14, 0.04, 0.9), (x, y - 2.96, 18.0 + 0.4), hm, 0.0); hh.rotation_euler = (0, math.radians(-40), 0)
    mh = box(C, "CT_HandM", (0.1, 0.04, 1.3), (x, y - 2.98, 18.0 + 0.6), hm, 0.0)
    for k in range(5):                                      # brick ledges the gremlin climbs
        box(C, f"CT_Ledge{k}", (5.3, 0.35, 0.18), (x, y - 2.6, 3.0 + k * 2.6), stone, 0.03)
    box(C, "CT_Door", (1.6, 0.1, 2.6), (x, y - 2.53, 1.3), mat("#5a3a22", 0.6), 0.03)
    box(C, "CT_Step", (3.0, 1.2, 0.3), (x, y - 3.1, 0.15), stone, 0.03)


def square():
    C = coll("SQUARE")
    ply = mat("#8a6a48", 0.85); dark = mat("#141519", 0.95)
    slab(C, "SQ_Studio", X0 - 520, X0 + 420, -260, 420, -3.2, -3.0, dark, 0)            # studio floor
    slab(C, "SQ_Platform", X0 - 62, X0 + 62, -62, 33, -3.0, -0.02, ply, 0.05)             # the set's stage riser
    slab(C, "SQ_Grass", X0 - 62, X0 + 62, -62, 33, -0.02, 0.0, tmat("grass", 1.4), 0)
    slab(C, "SQ_Plaza", X0 - 19, X0 + 19, -26, 26, 0.0, 0.06, mat("#cbbd9f", 0.85), 0.01)
    slab(C, "SQ_Road", X0 - 62, X0 + 62, -34, -26, 0.0, 0.03, tmat("asphalt", 2.0), 0)
    clock_tower(C)
    shops = [((-19.0, 11.0), 90, "#e8b04a", "bakery"), ((-19.0, 1.0), 90, "#7fb7e8", "books"), ((-19.0, -9.0), 90, "#e88a9a", "flowers"),
             ((-19.0, -19.0), 90, "#a6d07a", "cafe"),
             ((19.0, 11.0), -90, "#c59ae8", "toys"), ((19.0, 1.0), -90, "#f2d27a", "hardware"), ((19.0, -9.0), -90, "#8fd3c7", "cafe"),
             ((19.0, -19.0), -90, "#e8a070", "bakery"),
             ((-10.5, 22.0), 0, "#e8b04a", "books"), ((10.5, 22.0), 0, "#e88a9a", "toys"),
             ((-15.0, -36.0), 180, "#7fb7e8", "hardware"), ((-5.0, -36.0), 180, "#f2d27a", "flowers"), ((5.0, -36.0), 180, "#a6d07a", "books"), ((15.0, -36.0), 180, "#e88a9a", "cafe")]
    for i, ((dx, dy), yaw, col, sg) in enumerate(shops):
        # yaw 90 faces +X; body extends behind (local +Y)
        shop(C, f"SH_{i}", (X0 + dx, dy, 0.06), yaw, col, sg)
    for i, (dx, dy) in enumerate(((-13, -25), (13, -25), (-16, 19), (16, 19), (-16, -4), (16, -4))):
        kit(C, f"SQ_Lamp{i}", "lamp", (X0 + dx, dy, 0.06), 0, KIT * 0.6)
    for i, (dx, dy, yaw) in enumerate(((-13, 7, 90), (13, 7, -90), (-13, -15, 90), (13, -15, -90))):
        p = empty(C, f"SQ_Bench{i}", (X0 + dx, dy, 0.06)); p.rotation_euler = (0, 0, math.radians(yaw))
        ch(box(C, f"SQ_BenchSeat{i}", (2.2, 0.6, 0.1), (0, 0, 0.48), mat("#a9713d", 0.7), 0.02), p)
        ch(box(C, f"SQ_BenchBack{i}", (2.2, 0.08, 0.5), (0, 0.28, 0.8), mat("#a9713d", 0.7), 0.02), p)
        for sx in (-0.9, 0.9): ch(box(C, f"SQ_BenchLeg{i}{sx}", (0.08, 0.5, 0.45), (sx, 0, 0.23), mat("#3a3a3a", 0.5), 0.01), p)
    for i, (dx, dy) in enumerate(((-34, -45), (34, -45), (-40, 26), (40, 26), (-44, -15), (44, -15), (-30, 29), (30, 29))):
        kit(C, f"SQ_Tree{i}", "tree", (X0 + dx, dy, 0.0), i * 37, KIT * 1.4)
    for i, (dx, dy) in enumerate(((-6, -24), (6, -24), (-5, 15), (5, 15))):
        kit(C, f"SQ_Bush{i}", "bush", (X0 + dx, dy, 0.06), 0, KIT * 0.9)
    # a bench prop the crew carries off + a facade with braces (reads as a set piece)
    for i, (dx, dy) in enumerate(((-19.0, 1.0), (19.0, 1.0))):
        sx = 1 if dx < 0 else -1
        for k in (-3, 0, 3):
            b = box(C, f"SQ_Brace{i}{k}", (0.2, 0.2, 7.5), (X0 + dx - sx * 7.4, dy + k, 2.8), ply, 0.02)
            b.rotation_euler = (0, math.radians(sx * 30), 0)


# ---------------------------------------------------------------- the paper sky
def sky_material():
    m = bpy.data.materials.new("SKY_PaperMat"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links
    for n in list(N): N.remove(n)
    out = N.new("ShaderNodeOutputMaterial"); em = N.new("ShaderNodeEmission"); tc = N.new("ShaderNodeTexCoord")
    sep = N.new("ShaderNodeSeparateXYZ"); ramp = N.new("ShaderNodeValToRGB"); noi = N.new("ShaderNodeTexNoise")
    mix = N.new("ShaderNodeMix"); mix.data_type = 'RGBA'
    L.new(tc.outputs["UV"], sep.inputs[0]); L.new(sep.outputs["Y"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (*hexc("#f0b08a"), 1); ramp.color_ramp.elements[1].color = (*hexc("#33467e"), 1)
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 0.8
    e = ramp.color_ramp.elements.new(0.35); e.color = (*hexc("#c98f9a"), 1)
    noi.inputs["Scale"].default_value = 3.0; noi.inputs["Detail"].default_value = 4.0
    L.new(tc.outputs["UV"], noi.inputs["Vector"])
    cl = N.new("ShaderNodeValToRGB"); L.new(noi.outputs["Fac"], cl.inputs["Fac"])
    cl.color_ramp.elements[0].position = 0.55; cl.color_ramp.elements[0].color = (0, 0, 0, 1)
    cl.color_ramp.elements[1].position = 0.72; cl.color_ramp.elements[1].color = (1, 1, 1, 1)
    L.new(cl.outputs["Color"], mix.inputs["Factor"]); L.new(ramp.outputs["Color"], mix.inputs[6])
    mix.inputs[7].default_value = (*hexc("#f6d6c8"), 1)
    L.new(mix.outputs[2], em.inputs["Color"]); em.inputs["Strength"].default_value = 1.0
    L.new(em.outputs[0], out.inputs["Surface"])
    return m


def sky_sheet():
    """vertical sheet W x H, bottom edge on the pivot; shape keys K1..K3 fall it backward (+Y) with a paper curl,
    left corner leading."""
    C = coll("SKYSHEET")
    W, H, NX, NY = 260.0, 140.0, 52, 40
    me = bpy.data.meshes.new("SKY_SHEET"); bm = bmesh.new()
    uvl = bm.loops.layers.uv.new("UVMap")
    vs = [[bm.verts.new((-W / 2 + W * i / NX, 0.0, H * j / NY)) for i in range(NX + 1)] for j in range(NY + 1)]
    for j in range(NY):
        for i in range(NX):
            f = bm.faces.new((vs[j][i], vs[j][i + 1], vs[j + 1][i + 1], vs[j + 1][i]))
            for l, (a, b) in zip(f.loops, ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))): l[uvl].uv = (a / NX, b / NY)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("SKY_SHEET", me); C.objects.link(o); o.location = (X0, 40.0, -3.0)
    me.materials.append(sky_material())
    o.shape_key_add(name="Basis")
    stages = [(14, 60, 26), (48, 46, 16), (88, 6, 4)]           # (base deg, curl deg along height, left-corner lead deg)
    for k, (r, b, lead) in enumerate(stages):
        sk = o.shape_key_add(name=f"K{k + 1}")
        for idx, v in enumerate(me.vertices):
            x, z = v.co.x, v.co.z
            u = (x + W / 2) / W                                   # 0 left .. 1 right
            s = z / H
            base = math.radians(r + lead * (1 - u))
            curl = math.radians(b)
            # integrate the bent strip from the bottom: phi(s) = base + curl * s  (phi from vertical toward +Y)
            if abs(curl) < 1e-4:
                yy, zz = z * math.sin(base), z * math.cos(base)
            else:
                Rr = H / curl
                yy = Rr * (math.cos(base) - math.cos(base + curl * s))
                zz = Rr * (math.sin(base + curl * s) - math.sin(base))
            sk.data[idx].co = Vector((x, yy, max(zz, 0.15)))
    return o


# ---------------------------------------------------------------- the studio behind the sky
def studio():
    C = coll("STUDIO")
    wood = mat("#6b4a2e", 0.8); steel = mat("#2a2c31", 0.5, metal=0.5)
    SY = 200.0
    xs = [X0 - 200, X0 - 100, X0, X0 + 100, X0 + 200]
    levels = [-3.0, 36.0, 75.0, 114.0]
    for i, x in enumerate(xs):
        box(C, f"STU_Up{i}", (4, 36, 160), (x, SY, 77), wood, 0.3)
    for j, z in enumerate(levels[1:] + [153.0]):
        box(C, f"STU_Shelf{j}", (408, 36, 3.0), (X0, SY, z), wood, 0.3)
    box(C, "STU_BackBoard", (408, 2, 160), (X0, SY + 18, 77), mat("#3a2a1c", 0.9), 0.0)
    # mini towns: copies of kit houses + trees on green/snow/sand bases
    src = {g: kit(C, "STU_SRC_" + g, g, (0, 0, -80), 0, KIT * 1.6) for g in ("house_yel", "house_red", "house_blu", "house_grn", "house_pur", "tree")}
    bases = ["#5a9a4a", "#eef2f6", "#d8b878", "#5a9a4a", "#7aa85a", "#eef2f6"]
    labels = ["town06", "town07", "town08", "town09", "town10", "town11", "town12", "next"]
    n = 0
    for j, z in enumerate(levels):
        for i in range(4):
            cx = (xs[i] + xs[i + 1]) / 2; top = z + 1.5
            if j == 0 and i in (1, 2): continue                  # floor bays behind our town stay empty (sheet lands there)
            bcol = bases[(i + j) % len(bases)]
            slab(C, f"STU_Base{j}{i}", cx - 40, cx + 40, SY - 13, SY + 11, top, top + 1.2, mat(bcol, 0.85), 0.2)
            hs = ["house_yel", "house_red", "house_blu", "house_grn", "house_pur"]
            for k in range(5):
                g = hs[(k + i + j) % 5]
                o = src[g].copy(); C.objects.link(o); o.name = f"STU_H{j}{i}{k}"
                o.location = (cx - 30 + k * 15, SY - 3 + (k % 2) * 6, top + 1.2); o.rotation_euler = (0, 0, 0)
            for k in range(3):
                o = src["tree"].copy(); C.objects.link(o); o.name = f"STU_T{j}{i}{k}"
                o.location = (cx - 22 + k * 22, SY + 6, top + 1.2)
            lab = labels[n % len(labels)] if not (j == 1 and i == 1) else "next"
            if j == 1 and i == 1:                                  # the empty NEXT bay: bare base, no houses
                for k in range(5): bpy.data.objects[f"STU_H{j}{i}{k}"].hide_render = True; bpy.data.objects[f"STU_H{j}{i}{k}"].hide_viewport = True
                for k in range(3): bpy.data.objects[f"STU_T{j}{i}{k}"].hide_render = True; bpy.data.objects[f"STU_T{j}{i}{k}"].hide_viewport = True
            plane(C, f"STU_Label{j}{i}", 22, 6.9, (cx, SY - 14.2, top + 1.2 + 3.6), amat(f"label_{lab}.png", emit=0.3, alpha=False), rot=(90, 0, 0))
            n += 1
    for g, o in src.items(): o.hide_render = True; o.hide_viewport = True
    # truss + spot lights over the set
    for i, x in enumerate((X0 - 40, X0 - 14, X0 + 14, X0 + 40)):
        box(C, f"STU_Truss{i}", (1.2, 150, 1.2), (x, -20, 46), steel, 0.05)
    spots = []
    for i, (dx, dy) in enumerate(((-40, -40), (-14, -55), (14, -55), (40, -40), (-26, 0), (26, 0))):
        loc = Vector((X0 + dx, dy, 45.0)); tgt = Vector((X0 + dx * 0.25, dy * 0.4 + 2, 0))
        h = tri_cyl(C, f"STU_Can{i}", 1.1, 2.2, tuple(loc), mat("#1c1d22", 0.4, metal=0.6), n=16); h.visible_shadow = False
        q = (tgt - loc).to_track_quat('-Z', 'Y'); h.rotation_euler = q.to_euler()
        lm = mat("#fff4dc", 0.2, emit=6.0).copy(); lm.name = f"STU_LensMat{i}"
        lens = tri_cyl(C, f"STU_Lens{i}", 0.95, 0.1, (0, 0, -1.12), lm, n=16)
        lens.parent = h; lens.visible_shadow = False
        L = bpy.data.lights.new(f"STU_Spot{i}", 'SPOT'); L.energy = 0.0; L.spot_size = math.radians(55); L.spot_blend = 0.4
        L.color = (1.0, 0.93, 0.8); L.shadow_soft_size = 0.8
        lo = bpy.data.objects.new(f"STU_Spot{i}", L); C.objects.link(lo); lo.location = loc; lo.rotation_euler = q.to_euler()
        spots.append((lo, lens))
    # work lamp (stays on when the show is over)
    W = bpy.data.lights.new("STU_Work", 'POINT'); W.energy = 0.0; W.color = (1.0, 0.8, 0.55); W.shadow_soft_size = 0.4
    wo = bpy.data.objects.new("STU_Work", W); C.objects.link(wo); wo.location = (X0 + 1.2, -2.6, 6.6)
    tri_cyl(C, "STU_WorkCord", 0.03, 38.0, (X0 + 1.2, -2.6, 26.4), mat("#111111", 0.5), n=6)
    sh_ = tri_cyl(C, "STU_WorkShade", 0.6, 0.6, (X0 + 1.2, -2.6, 7.2), mat("#3a3d44", 0.4, metal=0.6), n=16, r2=0.15); sh_.visible_shadow = False
    bu_ = tri_cyl(C, "STU_WorkBulb", 0.18, 0.3, (X0 + 1.2, -2.6, 6.85), mat("#ffd9a0", 0.2, emit=8.0).copy(), n=12); bu_.visible_shadow = False; bu_.data.materials[0].name = "STU_BulbMat"
    # shelf wash lights
    for i, x in enumerate((X0 - 150, X0, X0 + 150)):
        A = bpy.data.lights.new(f"STU_Wash{i}", 'AREA'); A.energy = 0.0; A.size = 120; A.color = (1.0, 0.9, 0.75)
        ao = bpy.data.objects.new(f"STU_Wash{i}", A); C.objects.link(ao); ao.location = (x, 120.0, 90.0)
        ao.rotation_euler = (math.radians(55), 0, 0)
    return spots


# ---------------------------------------------------------------- close-up insert set
def insert_set():
    C = coll("INSERT")
    x, y, z = 600.0, 0.0, 1.0
    slab(C, "INS_Desk", x - 2, x + 2, -0.6, 1.5, z - 0.62, z - 0.6, mat("#6b4a2e", 0.8), 0.0)   # (unused backdrop floor)
    box(C, "INS_Board", (0.68, 0.03, 0.95), (x, y + 0.02, z - 0.02), mat("#a8743e", 0.6), 0.02)
    box(C, "INS_Clip", (0.22, 0.05, 0.08), (x, y - 0.01, z + 0.44), mat("#c5ccd4", 0.25, metal=0.8), 0.01)
    plane(C, "INS_Paper", 0.6, 0.82, (x, y, z), amat("clip_paper.png", alpha=False), rot=(90, 0, 0))
    plane(C, "INS_Back", 6, 6, (x, y + 0.6, z), mat("#2a2c33", 0.9), rot=(90, 0, 0))
    for i in range(7):
        ypx = 150 + i * 86 + 31
        tx = x + (59 / 600 - 0.5) * 0.6; tz = z + (0.5 - ypx / 820) * 0.82
        plane(C, f"TK{i}", 0.075, 0.075, (tx + 0.004, y - 0.004, tz + 0.012), amat("tick.png"), rot=(90, 0, 0))
    hand = empty(C, "INS_Hand", (x + 0.2, y - 0.08, z - 0.2))
    sk = mat(SKIN, 0.75)
    ch(box(C, "INS_HandM", (0.11, 0.09, 0.09), (0.03, 0, -0.03), sk, 0.03), hand)
    ch(box(C, "INS_ArmM", (0.09, 0.09, 0.3), (0.1, 0.02, -0.2), sk, 0.03), hand).rotation_euler = (0, math.radians(-30), 0)
    for k, dz in enumerate((-0.035, 0.0, 0.035)):
        ch(tri_cyl(C, f"INS_Claw{k}", 0.012, 0.05, (-0.035, -0.01, dz), mat("#e9e4d6", 0.5), n=6, r2=0.0, rot=(0, -90, 0)), hand)
    pc = pencil(C, "INS_Pencil", hand, loc=(-0.02, -0.02, 0.0), s=3.0); pc.rotation_euler = (math.radians(-20), math.radians(-35), 0)
    L = bpy.data.lights.new("INS_Key", 'AREA'); L.energy = 30; L.size = 1.5
    lo = bpy.data.objects.new("INS_Key", L); C.objects.link(lo); lo.location = (x - 0.6, y - 1.4, z + 1.2)
    lo.rotation_euler = (math.radians(50), 0, math.radians(-25))


# ---------------------------------------------------------------- build
def build_gremlin_world():
    dusk_sky()
    C = coll("GREMLINS")
    G = {}
    for n in ("GR0", "GR1", "GR2"):
        G[n] = gremlin(C, n)
    clipboard(C, "GR0_CLIP", bpy.data.objects["GR0_ARML"])
    pencil(C, "GR0_PENCIL", bpy.data.objects["GR0_ARMR"])
    stop_sign()
    hollow_tower(coll("FIELD"), (48.0, -60.0))
    slab(coll("FIELD"), "FI_Ground", 30, 140, -120, -46, -0.2, 0.0, tmat("grass", 1.2), 0)
    power_lines()
    for i in range(3, 10):
        o = bpy.data.objects.get(f"WI_Bird{i}")
        if o: bpy.data.objects.remove(o, do_unlink=True)
    for i, x in enumerate((-6.3, -5.4, -4.5)):
        b = bpy.data.objects[f"WI_Bird{i}"]; b.location = (x, -26.6 + 0.7, 8.15); b.rotation_euler = (0, 0, math.radians(180))
    small_props()
    square()
    sky_sheet()
    studio()
    insert_set()
    return G
