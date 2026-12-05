"""
world_paw.py: extra sets/props for "In this town, nobody makes WISHES" (the monkey paw short).
exec AFTER world_my.py, world_whistle.py, world_gremlin.py, world_court.py (helpers only).   build_paw_world()

Geography
  STREET (world_my)      NO WISHING road sign PW_Sign at (5.6, -27.75); mailman walks the near sidewalk (z 0.14)
  KITCHEN (world_my)     birthday cake on KI_Table at (103.0, 2.5, 0.76); NO WISHING sign + banner on the east wall
  JUNK SHOP  X=-160      facade on y=0 facing -Y (window x JX-4.2..JX-0.6, z 0.75..2.45; door x JX+0.6..JX+2.2);
                         sidewalk y -3..0 (z 0.14), road y -11..-3; interior y 0..8 with a ceiling at z 3.4;
                         window display top z 0.75 at y 0.15..1.1, cushion + paw PAW_W at (JX-2.4, 0.6);
                         counter x JX-1.6..JX+2.6, y 4.6..5.3, top z 1.06; old lady stands at (JX+0.5, 6.0) facing -Y
  BEDROOM (300, 100)     floor z 0, ceiling underside z 3.05, walls W (x 296) N (y 103.5) E (x 304) S (y 96, door x 301.4..302.4);
                         bunk bed x 296.15..297.35, y 98.0..100.2: lower mattress top 0.48, upper top 1.62;
                         whiteboard on E wall; school desks BD_Desk* (chairs north of desks, pupils face -Y; shown only for "school came to me")
  INSERT (700, 0, 1)     dark velvet backdrop + Max's hand holding PAW_I (the finger-curl close-ups)
Props: PAW_W / PAW_H (to Max's hand) / PAW_G (Grandma's) / PAW_I  -> each: <name>_ROOT, fingers <name>_F{i}a/_F{i}b pivots
       MK_ROOT monkey head (faces MK_Face_open/_wink/_shock), MK_ArmL stub arm, MK_Tail; CLOUD_ROOT (+ CL_Rain) mailman cloud;
       MAIL_Cap / MAIL_Bag; STAR streak; WAVE ring; POOF smoke; HAT_K party hat; BILL_0..2 dollar bills
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

PTEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/13_paw/tex/"
JX = -160.0


def pmat(fn, emit=0.0, alpha=False, rough=0.7):
    key = "PW_" + fn + str(emit) + str(alpha)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(PTEX + fn, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if alpha: L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    if emit: L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    try: m.surface_render_method = 'DITHERED'
    except Exception: pass
    return m


def alight(C, name, loc, size, energy, aim, col=(1.0, 0.85, 0.65)):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.size = size; L.color = col
    o = bpy.data.objects.new(name, L); C.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(aim) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o


def plight(C, name, loc, energy, col=(1.0, 0.75, 0.45), r=0.2):
    L = bpy.data.lights.new(name, 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    o = bpy.data.objects.new(name, L); C.objects.link(o); o.location = loc
    return o


# ---------------------------------------------------------------- the monkey paw
def paw(C, name, s=1.0):
    """root at the wrist; fingers point +Z, palm faces -Y. Curl = +X rotation of <name>_F{i}a / _F{i}b."""
    skin = mat("#4e301c", 0.92); dark = mat("#2e1c10", 0.95); nail = mat("#1a120b", 0.5)
    root = empty(C, name + "_ROOT", (0, 0, 0))
    def put(o, p): o.parent = p; return o
    # wrist: tapered, matted fur + a frayed tuft
    put(tri_cyl(C, name + "_Wrist", 0.034 * s, 0.07 * s, (0, 0, -0.035 * s), dark, n=10, r2=0.03 * s), root)
    for i in range(7):
        a = i / 7 * 2 * math.pi
        put(tri_cyl(C, f"{name}_Tuft{i}", 0.012 * s, 0.04 * s, (math.cos(a) * 0.028 * s, math.sin(a) * 0.028 * s, -0.08 * s), dark, n=5, r2=0.001,
                    rot=(180 + 20 * math.sin(a), 20 * math.cos(a), 0)), root)
    put(box(C, name + "_Palm", (0.085 * s, 0.038 * s, 0.09 * s), (0, 0, 0.045 * s), skin, 0.014 * s), root)
    put(uvsphere(C, name + "_Heel", 0.03 * s, (0, -0.012 * s, 0.02 * s), skin, seg=10, ring=6), root)
    # shrivelled thumb stub, curled in
    t = put(tri_cyl(C, name + "_Thumb", 0.011 * s, 0.045 * s, (0.05 * s, -0.012 * s, 0.035 * s), skin, n=8, r2=0.008 * s, rot=(25, 35, 0)), root)
    for i, x in enumerate((-0.027, 0.0, 0.027)):
        pa = put(empty(C, f"{name}_F{i}a", (x * s, 0, 0.09 * s)), root)
        L1, L2 = (0.05 + 0.006 * (i == 1)) * s, 0.042 * s
        put(tri_cyl(C, f"{name}_F{i}s1", 0.0115 * s, L1, (0, 0, L1 / 2), skin, n=8, r2=0.010 * s), pa)
        put(uvsphere(C, f"{name}_F{i}k1", 0.013 * s, (0, 0, 0), skin, seg=8, ring=5), pa)
        pb = put(empty(C, f"{name}_F{i}b", (0, 0, L1)), pa)
        put(uvsphere(C, f"{name}_F{i}k2", 0.011 * s, (0, 0, 0), skin, seg=8, ring=5), pb)
        put(tri_cyl(C, f"{name}_F{i}s2", 0.0098 * s, L2, (0, 0, L2 / 2), skin, n=8, r2=0.006 * s), pb)
        put(box(C, f"{name}_F{i}n", (0.014 * s, 0.006 * s, 0.02 * s), (0, 0.006 * s, L2 - 0.004 * s), nail, 0.003 * s), pb)
    return root


# ---------------------------------------------------------------- monkey (the old lady's true head)
def monkey(C):
    brown = mat("#6a3f22", 0.9); tan = mat("#deb68c", 0.8)
    root = empty(C, "MK_ROOT", (0, 0, 0))
    def put(o, p=root): o.parent = p; return o
    put(box(C, "MK_Head", (0.5, 0.46, 0.46), (0, 0, 0), brown, 0.12))
    for k, fn in (("open", "monkey_open.png"), ("wink", "monkey_wink.png"), ("shock", "monkey_shock.png")):
        put(plane(C, f"MK_Face_{k}", 0.44, 0.44, (0, -0.236, -0.01), pmat(fn, alpha=True, rough=0.8), rot=(90, 0, 0)))
    for sx in (-1, 1):
        e = put(tri_cyl(C, f"MK_Ear{sx}", 0.11, 0.05, (sx * 0.28, 0.0, 0.02), brown, n=16, rot=(0, 90, 0)))
        put(tri_cyl(C, f"MK_EarIn{sx}", 0.07, 0.052, (sx * 0.282, 0.0, 0.02), tan, n=16, rot=(0, 90, 0)))
    put(box(C, "MK_Tuft", (0.18, 0.12, 0.1), (0, 0.02, 0.24), brown, 0.05))
    # left "arm": thin hairy arm ending in a bare stump (no paw)
    arm = empty(C, "MK_ArmL", (0, 0, 0))
    ch(box(C, "MK_ArmSleeve", (0.3, 0.3, 0.26), (0, 0, -0.13), mat("#b06ab0", 0.8), 0.05), arm)
    ch(tri_cyl(C, "MK_ArmFur", 0.075, 0.32, (0, 0, -0.42), brown, n=12, r2=0.065), arm)
    ch(tri_cyl(C, "MK_Stump", 0.067, 0.02, (0, 0, -0.585), mat("#3a2414", 0.95), n=12), arm)
    # tail: chain of segments curling up
    tail = empty(C, "MK_Tail", (0, 0, 0)); p = tail; L = 0.16
    for i in range(7):
        q = ch(empty(C, f"MK_TailJ{i}", (0, 0, L if i else 0)), p); q.rotation_euler = (math.radians(-22 if i else -40), 0, 0)
        ch(tri_cyl(C, f"MK_TailS{i}", 0.04 - i * 0.003, L, (0, 0, L / 2), brown, n=10), q); p = q
    return root


# ---------------------------------------------------------------- sets
def junk_shop():
    C = coll("SET_Junk")
    X = JX
    slab(C, "JS_Ground", X - 40, X + 40, -40, 40, -0.2, 0.0, tmat("grass", 1.2), 0)
    slab(C, "JS_Walk", X - 40, X + 40, -3.0, 0.0, 0.0, 0.14, mat("#c9c5bb", 0.85), 0.02)
    slab(C, "JS_Road", X - 40, X + 40, -11.0, -3.0, -0.05, 0.02, tmat("asphalt", 2.0), 0)
    slab(C, "JS_Walk2", X - 40, X + 40, -12.6, -11.0, 0.0, 0.14, mat("#c9c5bb", 0.85), 0.02)
    for i in range(-5, 6):
        slab(C, f"JS_Dash{i}", X + i * 7 - 1.2, X + i * 7 + 1.2, -7.1, -6.9, 0.0, 0.025, mat("#f5e9a8"), 0)
    fac = mat("#2f4d3c", 0.75); trim = mat("#c9a150", 0.5); inner = tmat("greenpaper", 1.4)
    H, Z0 = 4.4, 0.14
    # front wall with a window hole and a door hole (built from slabs)
    slab(C, "JS_FL", X - 5.0, X - 4.2, -0.15, 0.15, Z0, H, fac, 0.02)
    slab(C, "JS_FWinB", X - 4.2, X - 0.6, -0.15, 0.15, Z0, 0.75, fac, 0.02)
    slab(C, "JS_FWinT", X - 4.2, X - 0.6, -0.15, 0.15, 2.45, H, fac, 0.02)
    slab(C, "JS_FMid", X - 0.6, X + 0.6, -0.15, 0.15, Z0, H, fac, 0.02)
    slab(C, "JS_FDoorT", X + 0.6, X + 2.2, -0.15, 0.15, 2.3, H, fac, 0.02)
    slab(C, "JS_FR", X + 2.2, X + 5.0, -0.15, 0.15, Z0, H, fac, 0.02)
    for nm, a in (("L", (X - 4.3, X - 4.2)), ("R", (X - 0.6, X - 0.5))):
        slab(C, f"JS_WinF{nm}", a[0], a[1], -0.2, 0.2, 0.75, 2.45, trim, 0.0)
    slab(C, "JS_WinFT", X - 4.3, X - 0.5, -0.2, 0.2, 2.35, 2.45, trim, 0.0)
    slab(C, "JS_WinFB", X - 4.3, X - 0.5, -0.22, 0.22, 0.7, 0.78, trim, 0.0)
    slab(C, "JS_WinMull", X - 2.45, X - 2.35, -0.17, -0.12, 0.78, 2.35, trim, 0.0)
    # door (open, swung inward) + bell
    d = slab(C, "JS_Door", X + 0.6, X + 0.68, 0.15, 1.65, Z0, 2.3, mat("#5a3a22", 0.7), 0.02)
    slab(C, "JS_DoorF", X + 0.5, X + 2.3, -0.2, 0.2, 2.3, 2.42, trim, 0.0)
    bell = empty(C, "JS_BellPiv", (X + 1.4, 0.32, 2.28))
    ch(tri_cyl(C, "JS_Bell", 0.07, 0.11, (0, 0, -0.1), mat("#d9a640", 0.25, metal=0.9), n=14, r2=0.03), bell)
    plane(C, "JS_Sign", 4.4, 0.94, (X - 1.0, -0.17, 3.45), pmat("shop_sign.png"), rot=(90, 0, 0))
    plane(C, "JS_Open", 0.5, 0.22, (X - 3.6, -0.13, 1.25), pmat("sign_closed.png", emit=0.3), rot=(90, 0, 0))
    slab(C, "JS_Awn", X - 4.6, X - 0.3, -0.95, -0.1, 2.72, 2.8, mat("#8e2d2d", 0.7), 0.02)
    # neighbours (plain facades) so it reads as a street
    for i, (x0, x1, c, h) in enumerate(((X - 16, X - 5.2, "#8c5a8f", 5.2), (X + 5.2, X + 15, "#c9894a", 4.0), (X - 27, X - 16.2, "#5f7fae", 4.6),
                                        (X + 15.2, X + 26, "#7a9a5a", 5.6))):
        slab(C, f"JS_N{i}", x0, x1, 0.0, 8.0, Z0, h, mat(c, 0.8), 0.03)
        for k in range(2):
            wx = x0 + (x1 - x0) * (0.3 + 0.4 * k)
            slab(C, f"JS_NW{i}{k}", wx - 0.8, wx + 0.8, -0.05, 0.02, 1.2, 2.6, mat("#bfe8ff", 0.1, emit=0.4), 0.0)
    for i, x in enumerate((X - 9, X + 9)):
        kit(C, f"JS_Lamp{i}", "lamp", (x, -2.7, 0.14), 0, KIT * 0.6)
    kit(C, "JS_Tree", "tree", (X + 20, -14.5, 0.0), 0, KIT)
    # interior
    slab(C, "JS_Floor", X - 5.0, X + 5.0, 0.15, 8.0, 0.0, 0.14, tmat("wood", 0.6), 0)
    slab(C, "JS_WallW", X - 5.15, X - 5.0, 0.0, 8.15, Z0, H, inner, 0)
    slab(C, "JS_WallE", X + 5.0, X + 5.15, 0.0, 8.15, Z0, H, inner, 0)
    slab(C, "JS_WallN", X - 5.15, X + 5.15, 8.0, 8.15, Z0, H, inner, 0)
    slab(C, "JS_Ceil", X - 5.15, X + 5.15, 0.0, 8.15, 3.4, 3.55, mat("#3a2a1e", 0.9), 0)
    slab(C, "JS_Roof", X - 5.2, X + 5.2, -0.2, 8.2, H, H + 0.1, mat("#2a2a2a", 0.9), 0)
    # window display (inside the glassless window)
    slab(C, "JS_Disp", X - 4.2, X - 0.6, 0.15, 1.15, Z0, 0.75, mat("#5a2a2a", 0.8), 0.02)
    slab(C, "JS_Cushion", X - 2.75, X - 2.05, 0.35, 0.85, 0.75, 0.86, mat("#8a1020", 0.55), 0.06)
    for i in range(4):
        tri_cyl(C, f"JS_Tassel{i}", 0.012, 0.07, (X - 2.75 + 0.7 * (i % 2), 0.35 + 0.5 * (i // 2), 0.84), mat("#d9a640", 0.4), n=6, r2=0.003)
    plane(C, "JS_Tag", 0.26, 0.16, (X - 1.72, 0.32, 0.82), pmat("tag.png", alpha=True), rot=(70, 0, 8))
    cl = tri_cyl(C, "JS_Clock", 0.22, 0.08, (X - 3.6, 0.7, 1.05), mat("#c9a150", 0.4, metal=0.6), n=24, rot=(80, 0, 0))
    tri_cyl(C, "JS_ClockF", 0.18, 0.082, (X - 3.6, 0.69, 1.05), mat("#f1ead6", 0.6), n=24, rot=(80, 0, 0))
    tri_cyl(C, "JS_Lamp", 0.05, 0.5, (X - 1.1, 0.7, 1.0), mat("#2e2e2e", 0.4, metal=0.6), n=10)
    tri_cyl(C, "JS_LampSh", 0.2, 0.22, (X - 1.1, 0.7, 1.32), mat("#7a2a4a", 0.7, emit=0.6), n=16, r2=0.1)
    uvsphere(C, "JS_Globe", 0.16, (X - 3.1, 0.95, 0.92), mat("#3e7fbf", 0.5))
    # cobweb corner (thin strands)
    for i in range(6):
        a = math.radians(i * 15)
        o = tri_cyl(C, f"JS_Web{i}", 0.003, 0.9, (X - 3.9 + 0.3 * math.cos(a), 0.2, 2.1 + 0.3 * math.sin(a)), mat("#e8e8e8", 0.5, emit=0.3), n=4, rot=(90, 0, -i * 15 - 30))
    # counter + till + junk shelves
    slab(C, "JS_Counter", X - 1.6, X + 2.6, 4.6, 5.3, Z0, 1.0, mat("#4a2e1c", 0.6), 0.03)
    slab(C, "JS_CounterTop", X - 1.65, X + 2.65, 4.55, 5.35, 1.0, 1.06, mat("#2a1a10", 0.35), 0.02)
    slab(C, "JS_Till", X - 1.45, X - 0.85, 4.75, 5.15, 1.06, 1.4, mat("#b08a3a", 0.3, metal=0.7), 0.03)
    cols = ["#7a3a2a", "#2a5a6a", "#8a7a2a", "#4a2a5a", "#2a6a3a", "#9a5a2a", "#5a5a5a"]
    rr = random.Random(7)
    for side, x0 in (("W", X - 4.95), ("E", X + 4.45)):
        slab(C, f"JS_Shelf{side}", x0, x0 + 0.5, 1.6, 7.8, Z0, 3.1, mat("#3a2616", 0.8), 0.02)
        for lvl, z in enumerate((0.55, 1.25, 1.95, 2.65)):
            slab(C, f"JS_Board{side}{lvl}", x0, x0 + 0.5, 1.6, 7.8, z - 0.04, z, mat("#2a1a10", 0.8), 0)
            y = 1.8
            while y < 7.6:
                k = rr.randint(0, 3); c = mat(cols[rr.randint(0, 6)], rr.uniform(0.3, 0.8), metal=0.5 if k == 2 else 0.0)
                xc = x0 + 0.25
                if k == 0: tri_cyl(C, f"JS_J{side}{lvl}{y:.1f}", 0.09, 0.26, (xc, y, z + 0.13), c, n=12)
                elif k == 1: box(C, f"JS_J{side}{lvl}{y:.1f}", (0.3, 0.22, 0.3), (xc, y, z + 0.15), c, 0.04)
                elif k == 2: uvsphere(C, f"JS_J{side}{lvl}{y:.1f}", 0.12, (xc, y, z + 0.12), c, seg=12, ring=8)
                else: tri_cyl(C, f"JS_J{side}{lvl}{y:.1f}", 0.06, 0.4, (xc, y, z + 0.2), c, n=10, r2=0.02)
                y += rr.uniform(0.35, 0.6)
    slab(C, "JS_Mask", X - 0.6, X + 0.2, 7.96, 8.0, 2.2, 3.0, mat("#d9a640", 0.5), 0.05)
    kit(C, "JS_Plant", "bush", (X + 3.6, 1.0, 0.14), 0, 0.3)
    # light: hanging bulbs + a window shaft
    for i, (x, y) in enumerate(((X - 2.4, 2.0), (X + 0.6, 5.8), (X - 2.6, 6.4))):
        tri_cyl(C, f"JS_Cord{i}", 0.01, 0.8, (x, y, 3.0), mat("#111111"), n=4)
        uvsphere(C, f"JS_Bulb{i}", 0.07, (x, y, 2.55), mat("#ffd9a0", 0.2, emit=12.0), seg=10, ring=6)
        plight(C, f"LT_JS{i}", (x, y, 2.4), 120)
    alight(C, "LT_JSFill", (X + 0.5, 2.5, 3.2), 5.0, 60, (X, 6.0, 0.8), (1.0, 0.78, 0.55))
    return C


def bedroom():
    C = coll("SET_Bed")
    X, Y = 300.0, 100.0
    slab(C, "BD_Floor", X - 4.0, X + 4.0, Y - 4.0, Y + 3.5, -0.1, 0.0, tmat("wood", 0.7), 0)
    wp = mat("#7aa6d8", 0.85)
    slab(C, "BD_WallW", X - 4.15, X - 4.0, Y - 4.15, Y + 3.65, 0.0, 3.2, wp, 0)
    slab(C, "BD_WallE", X + 4.0, X + 4.15, Y - 4.15, Y + 3.65, 0.0, 3.2, wp, 0)
    slab(C, "BD_WallN", X - 4.15, X + 4.15, Y + 3.5, Y + 3.65, 0.0, 3.2, wp, 0)
    slab(C, "BD_WallS1", X - 4.15, X + 1.4, Y - 4.15, Y - 4.0, 0.0, 3.2, wp, 0)
    slab(C, "BD_WallS2", X + 2.4, X + 4.15, Y - 4.15, Y - 4.0, 0.0, 3.2, wp, 0)
    slab(C, "BD_WallS3", X + 1.4, X + 2.4, Y - 4.15, Y - 4.0, 2.2, 3.2, wp, 0)
    slab(C, "BD_DoorLeaf", X + 1.4, X + 1.48, Y - 4.0, Y - 3.05, 0.0, 2.18, mat("#ffffff", 0.6), 0.02)
    slab(C, "BD_Ceil", X - 4.15, X + 4.15, Y - 4.15, Y + 3.65, 3.05, 3.2, mat("#f2f0ea", 0.9), 0)
    slab(C, "BD_Rug", X - 1.6, X + 1.4, Y - 1.8, Y + 1.2, 0.0, 0.012, mat("#e8a23a", 0.95), 0)
    # window on N wall (glow keyed by scenes for night), poster, desk
    slab(C, "BD_WinF", X + 0.2, X + 2.2, Y + 3.42, Y + 3.5, 1.0, 2.2, mat("#ffffff"), 0.02)
    slab(C, "BD_WinG", X + 0.3, X + 2.1, Y + 3.39, Y + 3.46, 1.1, 2.1, mat("#9ed4f5", 0.1, emit=0.8), 0)
    slab(C, "BD_Poster", X - 2.2, X - 1.2, Y + 3.44, Y + 3.5, 1.3, 2.3, mat("#e2453a", 0.7), 0.0)
    slab(C, "BD_PosterB", X - 2.05, X - 1.35, Y + 3.42, Y + 3.44, 1.55, 2.05, mat("#f5e05a", 0.7), 0.0)
    # bunk bed against the west wall
    wood = mat("#a8693a", 0.6)
    for x in (X - 3.85, X - 2.65):
        for y in (Y - 2.0, Y + 0.2):
            box(C, f"BD_Post{x}{y}", (0.09, 0.09, 2.05), (x, y, 1.025), wood, 0.01)
    for z, nm in ((0.3, "lo"), (1.45, "up")):
        slab(C, f"BD_Frame_{nm}", X - 3.85, X - 2.65, Y - 2.0, Y + 0.2, z, z + 0.08, wood, 0.01)
        slab(C, f"BD_Matt_{nm}", X - 3.82, X - 2.68, Y - 1.97, Y + 0.17, z + 0.08, z + 0.17, mat("#f4f4f4", 0.8), 0.04)
        slab(C, f"BD_Blank_{nm}", X - 3.83, X - 2.67, Y - 1.6, Y + 0.18, z + 0.17, z + 0.2, mat("#3f7fd0" if nm == "lo" else "#d04a7a", 0.8), 0.02)
        slab(C, f"BD_Pillow_{nm}", X - 3.7, X - 2.8, Y - 1.95, Y - 1.62, z + 0.17, z + 0.3, mat("#ffffff", 0.8), 0.05)
    slab(C, "BD_Rail", X - 2.7, X - 2.62, Y - 1.4, Y + 0.2, 1.62, 1.82, wood, 0.01)
    # desk + lamp on the east side
    slab(C, "BD_Desk", X + 2.6, X + 3.9, Y + 1.6, Y + 3.3, 0.72, 0.78, mat("#c98f55"), 0.02)
    for x in (X + 2.7, X + 3.8):
        for y in (Y + 1.7, Y + 3.2):
            box(C, f"BD_DLeg{x}{y}", (0.06, 0.06, 0.72), (x, y, 0.36), mat("#8a5a32"), 0.0)
    plane(C, "BD_Board", 2.4, 1.4, (X + 3.97, Y - 0.2, 1.65), pmat("whiteboard.png"), rot=(90, 0, -90))
    # school desks (hidden until "school came to me")
    for i, (x, y) in enumerate(((X - 1.2, Y - 1.8), (X + 0.4, Y - 1.8), (X - 0.4, Y - 0.2), (X + 1.2, Y - 0.2))):
        slab(C, f"BD_Desk{i}", x - 0.42, x + 0.42, y - 0.28, y + 0.28, 0.62, 0.68, mat("#d6b07a", 0.6), 0.02)
        box(C, f"BD_DeskL{i}", (0.06, 0.06, 0.62), (x, y, 0.31), mat("#777777", 0.4, metal=0.5), 0.0)
        slab(C, f"BD_Chair{i}", x - 0.22, x + 0.22, y + 0.42, y + 0.84, 0.4, 0.46, mat("#2f7fd0", 0.6), 0.02)
        box(C, f"BD_ChairL{i}", (0.05, 0.05, 0.4), (x, y + 0.63, 0.2), mat("#777777", 0.4, metal=0.5), 0.0)
    # hallway beyond the door
    slab(C, "BD_HallF", X + 0.4, X + 3.4, Y - 6.0, Y - 4.1, -0.1, 0.0, tmat("wood", 0.7), 0)
    slab(C, "BD_HallB", X + 0.4, X + 3.4, Y - 6.15, Y - 6.0, 0.0, 3.2, mat("#d9c9a8", 0.85), 0)
    slab(C, "BD_HallW", X + 0.25, X + 0.4, Y - 6.15, Y - 4.1, 0.0, 3.2, mat("#d9c9a8", 0.85), 0)
    slab(C, "BD_HallE", X + 3.4, X + 3.55, Y - 6.15, Y - 4.1, 0.0, 3.2, mat("#d9c9a8", 0.85), 0)
    slab(C, "BD_HallC", X + 0.25, X + 3.55, Y - 6.15, Y - 4.1, 3.05, 3.2, mat("#f2f0ea", 0.9), 0)
    plight(C, "LT_Hall", (X + 1.9, Y - 5.0, 2.6), 60, (1.0, 0.9, 0.75))
    alight(C, "LT_BedA", (X, Y - 0.5, 2.95), 4.0, 140, (X, Y - 0.5, 0.0))
    alight(C, "LT_BedB", (X + 2.5, Y - 3.4, 2.6), 2.0, 70, (X - 1.5, Y, 1.2))
    return C


def kitchen_party():
    C = coll("PARTY_K")
    x, y, z = 103.0, 2.5, 0.76
    tri_cyl(C, "PK_Plate", 0.3, 0.02, (x, y, z + 0.01), mat("#ffffff", 0.3), n=24)
    tri_cyl(C, "PK_Cake1", 0.24, 0.16, (x, y, z + 0.1), mat("#f7a8c8", 0.6), n=24)
    tri_cyl(C, "PK_Cake2", 0.17, 0.12, (x, y, z + 0.24), mat("#fff3f8", 0.6), n=24)
    for i in range(5):
        a = i / 5 * 2 * math.pi; cx, cy = x + 0.1 * math.cos(a), y + 0.1 * math.sin(a)
        tri_cyl(C, f"PK_Candle{i}", 0.012, 0.1, (cx, cy, z + 0.35), mat(["#4ab0f0", "#f0d040", "#70d070", "#f07070", "#c070f0"][i], 0.5), n=8)
        tri_cyl(C, f"PK_Flame{i}", 0.014, 0.04, (cx, cy, z + 0.42), mat("#ffb040", 0.3, emit=14.0), n=8, r2=0.002)
    plane(C, "PK_NoWish", 0.6, 0.77, (103.55, -2.11, 2.25), pmat("nowish_party.png"), rot=(90, 0, 180))
    plane(C, "PK_Banner", 1.8, 0.34, (101.5, -2.11, 2.46), pmat("banner.png"), rot=(90, 0, 180))
    # party hat
    h = tri_cyl(C, "HAT_K", 0.09, 0.26, (0, 0, 0.13), mat("#4ab0f0", 0.5), n=16, r2=0.005)
    ch(uvsphere(C, "HAT_K_Pom", 0.03, (0, 0, 0.13), mat("#f0d040", 0.5), seg=8, ring=5), h)
    return C


def street_extras():
    C = coll("PAW_STREET")
    box(C, "PW_SignPost", (0.08, 0.08, 2.2), (5.6, -27.75, 1.24), mat("#9a9a9a", 0.4, metal=0.6), 0.01)
    plane(C, "PW_Sign", 0.6, 0.76, (5.6, -27.80, 2.0), pmat("nowish_road.png"), rot=(90, 0, 0))
    plane(C, "PW_SignBack", 0.6, 0.76, (5.6, -27.70, 2.0), mat("#9a9a9a", 0.5), rot=(90, 0, 180))
    # shooting star: bright head + long fading tail (moved by scenes)
    s = empty(C, "STAR", (0, 900, -50))
    ch(uvsphere(C, "STAR_Head", 0.35, (0, 0, 0), mat("#fff6d0", 0.2, emit=40.0), seg=12, ring=8), s)
    t = ch(tri_cyl(C, "STAR_Tail", 0.01, 9.0, (-4.5, 0, 0), mat("#ffe9a0", 0.2, emit=12.0), n=10, r2=0.25, rot=(0, 90, 0)), s)
    return C


def mail_props():
    C = coll("PAW_MAIL")
    cap = empty(C, "MAIL_Cap", (0, 900, -50))
    ch(tri_cyl(C, "MAIL_CapTop", 0.27, 0.16, (0, 0, 0.08), mat("#2f4f9a", 0.6), n=20), cap)
    ch(box(C, "MAIL_Brim", (0.34, 0.22, 0.03), (0, -0.25, 0.0), mat("#1f2f6a", 0.6), 0.01), cap)
    bag = empty(C, "MAIL_Bag", (0, 900, -50))
    ch(box(C, "MAIL_BagB", (0.12, 0.42, 0.34), (0, 0, 0), mat("#2f4f9a", 0.7), 0.04), bag)
    ch(plane(C, "MAIL_BagF", 0.4, 0.26, (0.062, 0, 0.02), pmat("mailbag.png"), rot=(90, 0, 90)), bag)
    # personal raincloud + rain under it (rain mesh cycles inside CL_Cyc)
    cl = empty(C, "CLOUD_ROOT", (0, 900, -50)); grey = mat("#8c939e", 0.95)
    for i, (dx, dy, dz, r) in enumerate(((0, 0, 0, 0.32), (0.3, 0.05, -0.05, 0.24), (-0.32, -0.02, -0.04, 0.26), (0.12, 0.12, 0.14, 0.24),
                                         (-0.12, -0.1, 0.12, 0.22), (0.0, -0.2, -0.02, 0.2))):
        ch(uvsphere(C, f"CL_Puff{i}", r, (dx, dy, dz), grey, seg=14, ring=8), cl)
    cyc = ch(empty(C, "CL_Cyc", (0, 0, 0)), cl)
    me = bpy.data.meshes.new("CL_Rain"); bm = bmesh.new(); r = random.Random(5)
    for i in range(70):
        x, y, z = r.uniform(-0.38, 0.38), r.uniform(-0.3, 0.3), r.uniform(-1.5, 0.0)
        a = bm.verts.new((x - 0.004, y, z)); b = bm.verts.new((x + 0.004, y, z)); c = bm.verts.new((x + 0.004, y, z + 0.12)); d = bm.verts.new((x - 0.004, y, z + 0.12))
        bm.faces.new((a, b, c, d))
    bm.to_mesh(me); bm.free(); me.materials.append(mat("#a8c8ff", 0.2, emit=1.5))
    o = bpy.data.objects.new("CL_Rain", me); C.objects.link(o); o.parent = cyc; o.visible_shadow = False
    pud = tri_cyl(C, "MAIL_Puddle", 0.45, 0.01, (0, 900, -50), mat("#5f8fd0", 0.05), n=20)
    return C


def fx():
    C = coll("PAW_FX")
    # the "undo" wave: a big glowing ring
    w = empty(C, "WAVE", (0, 900, -50))
    m_ = bpy.data.materials.new("WAVE_Mat"); m_.use_nodes = True; b = m_.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (1, 0.9, 0.5, 1); b.inputs["Emission Color"].default_value = (1, 0.85, 0.4, 1)
    b.inputs["Emission Strength"].default_value = 18.0
    wt = tri_cyl(C, "WAVE_T", 1.0, 0.25, (0, 0, 0), m_, n=64, caps=False); wt.parent = w; wt.visible_shadow = False
    # smoke poof
    p = empty(C, "POOF", (0, 900, -50)); rr = random.Random(3); sm = mat("#d8d8d8", 0.95, emit=0.3)
    for i in range(10):
        ch(uvsphere(C, f"POOF{i}", rr.uniform(0.18, 0.32), (rr.uniform(-0.35, 0.35), rr.uniform(-0.3, 0.3), rr.uniform(-0.2, 0.5)), sm, seg=12, ring=8), p)
    # three dollar bills
    for i in range(3):
        plane(C, f"BILL_{i}", 0.26, 0.11, (0, 900, -50), mat("#6fae6a", 0.7), rot=(0, 0, 0))
    return C


def insert_paw():
    C = coll("INSERT_PAW")
    x, y, z = 700.0, 0.0, 1.0
    vel = mat("#1a0d14", 0.95)
    slab(C, "IP_Back", x - 3, x + 3, y + 1.6, y + 1.7, z - 2, z + 3, vel, 0)
    slab(C, "IP_Floor", x - 3, x + 3, y - 2, y + 1.7, z - 1.0, z - 0.95, vel, 0)
    hand = empty(C, "IP_Hand", (x, y, z))
    sk = mat("#f2c9a0", 0.75)
    ch(box(C, "IP_HandM", (0.26, 0.22, 0.2), (0, 0.0, -0.08), sk, 0.05), hand)
    ch(box(C, "IP_Sleeve", (0.3, 0.3, 0.55), (0, 0.02, -0.46), mat("#e2453a", 0.7), 0.04), hand)
    alight(C, "IP_Key", (x - 1.2, y - 1.6, z + 1.4), 1.2, 22, (x, y, z + 0.2), (1.0, 0.8, 0.6))
    alight(C, "IP_Rim", (x + 1.0, y + 1.2, z + 1.2), 0.8, 18, (x, y, z + 0.2), (0.6, 0.7, 1.0))
    return C


def build_paw_world():
    dusk_sky()
    # back to a bright day sky (dusk_sky made the ramp warm); set_night still works off these lights
    sc = bpy.context.scene; N = sc.world.node_tree.nodes
    ramp = next(n for n in N if n.type == 'VALTORGB')
    ramp.color_ramp.elements[0].color = (*hexc("#cfe6ff"), 1); ramp.color_ramp.elements[1].color = (*hexc("#2f7bff"), 1)
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[1].position = 1.0
    sun = bpy.data.objects["SUN"]; sun.data.energy = 4.2; sun.data.color = (1, 0.95, 0.88); sun.rotation_euler = (math.radians(38), 0, math.radians(-30))
    C = coll("PAWPROPS")
    for nm, s in (("PAW_W", 1.7), ("PAW_H", 1.5), ("PAW_G", 1.5), ("PAW_S", 1.5), ("PAW_I", 2.6)):
        paw(C, nm, s)
    bpy.data.objects["PAW_W_ROOT"].location = (JX - 2.4, 0.6, 0.86)
    bpy.data.objects["PAW_W_ROOT"].rotation_euler = (math.radians(-70), 0, math.radians(10))     # lying back on the cushion
    monkey(C)
    junk_shop(); bedroom(); kitchen_party(); street_extras(); mail_props(); fx()
    insert_paw()
    pi = bpy.data.objects["PAW_I_ROOT"]; pi.parent = bpy.data.objects["IP_Hand"]; pi.location = (0, 0.0, 0.0)
    # school yard fire truck out of the way
    ft = bpy.data.objects.get("FT_ROOT")
    if ft: ft.location = (0, 900, -80)
    for o in list(bpy.data.objects):
        if o.name.startswith(("WI_Pole", "WI_Arm", "WI_Wire", "WI_Bird")): bpy.data.objects.remove(o, do_unlink=True)
