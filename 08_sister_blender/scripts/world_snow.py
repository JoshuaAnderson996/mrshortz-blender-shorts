"""
world_snow.py: extra sets/props for "In this town, it SNOWS every Sunday" (the town is inside a snow globe).
exec AFTER world_my, world_whistle, world_gremlin, world_court, world_paw (helpers only).   build_snow_world()

Geography
  TOWN (world_my STREET)  lawn top z 0.29; the globe is centred GC=(0,-27,20) with glass radius GR=95
                          (glass top z 115 over (0,-27)); a snow disc fills the globe floor out to r 92.8.
  SNOW cover              SN_* slabs (keyed visible by scenes); FLAKES (moved per shot, child cycles downward)
  LADDER                  stack of 29 coloured ladders at LX=(3.5,-21.0) from z 0.33 to 114.3; rungs along X,
                          Max climbs on the -Y side facing +Y; glass right above the top
  CLOUDS / PIGEONS        CLOUD_0..5 at z 70-90, PIG_0..4 around z 45 near the ladder
  GIANT ROOM (scale x700) desk top z -80 under the globe; floor z -464; back wall y 1000 (calendar at x 520),
                          side wall x 1600; lamp on the desk at (-330, 60) whose bare bulb BULB_On/Off is "the sun"
  Living room (world_my) CLOCK on the north wall; kitchen table gets FISHBOWL
Props: SNOWMAN, JULY (banner), TRUCK (soup van), BOWL_S (soup bowl for a hand), SLED, HAMMER, GLUE, TEACUP,
       TONGUE (studs, for the giant brother's head), BIGFLAKES (inside the whole globe, for the shake)
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

STEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/14_snow/tex/"
GC = Vector((0.0, -27.0, 20.0)); GR = 95.0
LX = (3.5, -21.0)
LTOP = 114.3
DESK = -80.0; FLOOR = -464.0
BULB = (-330.0, 60.0, 195.0)


def smat(fn, emit=0.0, alpha=False, rough=0.7):
    key = "SN_" + fn + str(emit) + str(alpha)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(STEX + fn, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if alpha: L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit: L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m


def glass_mat():
    m = bpy.data.materials.get("SN_Glass")
    if m: return m
    m = bpy.data.materials.new("SN_Glass"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; N.clear()
    out = N.new("ShaderNodeOutputMaterial")
    tr = N.new("ShaderNodeBsdfTransparent"); tr.inputs["Color"].default_value = (0.93, 0.97, 1.0, 1)
    gl = N.new("ShaderNodeBsdfGlossy"); gl.inputs["Roughness"].default_value = 0.04
    gl.inputs["Color"].default_value = (0.9, 0.95, 1.0, 1)
    lw = N.new("ShaderNodeLayerWeight"); lw.inputs["Blend"].default_value = 0.35
    mr = N.new("ShaderNodeMapRange"); mr.inputs["To Min"].default_value = 0.06; mr.inputs["To Max"].default_value = 0.6
    L.new(lw.outputs["Facing"], mr.inputs["Value"])
    mx = N.new("ShaderNodeMixShader"); L.new(mr.outputs["Result"], mx.inputs[0])
    L.new(tr.outputs[0], mx.inputs[1]); L.new(gl.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], out.inputs["Surface"])
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m


def flake_mesh(name, n, box_xy, z0, z1, size, seed, period=None, sphere=None):
    """scattered octahedra. period=h -> every flake duplicated h higher (seamless downward cycle)."""
    r = random.Random(seed); bm = bmesh.new()
    pts = []
    while len(pts) < n:
        if sphere:
            c, R, zmin = sphere
            p = Vector((r.uniform(-R, R), r.uniform(-R, R), r.uniform(-R, R)))
            if p.length > R or c.z + p.z < zmin: continue
            pts.append(c + p)
        else:
            pts.append(Vector((r.uniform(-box_xy, box_xy), r.uniform(-box_xy, box_xy), r.uniform(z0, z1))))
    if period: pts = pts + [p + Vector((0, 0, period)) for p in pts]
    for p in pts:
        s = size * r.uniform(0.6, 1.3)
        vs = [bm.verts.new(p + Vector(d) * s) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        for a, b in ((0, 2), (2, 1), (1, 3), (3, 0)):
            bm.faces.new((vs[a], vs[b], vs[4])); bm.faces.new((vs[b], vs[a], vs[5]))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat("#ffffff", 0.4, emit=0.9))
    return me


# ---------------------------------------------------------------- snow
def snow():
    C = coll("SNOW")
    sm = mat("#f2f6ff", 0.55)
    slab(C, "SN_Ground", -70, 70, -80, 25, 0.0, 0.015, sm, 0)
    slab(C, "SN_Lawn", -40, 40, -27.0, -6.0, 0.29, 0.33, sm, 0.03)
    slab(C, "SN_PorchRoof", -5.35, 1.35, -15.25, -12.15, 3.1, 3.22, sm, 0.04)
    # globe floor: a snow disc out to the glass (always on)
    tri_cyl(C, "SN_Disc", 92.8, 0.29, (GC.x, GC.y, -0.155), sm, n=128)
    # falling snow, moved to each shot by the scenes; child cycles down 20 m
    f = empty(C, "FLAKES", (0, 900, -50))
    cyc = empty(C, "FLAKES_Cyc", (0, 0, 0), parent=f)
    o = bpy.data.objects.new("FLAKES_M", flake_mesh("FLAKES_M", 2600, 13.0, 0.0, 20.0, 0.026, 7, period=20.0))
    C.objects.link(o); o.parent = cyc; o.visible_shadow = False
    # big flakes filling the whole globe (only readable from the giant room)
    b = empty(C, "BIGFLAKES", tuple(GC))
    o = bpy.data.objects.new("BIGFLAKES_M", flake_mesh("BIGFLAKES_M", 1500, 0, 0, 0, 1.1, 11, sphere=(Vector((0, 0, 0)), 86.0, -18.0)))
    C.objects.link(o); o.parent = b; o.visible_shadow = False
    return C


# ---------------------------------------------------------------- street gags
def snowman(C):
    root = empty(C, "SNOWMAN", (11.6, -23.0, 0.33))
    w = mat("#f7f9ff", 0.6); coal = mat("#1a1a1a", 0.5)
    for i, (r, z) in enumerate(((0.48, 0.42), (0.35, 1.08), (0.25, 1.55))):
        ch(uvsphere(C, f"SM_Ball{i}", r, (0, 0, z), w, seg=24, ring=14), root)
    # swim shorts (red with a white stripe) round the bottom ball's waist
    ch(tri_cyl(C, "SM_Shorts", 0.44, 0.3, (0, 0, 0.72), mat("#e2453a", 0.6), n=28, r2=0.36), root)
    ch(tri_cyl(C, "SM_Stripe", 0.452, 0.05, (0, 0, 0.66), mat("#ffffff", 0.6), n=28, r2=0.44), root)
    # face (front = -Y)
    for x in (-0.09, 0.09):
        ch(uvsphere(C, f"SM_Eye{x}", 0.03, (x, -0.22, 1.62), coal, seg=8, ring=6), root)
    ch(tri_cyl(C, "SM_Nose", 0.04, 0.22, (0, -0.33, 1.54), mat("#f08a24", 0.5), n=10, r2=0.003, rot=(90, 0, 0)), root)
    for i in range(5):
        a = math.radians(-150 + i * 30)
        ch(uvsphere(C, f"SM_Mouth{i}", 0.02, (0.11 * math.sin(math.radians(-40 + i * 20)), -0.235, 1.46 + 0.02 * abs(i - 2) * 0.5), coal, seg=6, ring=4), root)
    # sunglasses
    sg = mat("#111318", 0.15, metal=0.4)
    for x in (-0.09, 0.09):
        ch(box(C, f"SM_Lens{x}", (0.13, 0.02, 0.08), (x, -0.245, 1.625), sg, 0.02), root)
    ch(box(C, "SM_Bridge", (0.32, 0.015, 0.02), (0, -0.245, 1.66), sg, 0.0), root)
    # stick arms, one waving
    st = mat("#6b4523", 0.8)
    ch(tri_cyl(C, "SM_ArmL", 0.018, 0.6, (-0.52, 0, 1.2), st, n=6, rot=(0, -60, 0)), root)
    ch(tri_cyl(C, "SM_ArmR", 0.018, 0.6, (0.5, 0, 1.3), st, n=6, rot=(0, 40, 0)), root)
    # beach umbrella
    ch(tri_cyl(C, "SM_UmPole", 0.025, 2.4, (0.75, 0.35, 1.2), mat("#eeeeee", 0.4), n=8), root)
    ch(tri_cyl(C, "SM_Um", 1.05, 0.38, (0.75, 0.35, 2.35), mat("#e2453a", 0.6), n=24, r2=0.02), root)
    ch(tri_cyl(C, "SM_UmBand", 0.75, 0.1, (0.75, 0.35, 2.3), mat("#ffffff", 0.6), n=24, r2=0.55), root)
    ch(slab(C, "SM_Towel", -0.2, 1.2, -0.75, -0.25, 0.0, 0.02, mat("#3aa0e0", 0.8), 0.0), root)
    return root


def july(C):
    root = empty(C, "JULY", (4.6, -26.4, 0.33))
    pm = mat("#8a5a2a", 0.7)
    for x in (-1.75, 1.75):
        ch(tri_cyl(C, f"JU_Post{x}", 0.05, 2.6, (x, 0, 1.3), pm, n=8), root)
    ch(plane(C, "JU_Banner", 3.3, 0.75, (0, -0.02, 2.1), smat("july.png")), root)
    ch(slab(C, "JU_Snow", -1.75, 1.75, -0.08, 0.06, 2.47, 2.6, mat("#f2f6ff", 0.55), 0.05), root)
    return root


def truck(C):
    """soup van along X on the road, serving window on its +Y (sidewalk) side; vendor stands inside at (x0+0.9, y0+0.35)"""
    x0, y0 = -9.0, -31.2
    root = empty(C, "TRUCK", (x0, y0, 0.02))
    body = mat("#f7f3ea", 0.5); trim = mat("#f08ab0", 0.5); dark = mat("#2a3038", 0.3)
    L, Wd, H = 5.2, 2.3, 2.5           # cargo box x -2.6..2.6 (local), y -1.15..1.15, z 0.5..3.0
    def s(n, a, b, c, d, e, f_, m, bv=0.03): return ch(slab(C, n, a, b, c, d, e, f_, m, bv), root)
    s("TR_Floor", -2.6, 2.6, -1.15, 1.15, 0.45, 0.6, body)
    s("TR_Roof", -2.6, 2.6, -1.15, 1.15, 2.9, 3.05, body)
    s("TR_Back", -2.6, -2.45, -1.15, 1.15, 0.6, 2.9, body)
    s("TR_Front", 2.45, 2.6, -1.15, 1.15, 0.6, 2.9, body)
    s("TR_SideS", -2.6, 2.6, -1.15, -1.0, 0.6, 2.9, body)
    # +Y side with the serving window x -1.2..1.3, z 1.35..2.35
    s("TR_SideN_L", -2.6, -1.2, 1.0, 1.15, 0.6, 2.9, body)
    s("TR_SideN_R", 1.3, 2.6, 1.0, 1.15, 0.6, 2.9, body)
    s("TR_SideN_B", -1.2, 1.3, 1.0, 1.15, 0.6, 1.35, body)
    s("TR_SideN_T", -1.2, 1.3, 1.0, 1.15, 2.35, 2.9, body)
    s("TR_Counter", -1.25, 1.35, 1.05, 1.4, 1.3, 1.38, mat("#c8ccd2", 0.3, metal=0.5))
    s("TR_Stripe", -2.62, 2.62, -1.17, 1.17, 0.75, 0.95, trim, 0.0)
    s("TR_Awning", -1.4, 1.5, 1.15, 1.75, 2.5, 2.56, trim, 0.0)
    # cab
    s("TR_Cab", 2.6, 4.2, -1.1, 1.1, 0.45, 2.2, body)
    s("TR_Wind", 3.6, 4.22, -0.95, 0.95, 1.45, 2.1, dark, 0.0)
    s("TR_SideWinN", 2.8, 3.9, 1.08, 1.12, 1.4, 2.05, dark, 0.0)
    for i, (x, y) in enumerate(((-1.6, -1.1), (-1.6, 1.1), (3.3, -1.1), (3.3, 1.1))):
        ch(tri_cyl(C, f"TR_Wheel{i}", 0.42, 0.28, (x, y, 0.42), mat("#1b1b1b", 0.8), n=20, rot=(90, 0, 0)), root)
    # SOUP sign above the window + a giant bowl on the roof with steam
    ch(plane(C, "TR_Sign", 2.4, 1.0, (0.05, 1.18, 3.55), smat("soup.png"), rot=(90, 0, 180)), root)
    s("TR_SignBack", -1.15, 1.25, 1.05, 1.15, 3.05, 4.05, body)
    bw = ch(uvsphere(C, "TR_Bowl", 0.9, (0, 0, 3.15), mat("#e2453a", 0.4), seg=24, ring=12), root); bw.scale = (1, 1, 0.55)
    ch(tri_cyl(C, "TR_SoupTop", 0.86, 0.04, (0, 0, 3.6), mat("#f0a040", 0.35), n=24), root)
    stm = mat("#ffffff", 0.9, emit=0.6)
    for i, (dx, dz, r) in enumerate(((-0.3, 4.0, 0.22), (0.1, 4.35, 0.28), (-0.05, 4.8, 0.32), (0.25, 5.2, 0.26))):
        o = ch(uvsphere(C, f"TR_Steam{i}", r, (dx, 0, dz), stm, seg=12, ring=8), root); o.visible_shadow = False
    return root


def soup_bowl(C):
    root = empty(C, "BOWL_S", (0, 900, -50))
    b = ch(uvsphere(C, "BS_Bowl", 0.12, (0, 0, 0), mat("#4ab0f0", 0.4), seg=16, ring=8), root); b.scale = (1, 1, 0.6)
    ch(tri_cyl(C, "BS_Soup", 0.112, 0.01, (0, 0, 0.05), mat("#f0a040", 0.35), n=16), root)
    st = mat("#ffffff", 0.9, emit=0.5)
    for i, (dz, r) in enumerate(((0.14, 0.04), (0.24, 0.05))):
        o = ch(uvsphere(C, f"BS_Steam{i}", r, (0, 0, dz), st, seg=8, ring=6), root); o.visible_shadow = False
    return root


def sled(C):
    root = empty(C, "SLED", (0, 900, -50))      # local: long axis X, top of deck z 0.22
    wd = mat("#b5482f", 0.6); rn = mat("#c8ccd2", 0.3, metal=0.6)
    ch(slab(C, "SL_Deck", -0.75, 0.75, -0.28, 0.28, 0.17, 0.22, wd, 0.02), root)
    for y in (-0.24, 0.24):
        ch(slab(C, f"SL_Run{y}", -0.85, 0.75, y - 0.025, y + 0.025, 0.0, 0.04, rn, 0.01), root)
        ch(tri_cyl(C, f"SL_Curl{y}", 0.1, 0.05, (0.8, y, 0.11), rn, n=12, rot=(90, 0, 0), caps=False), root)
        for x in (-0.5, 0.0, 0.5):
            ch(slab(C, f"SL_Leg{y}{x}", x - 0.03, x + 0.03, y - 0.02, y + 0.02, 0.04, 0.17, rn, 0.0), root)
    return root


def hammer(C):
    root = empty(C, "HAMMER", (0, 900, -50))     # handle along +Z from the grip
    ch(tri_cyl(C, "HM_Handle", 0.022, 0.38, (0, 0, 0.14), mat("#c8914f", 0.6), n=10), root)
    ch(box(C, "HM_Head", (0.2, 0.05, 0.06), (0.02, 0, 0.34), mat("#555a60", 0.3, metal=0.8), 0.01), root)
    return root


def fishbowl(C):
    x, y, z = 103.0, 2.5, 0.76
    root = empty(C, "FISHBOWL", (x, y, z))
    g = uvsphere(C, "FB_Glass", 0.22, (0, 0, 0.2), glass_mat(), seg=32, ring=16); ch(g, root); g.visible_shadow = False
    wm = bpy.data.materials.new("FB_Water"); wm.use_nodes = True; b = wm.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.45, 0.75, 1.0, 1); b.inputs["Alpha"].default_value = 0.35; b.inputs["Roughness"].default_value = 0.05
    try: wm.surface_render_method = 'DITHERED'
    except Exception: pass
    w = uvsphere(C, "FB_Water", 0.2, (0, 0, 0.19), wm, seg=28, ring=14); ch(w, root); w.scale = (1, 1, 0.85); w.visible_shadow = False
    ch(tri_cyl(C, "FB_Gravel", 0.13, 0.03, (0, 0, 0.04), mat("#e8b060", 0.9), n=16), root)
    fish = empty(C, "FB_Fish", (0, 0, 0.2), parent=root)
    o = ch(uvsphere(C, "FB_FishB", 0.05, (0, -0.08, 0), mat("#ff8a1a", 0.4), seg=12, ring=8), fish); o.scale = (1.5, 0.7, 1.0)
    ch(tri_cyl(C, "FB_FishT", 0.04, 0.05, (-0.09, -0.08, 0), mat("#ff8a1a", 0.4), n=3, r2=0.0, rot=(0, -90, 0)), fish)
    ch(uvsphere(C, "FB_FishE", 0.01, (0.05, -0.115, 0.015), mat("#111111", 0.3), seg=6, ring=4), fish)
    # the glue ring round its foot
    ch(tri_cyl(C, "FB_Glue", 0.17, 0.012, (0, 0, 0.006), mat("#ffffff", 0.2), n=24), root)
    # glue bottle for a hand
    gb = empty(C, "GLUE", (0, 900, -50))
    ch(tri_cyl(C, "GL_Body", 0.04, 0.16, (0, 0, 0.0), mat("#ffffff", 0.4), n=12), gb)
    ch(tri_cyl(C, "GL_Cap", 0.025, 0.07, (0, 0, 0.115), mat("#f08a24", 0.4), n=10, r2=0.004), gb)
    return root


def teacup(C):
    root = empty(C, "TEACUP", (0, 900, -50))
    ch(tri_cyl(C, "TC_Saucer", 0.08, 0.012, (0, 0, -0.05), mat("#ffffff", 0.3), n=20), root)
    ch(tri_cyl(C, "TC_Cup", 0.045, 0.07, (0, 0, -0.01), mat("#ffffff", 0.3), n=16, r2=0.055), root)
    ch(tri_cyl(C, "TC_Tea", 0.05, 0.005, (0, 0, 0.022), mat("#8a4a1c", 0.2), n=16), root)
    return root


def clock(C):
    root = empty(C, "CLOCK", (293.2, 2.98, 2.35))
    ch(tri_cyl(C, "CK_Rim", 0.36, 0.06, (0, 0.0, 0), mat("#c8914f", 0.5), n=32, rot=(90, 0, 0)), root)
    ch(plane(C, "CK_Face", 0.62, 0.62, (0, -0.035, 0), smat("clock.png", alpha=True)), root)
    blk = mat("#1a1a1a", 0.4)
    h = empty(C, "CLOCK_H", (0, -0.05, 0), parent=root); ch(box(C, "CK_HandH", (0.03, 0.01, 0.17), (0, 0, 0.075), blk, 0.0), h)
    m = empty(C, "CLOCK_M", (0, -0.055, 0), parent=root); ch(box(C, "CK_HandM", (0.02, 0.01, 0.25), (0, 0, 0.11), blk, 0.0), m)
    ch(uvsphere(C, "CK_Pin", 0.02, (0, -0.06, 0), blk, seg=8, ring=6), root)
    return root


# ---------------------------------------------------------------- the climb
def ladder(C):
    root = empty(C, "LADDER", (LX[0], LX[1], 0.33))
    cols = ["#c8ccd2", "#c8914f", "#d8463a", "#f2c230", "#3aa0e0", "#5cb85c", "#a8a8b0", "#e0874a"]
    n = 29; h = (LTOP - 0.33) / n; r = random.Random(4)
    for i in range(n):
        me = bpy.data.meshes.new(f"LD_{i}"); bm = bmesh.new()
        def cube(cx, cy, cz, sx, sy, sz):
            res = bmesh.ops.create_cube(bm, size=1.0)
            for v in res["verts"]: v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
        z0 = i * h - 0.15; z1 = (i + 1) * h + 0.1; w = 0.29 + r.uniform(-0.03, 0.03)
        for sgn in (-1, 1):
            cube(sgn * w, 0, (z0 + z1) / 2, 0.06, 0.07, z1 - z0)
        k = 0; z = z0 + 0.25
        while z < z1 - 0.1:
            cube(0, 0, z, 2 * w, 0.045, 0.04); z += 0.32; k += 1
        bm.to_mesh(me); bm.free()
        me.materials.append(mat(cols[i % len(cols)], 0.45, metal=0.5 if cols[i % len(cols)] in ("#c8ccd2", "#a8a8b0") else 0.0))
        o = bpy.data.objects.new(f"LD_{i}", me); C.objects.link(o); o.parent = root
        o.location = (r.uniform(-0.05, 0.05), 0, 0.0)
    return root


def clouds(C):
    cm = mat("#ffffff", 0.9, emit=0.25); r = random.Random(9)
    spots = [(-6, -14, 82), (10, -30, 78), (-14, -34, 88), (18, -12, 72), (4, -16, 84), (-22, -20, 74)]
    for i, (x, y, z) in enumerate(spots):
        root = empty(C, f"CLOUD_{i}", (x, y, z))
        for j in range(7):
            o = ch(uvsphere(C, f"CLD_{i}_{j}", r.uniform(1.6, 3.0), (r.uniform(-3.5, 3.5), r.uniform(-2.0, 2.0), r.uniform(-0.8, 1.2)), cm, seg=16, ring=10), root)
            o.visible_shadow = False


def pigeons(C):
    for i in range(5):
        p = kit(C, f"PIG_{i}", "pigeon", (0, 900, -50), 0, 0.22)


# ---------------------------------------------------------------- the globe
def globe(C):
    g = uvsphere(C, "GLOBE_Glass", GR, tuple(GC), glass_mat(), seg=128, ring=64); g.visible_shadow = False
    wood = mat("#6a3a22", 0.45); gold = mat("#e0b040", 0.3, metal=0.9)
    tri_cyl(C, "GLOBE_Base", 96.0, 74.5, (GC.x, GC.y, -0.35 - 37.25), wood, n=128)
    tri_cyl(C, "GLOBE_Trim", 96.6, 5.0, (GC.x, GC.y, -12.0), gold, n=128)
    tri_cyl(C, "GLOBE_Foot", 104.0, 5.0, (GC.x, GC.y, DESK + 2.5), wood, n=128)
    # the giant thumbprint: a cap of the sphere just inside the glass, UVs projected from above
    me = bpy.data.meshes.new("THUMB"); bm = bmesh.new(); S = 30.0; n = 24
    uv = bm.loops.layers.uv.new("UVMap"); grid = {}
    for i in range(n + 1):
        for j in range(n + 1):
            x = -S + 2 * S * i / n; y = -S + 2 * S * j / n
            z = math.sqrt((GR - 0.4) ** 2 - x * x - y * y)
            grid[i, j] = bm.verts.new((x, y, z))
    for i in range(n):
        for j in range(n):
            f = bm.faces.new((grid[i, j], grid[i, j + 1], grid[i + 1, j + 1], grid[i + 1, j]))   # normal points down (inside)
            for l in f.loops: l[uv].uv = (l.vert.co.x / (2 * S) + 0.5, l.vert.co.y / (2 * S) + 0.5)
    bm.to_mesh(me); bm.free()
    t = bpy.data.objects.new("THUMB", me); C.objects.link(t); t.location = tuple(GC); t.rotation_euler = (0, 0, math.radians(20))
    me.materials.append(smat("thumb.png", alpha=True, rough=0.3)); t.visible_shadow = False
    return g


def giant_room(C):
    wood = tmat("wood", 420.0); wall = mat("#f4c8d8", 0.85); wall2 = mat("#cfe0f4", 0.85)
    slab(C, "GR_Floor", -3000, 3000, -3500, 1000, FLOOR - 10, FLOOR, wood, 0)
    slab(C, "GR_WallN", -3000, 3000, 1000, 1030, FLOOR, 1600, wall, 0)
    slab(C, "GR_WallE", 1600, 1630, -3500, 1000, FLOOR, 1600, wall2, 0)
    slab(C, "GR_Skirt", -3000, 1600, 990, 1000, FLOOR, FLOOR + 60, mat("#ffffff", 0.6), 0)
    # desk under the globe
    dk = mat("#f2f0ea", 0.5)
    slab(C, "GR_Desk", -460, 460, -280, 110, DESK - 22, DESK, dk, 4)
    for x in (-430, 430):
        for y in (-250, 80):
            slab(C, f"GR_DeskLeg{x}{y}", x - 18, x + 18, y - 18, y + 18, FLOOR, DESK - 22, dk, 3)
    slab(C, "GR_Drawer", -440, -150, -282, -270, DESK - 120, DESK - 22, mat("#f08ab0", 0.5), 3)
    # lamp: base + pole + cap; the bulb is the town's "sun"
    lm = mat("#3aa0e0", 0.4)
    tri_cyl(C, "GR_LampBase", 60, 14, (BULB[0], BULB[1], DESK + 7), lm, n=32)
    tri_cyl(C, "GR_LampPole", 7, BULB[2] - DESK - 30, (BULB[0], BULB[1], (BULB[2] + DESK) / 2 - 15), mat("#c8ccd2", 0.3, metal=0.7), n=12)
    tri_cyl(C, "GR_LampCap", 16, 14, (BULB[0], BULB[1], BULB[2] + 26), lm, n=24, r2=10)
    uvsphere(C, "BULB_On", 22, BULB, mat("#fff2c0", 0.3, emit=30.0), seg=24, ring=14).visible_shadow = False
    uvsphere(C, "BULB_Off", 22, BULB, mat("#d8d4c8", 0.2), seg=24, ring=14).visible_shadow = False
    # calendar on the back wall
    plane(C, "GR_Calendar", 330, 412, (560, 999, 300), smat("calendar.png", rough=0.8), rot=(90, 0, 0))
    slab(C, "GR_Pin", 545, 575, 990, 999, 495, 525, mat("#e2453a", 0.4), 3)
    # bed against the east wall
    slab(C, "GR_Bed", 950, 1600, -300, 900, FLOOR, FLOOR + 300, mat("#8a6ad0", 0.8), 25)
    slab(C, "GR_Pillow", 1250, 1560, 600, 880, FLOOR + 300, FLOOR + 380, mat("#ffffff", 0.8), 30)
    # shelf with the OTHER snow globes (one cracked + dusty)
    slab(C, "GR_Shelf", -1300, -500, 880, 1000, 180, 205, dk, 3)
    for i, (x, col) in enumerate(((-1150, "#5a4030"), (-800, "#2f5fa0"))):
        tri_cyl(C, f"GR_OldBase{i}", 70, 50, (x, 940, 230), mat(col, 0.5), n=48)
        s = uvsphere(C, f"GR_OldGlass{i}", 72, (x, 940, 310), glass_mat(), seg=48, ring=24); s.visible_shadow = False
        tri_cyl(C, f"GR_OldSnow{i}", 66, 8, (x, 940, 262), mat("#f2f6ff", 0.55), n=48)
        kit(C, f"GR_OldHouse{i}", "house_red" if i else "house_grn", (x, 940, 266), 30 * i, 3.0)
    # a big window on the back wall (bright, cold daylight)
    slab(C, "GR_WinFrame", -2600, -1600, 995, 1002, 120, 1150, mat("#ffffff", 0.6), 8)
    slab(C, "GR_WinGlass", -2560, -1640, 994, 996, 160, 1110, mat("#cfe6ff", 0.2, emit=1.6), 0)


def tongue(C):
    root = empty(C, "TONGUE", (0, 900, -50))      # studs; extends along -Y (forward) from its root
    o = ch(box(C, "TG_M", (0.5, 0.78, 0.13), (0, -0.39, 0), mat("#f06a8a", 0.25), 0.06), root)
    o.modifiers.new("sub", 'SUBSURF').levels = 2
    return root


def build_snow_world():
    C = coll("SNOWPROPS")
    snow()
    snowman(C); july(C); truck(C); soup_bowl(C); sled(C); hammer(C); fishbowl(C); teacup(C); clock(C); tongue(C)
    CL = coll("CLIMB"); ladder(CL); clouds(CL); pigeons(CL)
    G = coll("GLOBE"); globe(G)
    GRM = coll("GIANT_ROOM"); giant_room(GRM)
