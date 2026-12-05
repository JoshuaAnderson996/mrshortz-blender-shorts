"""
world_xmas.py: extra sets/props for "In this town, everyone FORGETS Christmas every night... except me".
exec AFTER world_my, world_whistle, world_gremlin, world_court, world_paw, world_snow (helpers only).   build_xmas_world()

Living room (world_my SET_Living, x 285.8-295, y -11..3, open to the east)
   TREE at (287.6, 1.65) in the NW corner (lights + ornaments + star); presents PR_0..3 east of it with gift tags;
   BIGBOX (hollow, Max fits inside) + BIGBOX_LID + BOW at BB_AT; FIREPLACE on the south wall at x 291.5 (opening
   x 290.9-292.1, z 0.12-1.25, hearth front y -10.35), stockings DAD / MOM / GRAN, FIRE (keyed on in the mornings).
   Family photos (rendered by 15_xmas/photo_xmas.py, no Max) replace LV_Pic0..2. CLOCK (world_snow) gets CLOCK_S.
Kitchen  TURKEY (golden) / TURKEY_B (burnt + smoke) / PILLOW_T (on a platter) / FEATHERS ; KNIFE for a hand
Bedroom  BD_Board becomes Max's tally board.
Street   LIGHTS_* bulb strings on every house front; FLAKES_STILL (the frozen copy of the falling snow); SNOWBALL
Santa    = Coach recoloured (red coat + trousers), SANTA_HAT / BEARD / BELT attached by the scenes.
Hand props: SOCKS, PRESENT_S (+ PRESENT_LID), MARKER, BOW_HEAD
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

XTEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/15_xmas/tex/"
TREE_AT = (287.6, -9.6)
BB_AT = (289.5, -9.35)          # big present (centre of its floor)
BB_W, BB_H = 1.0, 0.95
FP_X = 291.5


def xmat(fn, emit=0.0, rough=0.7):
    key = "XM_" + fn + str(emit)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(XTEX + fn, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit: L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def xemit(name, col, strength=4.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*col, 1)
    b.inputs["Emission Color"].default_value = (*col, 1); b.inputs["Emission Strength"].default_value = strength
    return m


def bulbs_mesh(name, pts, r, seed=0):
    """many tiny octahedra (cheap bulbs) in one mesh; material index cycles through 4 colours"""
    bm = bmesh.new()
    for i, p in enumerate(pts):
        p = Vector(p)
        vs = [bm.verts.new(p + Vector(d) * r) for d in ((1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1))]
        fs = []
        for a, b in ((0, 2), (2, 1), (1, 3), (3, 0)):
            fs.append(bm.faces.new((vs[a], vs[b], vs[4]))); fs.append(bm.faces.new((vs[b], vs[a], vs[5])))
        for f in fs: f.material_index = i % 4
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for c in ((1.0, 0.15, 0.1), (0.15, 1.0, 0.25), (1.0, 0.75, 0.15), (0.2, 0.45, 1.0)):
        me.materials.append(xemit(f"XM_Bulb{c}", c, 6.0))
    return me


# ---------------------------------------------------------------- living room
def tree(C):
    x, y = TREE_AT
    root = empty(C, "TREE", (x, y, 0.0))
    g1, g2 = mat("#1f7a3a", 0.8), mat("#2a8f46", 0.8)
    ch(tri_cyl(C, "XT_Pot", 0.32, 0.36, (0, 0, 0.18), mat("#b8362e", 0.6), n=20, r2=0.38), root)
    ch(tri_cyl(C, "XT_Trunk", 0.1, 0.3, (0, 0, 0.45), mat("#6b4423"), n=10), root)
    tiers = ((0.95, 0.95, 0.95), (0.76, 0.85, 1.55), (0.55, 0.7, 2.05), (0.34, 0.55, 2.45))     # (radius, height, centre z)
    r = random.Random(3); orn, lights = [], []
    for i, (rb, h, zc) in enumerate(tiers):
        ch(tri_cyl(C, f"XT_Tier{i}", rb, h, (0, 0, zc), g1 if i % 2 == 0 else g2, n=28, r2=0.0), root)
        for k in range(int(26 * rb)):
            u = r.uniform(0.08, 0.75); a = r.uniform(0, 2 * math.pi); rr = rb * (1 - u) + 0.03
            p = (rr * math.cos(a), rr * math.sin(a), zc - h / 2 + u * h)
            (orn if k % 3 == 0 else lights).append(p)
    cols = [mat("#e02020", 0.25, metal=0.4), mat("#f2c230", 0.25, metal=0.6), mat("#3a7fe0", 0.25, metal=0.4), mat("#f4f4f4", 0.25, metal=0.3)]
    for i, p in enumerate(orn):
        ch(uvsphere(C, f"XT_Orn{i}", 0.065, p, cols[i % 4], seg=10, ring=6), root)
    lo = bpy.data.objects.new("XT_Lights", bulbs_mesh("XT_Lights", lights, 0.035)); C.objects.link(lo); ch(lo, root)
    # star
    bm = bmesh.new(); pts = []
    for i in range(10):
        a = math.pi / 2 + i * math.pi / 5; rr = 0.2 if i % 2 == 0 else 0.085
        pts.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    f = bm.faces.new(pts); ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext["geom"] if isinstance(e, bmesh.types.BMVert)]: v.co.y += 0.05
    me = bpy.data.meshes.new("XT_Star"); bm.to_mesh(me); bm.free(); me.materials.append(xemit("XM_Star", (1.0, 0.85, 0.2), 5.0))
    st = bpy.data.objects.new("XT_Star", me); C.objects.link(st); st.location = (0, -0.025, 2.82); st.rotation_euler = (0, 0, math.radians(-60)); ch(st, root)
    pl = bpy.data.objects.new("XT_Glow", bpy.data.lights.new("XT_Glow", 'POINT')); C.objects.link(pl)
    pl.data.energy = 60; pl.data.color = (1.0, 0.75, 0.45); pl.data.shadow_soft_size = 0.6; pl.location = (0.9, -0.9, 1.4); ch(pl, root)
    return root


def present(C, name, loc, size, col, rib, tagfn=None, tag_side="+X", yaw=0):
    root = empty(C, name, loc); root.rotation_euler = (0, 0, math.radians(yaw))
    sx, sy, sz = size
    ch(box(C, name + "_B", (sx, sy, sz), (0, 0, sz / 2), mat(col, 0.55), 0.01), root)
    rm = mat(rib, 0.35, metal=0.3)
    ch(box(C, name + "_R1", (sx + 0.012, 0.06, sz + 0.012), (0, 0, sz / 2), rm, 0.0), root)
    ch(box(C, name + "_R2", (0.06, sy + 0.012, sz + 0.012), (0, 0, sz / 2), rm, 0.0), root)
    for s in (-1, 1):
        o = ch(uvsphere(C, f"{name}_Bow{s}", 0.07, (s * 0.06, 0, sz + 0.04), rm, seg=10, ring=6), root); o.scale = (1.3, 0.6, 0.7)
    if tagfn:
        if tag_side == "+X":
            ch(plane(C, name + "_Tag", 0.24, 0.145, (sx / 2 + 0.006, 0.08, sz * 0.55), xmat(tagfn), rot=(90, 0, 90)), root)
        else:
            ch(plane(C, name + "_Tag", 0.24, 0.145, (0.08, -sy / 2 - 0.006, sz * 0.55), xmat(tagfn), rot=(90, 0, 0)), root)
    return root


def presents(C):
    present(C, "GF_0", (288.62, -10.4, 0), (0.42, 0.36, 0.3), "#d8342c", "#f2c230", "tag_dad.png")
    present(C, "GF_1", (288.72, -9.75, 0), (0.4, 0.42, 0.38), "#2a8f46", "#f4f4f4", "tag_mom.png")
    present(C, "GF_2", (288.62, -9.05, 0), (0.42, 0.38, 0.28), "#3a7fe0", "#e02020", "tag_gran.png")
    present(C, "GF_3", (288.66, -8.45, 0), (0.3, 0.3, 0.22), "#f2c230", "#d8342c", "tag_dad2.png")
    present(C, "GF_4", (286.75, -10.5, 0), (0.36, 0.3, 0.3), "#8a4fb5", "#f2c230", None, yaw=20)


def bigbox(C):
    x, y = BB_AT; w, h = BB_W, BB_H
    root = empty(C, "BIGBOX", (x, y, 0.0))
    red = mat("#d8242c", 0.5); wr = mat("#f6f6f6", 0.35)
    t = 0.04
    ch(slab(C, "BB_Floor", -w / 2, w / 2, -w / 2, w / 2, 0, t, red, 0.0), root)
    for nm, (x0, x1, y0, y1) in (("N", (-w / 2, w / 2, w / 2 - t, w / 2)), ("S", (-w / 2, w / 2, -w / 2, -w / 2 + t)),
                                 ("E", (w / 2 - t, w / 2, -w / 2, w / 2)), ("W", (-w / 2, -w / 2 + t, -w / 2, w / 2))):
        ch(slab(C, f"BB_Wall{nm}", x0, x1, y0, y1, 0, h, red, 0.005), root)
    # ribbon stripes down the outside walls
    ch(slab(C, "BB_RibE", w / 2, w / 2 + 0.008, -0.06, 0.06, 0, h, wr, 0), root)
    ch(slab(C, "BB_RibW", -w / 2 - 0.008, -w / 2, -0.06, 0.06, 0, h, wr, 0), root)
    ch(slab(C, "BB_RibN", -0.06, 0.06, w / 2, w / 2 + 0.008, 0, h, wr, 0), root)
    ch(slab(C, "BB_RibS", -0.06, 0.06, -w / 2 - 0.008, -w / 2, 0, h, wr, 0), root)
    ch(plane(C, "BB_Tag", 0.34, 0.2, (w / 2 + 0.012, 0.25, h * 0.62), xmat("tag_box.png"), rot=(90, 0, 90)), root)
    # lid (own root: lifted / dropped by the scenes) + bow
    lid = empty(C, "BIGBOX_LID", (x, y, h))
    ch(slab(C, "BL_Top", -w / 2 - 0.03, w / 2 + 0.03, -w / 2 - 0.03, w / 2 + 0.03, 0.0, 0.05, red, 0.01), lid)
    for nm, (x0, x1, y0, y1) in (("N", (-w / 2 - 0.03, w / 2 + 0.03, w / 2, w / 2 + 0.03)), ("S", (-w / 2 - 0.03, w / 2 + 0.03, -w / 2 - 0.03, -w / 2)),
                                 ("E", (w / 2, w / 2 + 0.03, -w / 2, w / 2)), ("W", (-w / 2 - 0.03, -w / 2, -w / 2, w / 2))):
        ch(slab(C, f"BL_Skirt{nm}", x0, x1, y0, y1, -0.12, 0.0, red, 0.0), lid)
    ch(slab(C, "BL_Rib1", -w / 2 - 0.035, w / 2 + 0.035, -0.06, 0.06, 0.0, 0.056, wr, 0), lid)
    ch(slab(C, "BL_Rib2", -0.06, 0.06, -w / 2 - 0.035, w / 2 + 0.035, 0.0, 0.056, wr, 0), lid)
    bow(C, "BOW", lid, (0, 0, 0.06), 1.0, wr)
    # the bow on Max's head in the morning (own root, attached by the scenes)
    bh = empty(C, "BOW_HEAD", (0, 900, -50))
    bow(C, "BOWH", bh, (0, 0, 0), 0.8, mat("#e8242c", 0.35))
    return root


def bow(C, name, parent, at, s, m):
    for i, (dx, rz) in enumerate(((-0.16, 25), (0.16, -25))):
        o = ch(uvsphere(C, f"{name}_Loop{i}", 0.13 * s, (at[0] + dx * s, at[1], at[2] + 0.1 * s), m, seg=14, ring=8), parent)
        o.scale = (1.4, 0.55, 0.9); o.rotation_euler = (0, math.radians(rz), 0)
    ch(uvsphere(C, f"{name}_Knot", 0.07 * s, (at[0], at[1], at[2] + 0.08 * s), m, seg=10, ring=6), parent)
    for i, dx in enumerate((-0.09, 0.09)):
        o = ch(box(C, f"{name}_Tail{i}", (0.06 * s, 0.03 * s, 0.22 * s), (at[0] + dx * s, at[1], at[2] - 0.02 * s), m, 0.0), parent)
        o.rotation_euler = (0, math.radians(25 if dx > 0 else -25), 0)


def fireplace(C):
    root = empty(C, "FIREPLACE", (FP_X, -11.0, 0.0))
    brick = mat("#a8483a", 0.85); stone = mat("#cfc6b8", 0.8); dark = mat("#1a1412", 0.95)
    ch(slab(C, "FP_JambW", -1.1, -0.6, 0.0, 0.65, 0.0, 1.25, brick, 0.01), root)
    ch(slab(C, "FP_JambE", 0.6, 1.1, 0.0, 0.65, 0.0, 1.25, brick, 0.01), root)
    ch(slab(C, "FP_Breast", -1.1, 1.1, 0.0, 0.65, 1.25, 4.6, brick, 0.01), root)
    ch(slab(C, "FP_Back", -0.6, 0.6, 0.0, 0.08, 0.0, 1.25, dark, 0.0), root)
    ch(slab(C, "FP_Inside", -0.6, 0.6, 0.08, 0.6, 0.0, 0.02, dark, 0.0), root)
    for s in (-1, 1):
        ch(slab(C, f"FP_Cheek{s}", s * 0.6 - (0.02 if s > 0 else 0), s * 0.6 + (0.02 if s < 0 else 0), 0.08, 0.6, 0.0, 1.25, dark, 0.0), root)
    ch(slab(C, "FP_Hearth", -1.3, 1.3, 0.0, 1.1, 0.0, 0.1, stone, 0.01), root)
    ch(slab(C, "FP_Mantel", -1.3, 1.3, 0.0, 0.85, 1.25, 1.38, mat("#8a5a32", 0.6), 0.02), root)
    # garland on the mantel
    gm = mat("#1f7a3a", 0.85); r = random.Random(5); lights = []
    for i in range(22):
        xx = -1.2 + i * 0.115
        ch(uvsphere(C, f"FP_Gar{i}", 0.085, (xx, 0.72, 1.42 + 0.02 * math.sin(i)), gm, seg=8, ring=6), root)
        lights.append((xx + 0.03, 0.8, 1.46))
    lo = bpy.data.objects.new("FP_Lights", bulbs_mesh("FP_Lights", lights, 0.03)); C.objects.link(lo); ch(lo, root)
    # stockings (no MAX)
    sm = mat("#d8242c", 0.6)
    for i, (n, dx) in enumerate((("dad", -0.75), ("mom", 0.0), ("gran", 0.75))):
        s = empty(C, f"STOCK_{n}", (dx, 0.92, 1.25), parent=root)
        ch(box(C, f"SK_Leg{n}", (0.2, 0.07, 0.38), (0, 0, -0.3), sm, 0.03), s)
        ch(box(C, f"SK_Foot{n}", (0.3, 0.07, 0.14), (0.06, 0, -0.47), sm, 0.03), s)
        ch(box(C, f"SK_Cuff{n}", (0.24, 0.09, 0.12), (0, 0, -0.08), mat("#f6f6f6", 0.7), 0.02), s)
        ch(plane(C, f"SK_Name{n}", 0.2, 0.1, (0, 0.047, -0.08), xmat(f"sock_{n}.png"), rot=(90, 0, 180)), s)
    # the fire (keyed on in the mornings)
    fr = empty(C, "FIRE", (0, 0.35, 0.02), parent=root)
    lm = mat("#5a3a22", 0.9)
    for i, (dx, rz) in enumerate(((-0.18, 12), (0.16, -10))):
        ch(tri_cyl(C, f"FR_Log{i}", 0.07, 0.62, (dx * 0.3, 0, 0.07), lm, n=10, rot=(90, 0, 90 + rz)), fr)
    for i, (dx, dz, hh, rr) in enumerate(((-0.15, 0.22, 0.36, 0.11), (0.05, 0.28, 0.48, 0.13), (0.2, 0.2, 0.3, 0.09), (-0.02, 0.18, 0.26, 0.15))):
        col = (1.0, 0.45, 0.08) if i % 2 == 0 else (1.0, 0.75, 0.2)
        ch(tri_cyl(C, f"FR_Flame{i}", rr, hh, (dx, 0, dz), xemit(f"XM_Flame{i}", col, 8.0), n=10, r2=0.0), fr)
    fl = bpy.data.objects.new("FIRE_L", bpy.data.lights.new("FIRE_L", 'POINT')); C.objects.link(fl)
    fl.data.energy = 120; fl.data.color = (1.0, 0.55, 0.2); fl.data.shadow_soft_size = 0.3; fl.location = (0, 0.9, 0.6); ch(fl, root)
    return root


def photos():
    for n in ("LV_Frame0", "LV_Frame1", "LV_Frame2", "LV_Pic0", "LV_Pic1", "LV_Pic2"):     # slide the frames clear of the tree
        o = bpy.data.objects.get(n)
        if o:
            o.location.y += 2.0
            if o.data.users > 1: o.data = o.data.copy()
    for i in range(3):
        p = bpy.data.objects.get(f"LV_Pic{i}")
        if not p: continue
        p.data.materials.clear(); p.data.materials.append(xmat(f"photo{i}.png", rough=0.4))
        # box UVs: the face pointing +X shows the whole photo
        me = p.data; uvl = me.uv_layers.active or me.uv_layers.new()
        for poly in me.polygons:
            for li in poly.loop_indices:
                v = me.vertices[me.loops[li].vertex_index].co
                xs = [vv.co.y for vv in me.vertices]; zs = [vv.co.z for vv in me.vertices]
                u = (v.y - min(xs)) / max(1e-6, max(xs) - min(xs)); w = (v.z - min(zs)) / max(1e-6, max(zs) - min(zs))
                uvl.data[li].uv = (u, w)


def clock_second():
    root = bpy.data.objects.get("CLOCK")
    C = root.users_collection[0]
    s = empty(C, "CLOCK_S", (0, -0.06, 0), parent=root)
    ch(box(C, "CK_HandS", (0.012, 0.008, 0.29), (0, 0, 0.11), mat("#d02020", 0.4), 0.0), s)


def window_mat():
    """LV_WinG: own material so the scenes can dim it at night"""
    o = bpy.data.objects.get("LV_WinG")
    m = xemit("XM_LivWin", (0.62, 0.83, 0.96), 0.8)
    o.data.materials.clear(); o.data.materials.append(m)


# ---------------------------------------------------------------- kitchen
def turkey(C, name, burnt=False):
    root = empty(C, name, (0, 900, -50))
    skin = mat("#2a1a12" if burnt else "#c9782f", 0.45 if not burnt else 0.9)
    ch(tri_cyl(C, name + "_Plate", 0.32, 0.03, (0, 0, 0.015), mat("#f4f4f4", 0.3), n=28), root)
    o = ch(uvsphere(C, name + "_Body", 0.2, (0, 0, 0.15), skin, seg=18, ring=10), root); o.scale = (1.25, 0.9, 0.7)
    for s in (-1, 1):
        d = ch(uvsphere(C, f"{name}_Leg{s}", 0.075, (0.14, s * 0.13, 0.2), skin, seg=12, ring=8), root); d.scale = (1.6, 0.8, 0.8)
        ch(tri_cyl(C, f"{name}_Bone{s}", 0.022, 0.12, (0.29, s * 0.14, 0.23), mat("#f6f0e0", 0.5), n=8, rot=(0, 70, 0)), root)
    if burnt:
        sm = bpy.data.materials.new(name + "_Smoke"); sm.use_nodes = True; b = sm.node_tree.nodes["Principled BSDF"]
        b.inputs["Base Color"].default_value = (0.25, 0.25, 0.27, 1); b.inputs["Alpha"].default_value = 0.55; b.inputs["Roughness"].default_value = 1
        try: sm.surface_render_method = 'DITHERED'
        except Exception: pass
        sk = empty(C, name + "_SMOKE", (0, 0, 0.3), parent=root)
        r = random.Random(9)
        for i in range(9):
            o = ch(uvsphere(C, f"{name}_Puff{i}", r.uniform(0.09, 0.16), (r.uniform(-0.12, 0.12), r.uniform(-0.1, 0.1), i * 0.11), sm, seg=10, ring=6), sk)
            o.visible_shadow = False
    return root


def kitchen_props(C):
    turkey(C, "TURKEY"); turkey(C, "TURKEY_B", burnt=True)
    pt = empty(C, "PILLOW_T", (0, 900, -50))
    ch(tri_cyl(C, "PT_Plate", 0.32, 0.03, (0, 0, 0.015), mat("#f4f4f4", 0.3), n=28), pt)
    o = ch(box(C, "PT_Pillow", (0.46, 0.34, 0.14), (0, 0, 0.1), mat("#f2c230", 0.8), 0.06), pt)
    o.modifiers.new("sub", 'SUBSURF').levels = 2
    fe = empty(C, "FEATHERS", (0, 900, -50)); r = random.Random(2)
    for i in range(26):
        o = ch(box(C, f"FE_{i}", (0.05, 0.02, 0.005), (r.uniform(-0.4, 0.4), r.uniform(-0.3, 0.3), r.uniform(0.0, 0.7)), mat("#ffffff", 0.7), 0.0), fe)
        o.rotation_euler = (r.uniform(0, 3), r.uniform(0, 3), r.uniform(0, 3))
    kn = empty(C, "KNIFE", (0, 900, -50))       # blade along +Z from the grip
    ch(box(C, "KN_Handle", (0.035, 0.025, 0.12), (0, 0, 0.0), mat("#3a2a1c", 0.6), 0.01), kn)
    ch(box(C, "KN_Blade", (0.05, 0.008, 0.26), (0.008, 0, 0.19), mat("#d9dde2", 0.2, metal=0.9), 0.0), kn)


# ---------------------------------------------------------------- hand props
def hand_props(C):
    so = empty(C, "SOCKS", (0, 900, -50))       # dangling along +Z from the grip
    stripes = [mat("#d8242c", 0.7), mat("#f6f6f6", 0.7)]
    for j, dx in enumerate((-0.05, 0.05)):
        for k in range(5):
            ch(box(C, f"SO_{j}_{k}", (0.075, 0.035, 0.058), (dx, 0, 0.03 + k * 0.058), stripes[k % 2], 0.004), so)
        ch(box(C, f"SO_Foot{j}", (0.075, 0.1, 0.07), (dx, -0.04, 0.3), stripes[0], 0.01), so)
    ps = empty(C, "PRESENT_S", (0, 900, -50))
    ch(box(C, "PS_B", (0.32, 0.24, 0.18), (0, 0, 0), mat("#2a8f46", 0.55), 0.01), ps)
    ch(box(C, "PS_R", (0.33, 0.05, 0.19), (0, 0, 0), mat("#f2c230", 0.35, metal=0.3), 0.0), ps)
    mk = empty(C, "MARKER", (0, 900, -50))
    ch(tri_cyl(C, "MK_Body", 0.018, 0.14, (0, 0, 0.04), mat("#2a3a90", 0.4), n=8), mk)
    ch(tri_cyl(C, "MK_Tip", 0.014, 0.03, (0, 0, 0.125), mat("#1a1a1a", 0.4), n=8, r2=0.004), mk)
    sb = empty(C, "SNOWBALL", (0, 900, -50))
    ch(uvsphere(C, "SB_Ball", 0.09, (0, 0, 0), mat("#f6f9ff", 0.6), seg=14, ring=8), sb)


# ---------------------------------------------------------------- Santa bits (studs; attached in the scenes)
def santa_props(C):
    red = mat("#c8141c", 0.75); fur = mat("#fafafa", 0.95)
    hat = empty(C, "SANTA_HAT", (0, 900, -50))
    ch(tri_cyl(C, "SH_Brim", 0.9, 0.32, (0, 0, 0.0), fur, n=24), hat)
    c = ch(tri_cyl(C, "SH_Cone", 0.82, 1.5, (0, 0.18, 0.75), red, n=24, r2=0.12, rot=(14, 0, 0)), hat)
    ch(uvsphere(C, "SH_Pom", 0.26, (0, 0.55, 1.5), fur, seg=14, ring=8), hat)
    bd = empty(C, "BEARD", (0, 900, -50))
    o = ch(uvsphere(C, "BD_Beard", 0.6, (0, 0, -0.35), fur, seg=18, ring=10), bd); o.scale = (1.25, 0.45, 1.05)
    bt = empty(C, "BELT", (0, 900, -50))
    ch(box(C, "BT_Band", (2.08, 1.08, 0.32), (0, 0, 0), mat("#151515", 0.4), 0.02), bt)
    ch(box(C, "BT_Buckle", (0.5, 0.06, 0.4), (0, -0.55, 0), mat("#f2c230", 0.3, metal=0.8), 0.02), bt)
    ch(box(C, "BT_Trim", (0.34, 0.04, 1.6), (0, -0.53, 0.82), fur, 0.02), bt)


def santa_suit():
    """Coach -> Santa: shirt print + trousers go red (boots stay black)."""
    red = mat("#c8141c", 0.75)
    for c in bpy.data.objects["RIG_Coach"].children_recursive:
        if c.type != 'MESH': continue
        if c.name == "Coach_Torso":
            for i, m in enumerate(c.data.materials):
                if m and m.name.startswith("Material_4"): c.data.materials[i] = red
        if c.name in ("Coach_LeftLeg", "Coach_RightLeg"):
            zs = {}
            for p in c.data.polygons: zs.setdefault(p.material_index, []).append(p.center.z)
            hi = max(zs, key=lambda k: sum(zs[k]) / len(zs[k]))
            c.data.materials[hi] = red


# ---------------------------------------------------------------- street
def street_lights(C):
    r = random.Random(1)
    for o in [bpy.data.objects[n] for n in ("H_Main_House", "H_Next_E", "H_Next_EE", "H_Next_W", "H_Next_WW")] + \
             [bpy.data.objects[f"H_Across_{i}"] for i in range(5)]:
        bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
        x0, x1 = min(p.x for p in bb) + 0.25, max(p.x for p in bb) - 0.25
        north = o.name.startswith("H_Across")
        yf = (max(p.y for p in bb) + 0.06) if north else (min(p.y for p in bb) - 0.06)
        z0 = (min(p.z for p in bb)) + 3.45
        n = int((x1 - x0) / 0.32); pts = []
        for seg in range(3):                         # three sagging swags across the front
            a, b = x0 + (x1 - x0) * seg / 3, x0 + (x1 - x0) * (seg + 1) / 3
            for k in range(n // 3 + 1):
                u = k / (n // 3); x = a + (b - a) * u
                pts.append((x, yf, z0 - 0.35 * math.sin(math.pi * u)))
        lo = bpy.data.objects.new("LIGHTS_" + o.name, bulbs_mesh("LIGHTS_" + o.name, pts, 0.07)); C.objects.link(lo)
    # porch roof edge
    pts = [(-5.3 + i * 0.3, -15.3, 2.92) for i in range(23)]
    lo = bpy.data.objects.new("LIGHTS_Porch", bulbs_mesh("LIGHTS_Porch", pts, 0.06)); C.objects.link(lo)
    # a wreath on our porch post
    wr = uvsphere(C, "WREATH", 0.32, (-2.0, -12.72, 2.0), mat("#1f7a3a", 0.85), seg=16, ring=8); wr.scale = (1, 0.25, 1)
    ch(uvsphere(C, "WREATH_Bow", 0.08, (0, -0.2, -0.25), mat("#d8242c", 0.4), seg=8, ring=6), wr)


def still_flakes(C):
    """frozen copy of the falling snow (same mesh, never animated)"""
    e = empty(C, "FLAKES_STILL", (0, 900, -50))
    o = bpy.data.objects.new("FLAKES_STILL_M", bpy.data.objects["FLAKES_M"].data); C.objects.link(o); o.parent = e
    o.visible_shadow = False


def build_xmas_world():
    C = coll("XMAS")
    tree(C); presents(C); bigbox(C); fireplace(C); photos(); clock_second(); window_mat()
    kitchen_props(C); hand_props(C); santa_props(C); santa_suit()
    street_lights(C); still_flakes(C)
    b = bpy.data.objects.get("BD_Board")
    if b:
        b.data.materials.clear(); b.data.materials.append(xmat("tally.png", rough=0.5))
