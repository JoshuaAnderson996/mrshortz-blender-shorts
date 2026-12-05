"""
world_court.py: extra sets/props for "In this town, everyone gets invited out... except ME".
exec AFTER world_my.py, world_whistle.py, world_gremlin.py (helpers only).   build_court_world()

Geography
  OLD COURT (world_my SET_Court)  floor top z 0.20, x 91.5..108.5, y 90.5..108.5; hoop rim (100, 107.55, 3.05) faces -Y
                       west fence x 91 (Jaylen leans here), lamp post CT_Post SW corner, pigeon CT_Pigeon on the board
                       BLEACHERS south of the floor, tiers y 85..89.5 facing +Y; scoreboard CT_Score (95, 110.6)
  PARTY  home lawn     (world_my) lawn top 0.29: pool PT_Pool (9, -20.5), pizza table (-9.5, -21), cake table (3.2, -23.6)
                       string lights porch -> poles; party lights PT_L* keyed by party_key()
  RAIN                 RAIN_ROOT over the court (visible only in the rain shot)
  INSERT (700, 0, 1)   table top z 1.0: three party lists fanned (Max crossed out), new list + CROSS stroke + pen hand at x 703
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

CTEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/12_court/tex/"
NARR_SKIN = "#f2c9a0"


def cmat(fn, emit=0.0, alpha=False, rough=0.7):
    key = "CT_" + fn + str(emit) + str(alpha)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(CTEX + fn, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if alpha: L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit: L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m


def uvsphere(C, name, r, loc, m, seg=24, ring=12):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=ring, radius=r, calc_uvs=True)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = loc; me.materials.append(m)
    return o


def bulb_line(C, name, p0, p1, n, sag, cols, r=0.06):
    """string of emissive bulbs on a sagging wire p0 -> p1."""
    p0, p1 = Vector(p0), Vector(p1); wire = mat("#1d1d20", 0.6)
    pts = []
    for i in range(n + 1):
        u = i / n; p = p0.lerp(p1, u); p.z -= sag * 4 * u * (1 - u); pts.append(p)
    for i in range(n):
        a, b = pts[i], pts[i + 1]; d = b - a
        o = tri_cyl(C, f"{name}_W{i}", 0.012, d.length, (a + b) / 2, wire, n=5)
        o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        if i % 1 == 0:
            c = cols[i % len(cols)]
            uvsphere(C, f"{name}_B{i}", r, tuple(a + Vector((0, 0, -0.07))), mat(c, 0.3, emit=6.0), seg=10, ring=6)


# ---------------------------------------------------------------- the ball
def ball(C, name, r=0.12):
    m = cmat("ball.png", rough=0.8)
    o = uvsphere(C, name, r, (0, 900, -50), m, seg=32, ring=16)
    return o


# ---------------------------------------------------------------- old court additions
def court_extras():
    C = coll("COURT2")
    steel = mat("#39424e", 0.4, metal=0.5)
    # net under the rim
    net = tri_cyl(C, "CT_Net", 0.23, 0.42, (100, 107.55, 2.84), mat("#f2f2f2", 0.8), n=16, r2=0.15, caps=False)
    net.modifiers.new("w", 'WIREFRAME').thickness = 0.012
    # lamp post at the SW corner, head over the court
    tri_cyl(C, "CT_Post", 0.09, 6.0, (92.3, 91.4, 3.0), steel, n=10)
    box(C, "CT_PostArm", (1.5, 0.12, 0.12), (93.0, 91.4, 5.95), steel, 0.0)
    box(C, "CT_Head", (0.6, 0.36, 0.16), (93.7, 91.4, 5.85), steel, 0.03)
    box(C, "CT_Bulb", (0.48, 0.26, 0.04), (93.7, 91.4, 5.76), mat("#fff1c8", 0.3, emit=14.0), 0.0)
    L = bpy.data.lights.new("CT_Lamp", 'SPOT'); L.energy = 0.0; L.spot_size = math.radians(115); L.spot_blend = 0.6
    L.color = (1.0, 0.82, 0.55); L.shadow_soft_size = 0.25
    lo = bpy.data.objects.new("CT_Lamp", L); C.objects.link(lo); lo.location = (93.7, 91.4, 5.7)
    lo.rotation_euler = (Vector((99.0, 100.0, 0.2)) - Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler()
    F = bpy.data.lights.new("CT_Fill", 'AREA'); F.energy = 0.0; F.size = 8; F.color = (0.55, 0.65, 1.0)
    fo = bpy.data.objects.new("CT_Fill", F); C.objects.link(fo); fo.location = (100.0, 86.0, 6.0)
    fo.rotation_euler = (Vector((100.0, 99.0, 0.5)) - Vector(fo.location)).to_track_quat('-Z', 'Y').to_euler()
    # pigeon on top of the backboard
    src = bpy.data.objects.get("WI_Bird0")
    if src:
        b = src.copy(); C.objects.link(b); b.name = "CT_Pigeon"; b.parent = None
        b.location = (99.3, 107.85, 4.17); b.rotation_euler = (0, 0, math.radians(185)); b.scale = (0.22, 0.22, 0.22)
    # bleachers south of the floor, facing north
    wood, alu = mat("#c98f55", 0.7), mat("#9aa3ad", 0.4, metal=0.6)
    for i in range(4):
        y1 = 89.6 - i * 1.05; y0 = y1 - 1.05; z = 0.45 * (i + 1)
        slab(C, f"CT_Bl{i}", 92.0, 108.0, y0, y1, z - 0.08, z, wood, 0.02)
        slab(C, f"CT_BlR{i}", 92.0, 108.0, y0 - 0.02, y0 + 0.04, 0.0, z - 0.08, alu, 0.0)
    for x in (92.1, 100.0, 107.9):
        box(C, f"CT_BlLeg{x}", (0.08, 4.2, 0.08), (x, 87.5, 0.9), alu, 0.0).rotation_euler = (math.radians(-23), 0, 0)
    # scoreboard north-west of the hoop, facing the court
    for x in (93.2, 96.8):
        tri_cyl(C, f"CT_ScP{x}", 0.07, 5.2, (x, 110.7, 2.6), steel, n=8)
    box(C, "CT_ScBox", (4.2, 0.25, 2.2), (95.0, 110.75, 4.9), mat("#1b1c22", 0.6), 0.04)
    plane(C, "CT_Score", 4.0, 2.0, (95.0, 110.6, 4.9), cmat("score.png", emit=2.0), rot=(90, 0, 0))
    # an old sneaker, a cone, cracked lines feel
    box(C, "CT_Cone", (0.3, 0.3, 0.05), (106.8, 92.0, 0.225), mat("#f58a25"), 0.02)
    tri_cyl(C, "CT_ConeT", 0.13, 0.42, (106.8, 92.0, 0.46), mat("#f58a25", 0.6), n=12, r2=0.02)


# ---------------------------------------------------------------- party on the home lawn
def party():
    C = coll("PARTY")
    Z = 0.29
    # above-ground pool
    tri_cyl(C, "PT_PoolWall", 2.4, 0.8, (9.0, -20.5, Z + 0.4), mat("#3a8fd6", 0.5), n=40, caps=False).modifiers.new("s", 'SOLIDIFY').thickness = 0.08
    tri_cyl(C, "PT_PoolRim", 2.45, 0.08, (9.0, -20.5, Z + 0.82), mat("#f2f2f2", 0.5), n=40)
    w = tri_cyl(C, "PT_Water", 2.33, 0.04, (9.0, -20.5, Z + 0.68), mat("#5fd4f0", 0.08, emit=0.6), n=40)
    tri_cyl(C, "PT_Ring", 0.38, 0.12, (8.2, -20.0, Z + 0.72), mat("#ff5a8a", 0.4), n=16).modifiers.new("s", 'SOLIDIFY').thickness = 0.15
    # pizza table
    slab(C, "PT_Table", -10.8, -8.2, -21.6, -20.4, Z + 0.72, Z + 0.78, mat("#e94b5a", 0.6), 0.02)
    for x in (-10.6, -8.4):
        for y in (-21.4, -20.6):
            box(C, f"PT_TLeg{x}{y}", (0.06, 0.06, 0.72), (x, y, Z + 0.36), mat("#ececec"), 0.0)
    for i, x in enumerate((-10.15, -9.45, -8.75)):
        slab(C, f"PT_Box{i}", x - 0.3, x + 0.3, -21.3, -20.7, Z + 0.78, Z + 0.82, mat("#e8dcc6", 0.8), 0.01)
        plane(C, f"PT_Pizza{i}", 0.52, 0.52, (x, -21.0, Z + 0.825), cmat("pizza.png", alpha=True), rot=(0, 0, i * 30))
    plane(C, "PT_List", 0.3, 0.41, (-9.2, -20.55, Z + 0.83), cmat("list_pool.png"), rot=(0, 0, 12))
    # birthday table: cake + candles + balloons
    slab(C, "PT_CTable", 2.4, 4.0, -24.1, -23.1, Z + 0.72, Z + 0.78, mat("#ffffff", 0.6), 0.02)
    for x in (2.5, 3.9):
        for y in (-24.0, -23.2):
            box(C, f"PT_CLeg{x}{y}", (0.06, 0.06, 0.72), (x, y, Z + 0.36), mat("#ececec"), 0.0)
    tri_cyl(C, "PT_Cake", 0.32, 0.26, (3.2, -23.6, Z + 0.91), mat("#f7a8c8", 0.5), n=28)
    tri_cyl(C, "PT_Cake2", 0.22, 0.18, (3.2, -23.6, Z + 1.13), mat("#fff3f8", 0.5), n=28)
    for k in range(5):
        a = k * 72; x, y = 3.2 + 0.13 * math.cos(math.radians(a)), -23.6 + 0.13 * math.sin(math.radians(a))
        tri_cyl(C, f"PT_Candle{k}", 0.015, 0.12, (x, y, Z + 1.28), mat("#7ec8ff"), n=6)
        uvsphere(C, f"PT_Flame{k}", 0.022, (x, y, Z + 1.36), mat("#ffcc55", 0.3, emit=20.0), seg=8, ring=5)
    for k, (dx, dz, c) in enumerate(((0, 2.6, "#ff4d6d"), (0.35, 2.4, "#4dabff"), (-0.3, 2.35, "#ffd24d"), (0.15, 2.85, "#6be08a"), (-0.1, 2.15, "#c77dff"))):
        b = uvsphere(C, f"PT_Balloon{k}", 0.22, (4.4 + dx, -23.4, Z + dz), mat(c, 0.25), seg=16, ring=10); b.scale = (1, 1, 1.2)
        d = Vector((4.15, -23.5, Z + 0.78)) - Vector((4.4 + dx, -23.4, Z + dz - 0.25))
        s = tri_cyl(C, f"PT_BStr{k}", 0.004, d.length, Vector((4.4 + dx, -23.4, Z + dz - 0.25)) + d / 2, mat("#f2f2f2"), n=4)
        s.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    # speaker by the porch
    box(C, "PT_Speaker", (0.6, 0.5, 1.1), (-6.0, -15.6, Z + 0.55), mat("#1e1f24", 0.5), 0.04)
    for z in (0.35, 0.8):
        tri_cyl(C, f"PT_Cone{z}", 0.17, 0.03, (-6.0, -15.86, Z + z), mat("#44464d", 0.4), n=20, rot=(90, 0, 0))
    # string lights: porch roof -> two poles at the lawn front
    wood = mat("#6b4a2e", 0.8)
    for x in (-11.0, 11.0):
        tri_cyl(C, f"PT_Pole{x}", 0.07, 3.4, (x, -25.5, Z + 1.7), wood, n=8)
    cols = ["#ffd27a", "#ff7ab6", "#7ad8ff", "#a8ff7a", "#ffd27a"]
    bulb_line(C, "PT_SL0", (-5.3, -15.2, 3.0), (-11.0, -25.5, Z + 3.35), 14, 0.5, cols)
    bulb_line(C, "PT_SL1", (1.3, -15.2, 3.0), (11.0, -25.5, Z + 3.35), 14, 0.5, cols)
    bulb_line(C, "PT_SL2", (-11.0, -25.5, Z + 3.35), (11.0, -25.5, Z + 3.35), 22, 0.6, cols)
    for i, (c, loc) in enumerate((((1.0, 0.3, 0.7), (-6.0, -20.0, 4.0)), ((0.3, 0.8, 1.0), (6.0, -21.0, 4.0)), ((1.0, 0.85, 0.4), (0.0, -24.0, 3.5)))):
        L = bpy.data.lights.new(f"PT_L{i}", 'POINT'); L.energy = 0.0; L.color = c; L.shadow_soft_size = 1.0
        o = bpy.data.objects.new(f"PT_L{i}", L); C.objects.link(o); o.location = loc
    # invite cards piled on the porch (end) — hidden until keyed
    P = coll("INVITES")
    r = random.Random(5)
    for i in range(26):
        o = plane(P, f"PI_Card{i}", 0.2, 0.14, (-2.0 + r.uniform(-1.2, 1.2), -14.2 + r.uniform(-0.6, 0.5), 0.955 + i * 0.002),
                  cmat("invite.png"), rot=(0, 0, r.uniform(-60, 60)))


def party_hat(C, name):
    h = tri_cyl(C, name, 0.11, 0.3, (0, 900, -50), mat("#7a5cff", 0.5), n=14, r2=0.005)
    uvsphere(C, name + "_Pom", 0.035, (0, 0, 0.16), mat("#ffd24d", 0.5), seg=8, ring=5).parent = h
    return h


def cards(C, n=6):
    """small invite cards for hands (bone-parented by scenes)."""
    out = []
    for i in range(n):
        o = plane(C, f"IC_Card{i}", 0.16, 0.11, (0, 900, -50), cmat("invite.png"), rot=(90, 0, 0))
        out.append(o)
    return out


# ---------------------------------------------------------------- rain
def rain():
    C = coll("RAIN")
    root = empty(C, "RAIN_ROOT", (0, 0, 0))
    me = bpy.data.meshes.new("RAIN_Drops"); bm = bmesh.new(); r = random.Random(11)
    for i in range(1600):
        x, y, z = r.uniform(92, 108), r.uniform(88, 108), r.uniform(0.2, 20.2)
        a = bm.verts.new((x - 0.006, y, z)); b = bm.verts.new((x + 0.006, y, z)); c = bm.verts.new((x + 0.006, y, z + 0.42)); d = bm.verts.new((x - 0.006, y, z + 0.42))
        bm.faces.new((a, b, c, d))
    bm.to_mesh(me); bm.free()
    m = bpy.data.materials.new("RAIN_Mat"); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.75, 0.85, 1.0, 1); b.inputs["Emission Color"].default_value = (0.75, 0.85, 1.0, 1)
    b.inputs["Emission Strength"].default_value = 1.2; b.inputs["Alpha"].default_value = 0.45
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    me.materials.append(m)
    o = bpy.data.objects.new("RAIN_Drops", me); C.objects.link(o); o.parent = root
    o.visible_shadow = False
    return root


# ---------------------------------------------------------------- insert table
def insert_lists():
    C = coll("INSERT2")
    x, y, z = 700.0, 0.0, 1.0
    slab(C, "IL_Table", x - 2.0, x + 6.0, y - 2.0, y + 2.0, z - 0.06, z, tmat("wood", 0.6), 0.0)
    for i, (k, dx, dy, a) in enumerate((("pool", -0.38, 0.05, 9), ("pizza", 0.0, -0.03, -4), ("bday", 0.38, 0.06, -12))):
        plane(C, f"IL_{k}", 0.6, 0.82, (x + dx, y + dy, z + 0.002 + i * 0.002), cmat(f"list_{k}.png"), rot=(0, 0, a))
    nx = x + 3.0
    plane(C, "IL_New", 0.6, 0.82, (nx, y, z + 0.002), cmat("list_new.png"), rot=(0, 0, 0))
    # cross stroke over "Theo" (row 2): origin at the stroke's left end so scale-X draws it
    me = bpy.data.meshes.new("IL_Cross"); bm = bmesh.new(); w, h = 0.19, 0.05
    vs = [bm.verts.new(v) for v in ((0, -h / 2, 0), (w, -h / 2, 0), (w, h / 2, 0), (0, h / 2, 0))]
    f = bm.faces.new(vs); uv = bm.loops.layers.uv.new("UVMap")
    for l in f.loops: l[uv].uv = (l.vert.co.x / w, l.vert.co.y / h + 0.5)
    bm.to_mesh(me); bm.free(); me.materials.append(cmat("cross.png", alpha=True))
    cr = bpy.data.objects.new("IL_Cross", me); C.objects.link(cr)
    ypx = 215 + 2 * 78 + 42
    cr.location = (nx + (60 / 600 - 0.5) * 0.6, y + (0.5 - ypx / 820) * 0.82, z + 0.006)
    # pen in a hand (Max's): hand box + pen; origin at the pen tip
    hand = empty(C, "IL_Hand", (nx + 0.2, y - 0.1, z + 0.02))
    sk = mat(NARR_SKIN, 0.75)
    pen = empty(C, "IL_PenPiv", (0, 0, 0), hand); pen.rotation_euler = (math.radians(35), math.radians(-30), 0)
    ch(tri_cyl(C, "IL_PenBody", 0.009, 0.15, (0, 0, 0.085), mat("#1f2f7a", 0.4), n=8), pen)
    ch(tri_cyl(C, "IL_PenTip", 0.009, 0.014, (0, 0, 0.004), mat("#d8d8d8", 0.3, metal=0.6), n=8, r2=0.001), pen)
    ch(box(C, "IL_HandM", (0.09, 0.08, 0.07), (0, 0, 0.17), sk, 0.025), pen)
    ch(box(C, "IL_Sleeve", (0.1, 0.1, 0.22), (0.02, 0, 0.3), mat("#e2453a", 0.7), 0.03), pen)
    L = bpy.data.lights.new("IL_Key", 'AREA'); L.energy = 40; L.size = 2.0; L.color = (1.0, 0.88, 0.72)
    lo = bpy.data.objects.new("IL_Key", L); C.objects.link(lo); lo.location = (x + 1.5, y - 1.2, z + 2.2)
    lo.rotation_euler = (Vector((x + 1.5, y, z)) - Vector(lo.location)).to_track_quat('-Z', 'Y').to_euler()


# ---------------------------------------------------------------- build
def build_court_world():
    dusk_sky()
    power_lines()
    C = coll("COURTPROPS")
    for n in ("BALL", "BALL2"): ball(C, n)
    party_hat(C, "HAT_J")
    cards(C, 6)
    court_extras()
    party()
    rain()
    insert_lists()
    # this film doesn't use the power line (only its pigeon) or the two lawn trees that block the party tables
    for o in list(bpy.data.objects):
        if o.name.startswith(("WI_Pole", "WI_Arm", "WI_Wire", "WI_Bird")) or o.name in ("ST_Tree_7.0", "ST_Tree_-8.6"):
            for c in list(o.children_recursive): bpy.data.objects.remove(c, do_unlink=True)
            bpy.data.objects.remove(o, do_unlink=True)
