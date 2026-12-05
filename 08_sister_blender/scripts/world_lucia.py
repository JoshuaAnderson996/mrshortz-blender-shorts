"""
world_lucia.py: props for "In this town, everyone is trying to crack Lucia... except me".
exec AFTER world_my, world_whistle, world_gremlin, world_court, world_paw, world_snow, world_xmas (helpers only).
build_lucia_world()

Street (world_my): Max's house H_Main (yellow, x -5.1..1.1), Lucia's house H_Next_E (red, x 7.4..13.6, y -12.05..-6.4,
front door ~ (10.5, -12.05), eaves z ~4.3, roof peak ~6.7). Front lawns top z 0.29.
Props (all parked at 0,900,-50 until the scenes place them):
  CAT (object rig: CAT_HEAD / CAT_TAIL / CAT_Leg*), DG0..DG20 (whistle pup()), ROSES (bouquet, metres),
  ROSE_PILE, GUITAR, NOTE0..2, HEART0..5, FW_TEXT + FW_B0..2 (sky), ROCKETS, STATUE (+ SHEET, plaque),
  TOPHAT / SASH (studs, for the mayor = Coach), LADDER_S (too short), LADDER_L (Max's), TRAMPOLINE,
  TREATBAG, TREATS (bits on the roof), INVITE, MOVEBOX, SNEEZE, FUR (studs, for Max's torso), LEASH_M material.
"""
import bpy, bmesh, math, os, random
from mathutils import Vector

LTEX = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/16_lucia/tex/"
LH = (10.5, -9.2)               # Lucia's house centre
LDOOR = (10.5, -12.65)          # standing spot on her doorstep (lawn)
OFF = (0, 900, -50)


def lmat(fn, emit=0.0, alpha=False, rough=0.7):
    key = "LU_" + fn + str(emit) + str(alpha)
    if key in bpy.data.materials: return bpy.data.materials[key]
    m = bpy.data.materials.new(key); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(LTEX + fn, check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rough
    if emit:
        L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    if alpha:
        L.new(t.outputs["Alpha"], b.inputs["Alpha"])
        try: m.surface_render_method = 'BLENDED'
        except Exception: pass
        try: m.blend_method = 'BLEND'
        except Exception: pass
    return m


def lemit(name, col, s=4.0):
    return xemit(name, col, s)


def ico_mesh(name, pts, r, col_mats, subdiv=1):
    """many small icospheres in one mesh (pts = [(x,y,z, scale)]), material index cycles"""
    bm = bmesh.new()
    for i, p in enumerate(pts):
        x, y, z, s = p
        res = bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r * s)
        for v in res["verts"]: v.co += Vector((x, y, z))
        fs = {f for v in res["verts"] for f in v.link_faces}
        for f in fs: f.material_index = i % len(col_mats)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    for m in col_mats: me.materials.append(m)
    return me


def mesh_obj(C, name, me, loc=(0, 0, 0), parent=None):
    o = bpy.data.objects.new(name, me); C.objects.link(o); o.location = loc
    if parent: o.parent = parent
    return o


# ---------------------------------------------------------------- the cat
def cat(C):
    org, lt, wh, pk = mat("#e8892c", 0.8), mat("#b85e16", 0.8), mat("#fbf3e6", 0.8), mat("#f08aa0", 0.4)
    eye = xemit("LU_CatEye", (0.35, 0.95, 0.35), 1.5); blk = mat("#111111", 0.3)
    root = empty(C, "CAT", OFF)
    body = empty(C, "CAT_BODY", (0, 0, 0.0), root)
    ch(box(C, "CAT_Torso", (0.2, 0.42, 0.19), (0, 0, 0.24), org, 0.07), body)
    ch(box(C, "CAT_Belly", (0.16, 0.34, 0.06), (0, 0.02, 0.15), wh, 0.03), body)
    for i, y in enumerate((-0.12, 0.0, 0.12)):
        ch(box(C, f"CAT_Stripe{i}", (0.205, 0.045, 0.12), (0, y, 0.3), lt, 0.02), body)
    for nm, (x, y) in (("FL", (-0.06, 0.15)), ("FR", (0.06, 0.15)), ("BL", (-0.06, -0.15)), ("BR", (0.06, -0.15))):
        lg = empty(C, f"CAT_Leg{nm}", (x, y, 0.17), body)
        ch(box(C, f"CAT_LegM{nm}", (0.06, 0.06, 0.17), (0, 0, -0.085), org, 0.02), lg)
        ch(box(C, f"CAT_Paw{nm}", (0.065, 0.075, 0.035), (0, 0.005, -0.16), wh, 0.015), lg)
    hd = empty(C, "CAT_HEAD", (0, 0.24, 0.34), body)
    ch(box(C, "CAT_Skull", (0.24, 0.2, 0.19), (0, 0, 0.02), org, 0.07), hd)
    ch(box(C, "CAT_Muzzle", (0.12, 0.05, 0.07), (0, 0.1, -0.03), wh, 0.025), hd)
    ch(box(C, "CAT_Nose", (0.035, 0.02, 0.025), (0, 0.127, 0.0), pk, 0.008), hd)
    for s in (-1, 1):
        ch(box(C, f"CAT_Eye{s}", (0.05, 0.02, 0.055), (s * 0.055, 0.1, 0.04), eye, 0.01), hd)
        ch(box(C, f"CAT_Pupil{s}", (0.018, 0.022, 0.045), (s * 0.055, 0.103, 0.04), blk, 0.004), hd)
        e = ch(tri_cyl(C, f"CAT_Ear{s}", 0.06, 0.11, (s * 0.075, -0.01, 0.15), org, n=4, r2=0.0), hd)
        e.rotation_euler = (0, math.radians(s * -12), math.radians(45))
        for k in (-1, 1):
            w = ch(box(C, f"CAT_Wh{s}{k}", (0.14, 0.004, 0.004), (s * 0.1, 0.11, -0.03 + k * 0.012), wh, 0), hd)
            w.rotation_euler = (0, math.radians(k * 8 * s), 0)
    tl = empty(C, "CAT_TAIL", (0, -0.2, 0.3), body)
    t1 = ch(tri_cyl(C, "CAT_Tail1", 0.03, 0.22, (0, 0, 0.11), org, n=10, r2=0.028), tl)
    t2e = empty(C, "CAT_TAIL2", (0, 0, 0.21), tl)
    ch(tri_cyl(C, "CAT_Tail2", 0.028, 0.2, (0, 0, 0.1), lt, n=10, r2=0.02), t2e)
    tl.rotation_euler = (math.radians(-40), 0, 0); t2e.rotation_euler = (math.radians(35), 0, 0)
    return root


# ---------------------------------------------------------------- hand / set props
def roses(C):
    red, dred, grn, wrap = mat("#e0142a", 0.5), mat("#a00a1c", 0.5), mat("#2f8a3a", 0.7), mat("#f7c6d8", 0.5)
    root = empty(C, "ROSES", OFF)
    ch(tri_cyl(C, "RS_Wrap", 0.3, 0.6, (0, 0, -0.25), wrap, n=16, r2=0.05), root)
    r = random.Random(4); pts = []
    for k in range(70):
        a = r.uniform(0, 2 * math.pi); u = r.uniform(0, 1) ** 0.6
        pts.append((math.cos(a) * 0.34 * u, math.sin(a) * 0.34 * u, 0.08 + (1 - u) * 0.2 + r.uniform(-0.03, 0.03), r.uniform(0.8, 1.2)))
    ch(mesh_obj(C, "RS_Heads", ico_mesh("RS_Heads", pts, 0.065, [red, dred, red])), root)
    lv = [(math.cos(a) * 0.38, math.sin(a) * 0.38, 0.02, 1.0) for a in [i * 2 * math.pi / 12 for i in range(12)]]
    ch(mesh_obj(C, "RS_Leaves", ico_mesh("RS_Leaves", lv, 0.07, [grn])), root)
    # 400 roses dumped on Lucia's lawn
    pts = []
    for k in range(260):
        a = r.uniform(0, 2 * math.pi); u = r.uniform(0, 1) ** 0.5
        pts.append((math.cos(a) * 1.5 * u, math.sin(a) * 1.1 * u, 0.06 + (1 - u) * 0.55 * r.uniform(0.5, 1), r.uniform(0.8, 1.3)))
    pile = mesh_obj(C, "ROSE_PILE", ico_mesh("ROSE_PILE", pts, 0.08, [red, dred, red, grn]), OFF)
    return root, pile


def guitar(C):
    wood, dark, blk, steel = mat("#e09a3c", 0.4), mat("#6b3a1a", 0.5), mat("#151515", 0.4), mat("#d8d8d8", 0.25, metal=0.9)
    root = empty(C, "GUITAR", OFF)       # metres, body face toward local -Y, neck along +X
    ch(cyl(C, "GT_Low", 0.19, 0.1, (0, 0, 0), wood, n=28, rot=(90, 0, 0)), root)
    ch(cyl(C, "GT_Up", 0.145, 0.1, (0.24, 0, 0), wood, n=28, rot=(90, 0, 0)), root)
    ch(cyl(C, "GT_Hole", 0.055, 0.02, (0.13, -0.045, 0), blk, n=20, rot=(90, 0, 0)), root)
    ch(box(C, "GT_Neck", (0.5, 0.04, 0.06), (0.6, -0.02, 0), dark, 0.01), root)
    ch(box(C, "GT_Head", (0.13, 0.05, 0.09), (0.9, -0.02, 0), dark, 0.015), root)
    ch(box(C, "GT_Bridge", (0.03, 0.02, 0.12), (-0.08, -0.055, 0), dark, 0.005), root)
    for i in range(4):
        ch(box(C, f"GT_Str{i}", (0.98, 0.004, 0.004), (0.41, -0.065, -0.03 + i * 0.02), steel, 0), root)
    return root


def fx_props(C):
    nm = lemit("LU_Note", (1.0, 1.0, 1.0), 3.0)
    for i in range(3):
        r = empty(C, f"NOTE{i}", OFF)
        ch(cyl(C, f"NT_Head{i}", 0.09, 0.05, (0, 0, 0), nm, n=16, rot=(90, 0, 0)), r)
        ch(box(C, f"NT_Stem{i}", (0.025, 0.025, 0.32), (0.075, 0, 0.15), nm, 0.0), r)
        ch(box(C, f"NT_Flag{i}", (0.12, 0.025, 0.04), (0.13, 0, 0.29), nm, 0.0), r)
    hm = lemit("LU_Heart", (1.0, 0.25, 0.55), 3.0)
    for i in range(6):
        r = empty(C, f"HEART{i}", OFF)
        for s in (-1, 1):
            ch(uvsphere(C, f"HT_L{i}{s}", 0.1, (s * 0.075, 0, 0.05), hm, seg=12, ring=8), r)
        c = ch(tri_cyl(C, f"HT_Tip{i}", 0.15, 0.17, (0, 0, -0.07), hm, n=4, r2=0.0, rot=(180, 0, 0)), r)
        c.rotation_euler = (math.radians(180), 0, math.radians(45)); c.scale = (1.0, 0.45, 1.0)
    wm = mat("#f4f4f4", 0.9)
    pts = [(math.cos(a) * 0.18, 0.15 + 0.1 * k, math.sin(a) * 0.12, 1.0 + 0.3 * k) for k in range(3) for a in (0, 2.1, 4.2)]
    mesh_obj(C, "SNEEZE", ico_mesh("SNEEZE", pts, 0.12, [wm]), OFF)
    # fireworks in the sky
    fw = plane(C, "FW_TEXT", 26.0, 26.0 * 1100 / 2400, OFF, lmat("fw_lusha.png", emit=4.0, alpha=True), rot=(90, 0, 0))
    for i in range(3):
        plane(C, f"FW_B{i}", 9.0, 9.0, OFF, lmat(f"fw_burst{i}.png", emit=5.0, alpha=True), rot=(90, 0, 0))
    rk = empty(C, "ROCKETS", OFF)
    ch(box(C, "RK_Box", (0.6, 0.45, 0.3), (0, 0, 0.15), mat("#2f5fd0", 0.5), 0.02), rk)
    for i in range(6):
        ch(cyl(C, f"RK_Tube{i}", 0.05, 0.25, (-0.2 + (i % 3) * 0.2, -0.1 + (i // 3) * 0.2, 0.42), mat("#e02020" if i % 2 else "#f2c230", 0.4), n=12), rk)
    sp = lemit("LU_Spark", (1.0, 0.8, 0.3), 8.0)
    mesh_obj(C, "SPARKS", ico_mesh("SPARKS", [(random.uniform(-0.25, 0.25), random.uniform(-0.2, 0.2), 0.6 + random.uniform(0, 0.6), 0.6) for _ in range(14)], 0.03, [sp]), (0, 0, 0), rk)


def statue(C):
    stone, pot, potd, gold, bow = mat("#9a9a9e", 0.85), mat("#a7783e", 0.9), mat("#7d5527", 0.9), mat("#d9b24a", 0.3, metal=0.8), mat("#ff5fa2", 0.4)
    root = empty(C, "STATUE", OFF)
    ch(box(C, "STA_Plinth", (1.1, 1.1, 1.1), (0, 0, 0.55), stone, 0.03), root)
    ch(box(C, "STA_Cap", (1.25, 1.25, 0.1), (0, 0, 1.15), stone, 0.02), root)
    ch(plane(C, "STA_Plaque", 0.9, 0.3, (0, -0.556, 0.62), lmat("plaque.png", rough=0.3), rot=(90, 0, 0)), root)
    p = ch(uvsphere(C, "STA_Potato", 0.5, (0, 0, 1.85), pot, seg=20, ring=12), root); p.scale = (0.85, 0.7, 1.35); p.rotation_euler = (0, math.radians(12), 0)
    r = random.Random(9)
    for k in range(9):
        a = r.uniform(0, 2 * math.pi); z = r.uniform(1.45, 2.4)
        ch(uvsphere(C, f"STA_Lump{k}", r.uniform(0.07, 0.14), (math.cos(a) * 0.36, math.sin(a) * 0.3, z), pot, seg=10, ring=6), root)
        ch(uvsphere(C, f"STA_Eye{k}", 0.03, (math.cos(a + 1) * 0.42, math.sin(a + 1) * 0.34, r.uniform(1.4, 2.4)), potd, seg=8, ring=4), root)
    for s in (-1, 1):   # a pink bow on top, like Lucia's
        b = ch(uvsphere(C, f"STA_Bow{s}", 0.13, (s * 0.15, 0, 2.55), bow, seg=12, ring=8), root); b.scale = (1.3, 0.5, 0.8)
    ch(uvsphere(C, "STA_BowK", 0.07, (0, 0, 2.55), bow, seg=10, ring=6), root)
    # dust sheet (pulled off by the mayor)
    sh = empty(C, "SHEET", OFF)
    ch(tri_cyl(C, "SHT_Drape", 0.75, 1.7, (0, 0, 2.0), mat("#efe9dc", 0.95), n=10, r2=0.25), sh)
    shp = empty(C, "SHEET_PILE", OFF)
    s2 = ch(uvsphere(C, "SHT_Pile", 0.5, (0, 0, 0.08), mat("#efe9dc", 0.95), seg=12, ring=6), shp); s2.scale = (1.4, 0.9, 0.25)


def mayor_kit(C):
    blk, band, gold, red = mat("#151515", 0.4), mat("#c8141c", 0.5), mat("#e2bb44", 0.3, metal=0.85), mat("#b0182a", 0.5)
    hat = empty(C, "TOPHAT", OFF)        # studs (head bone)
    ch(tri_cyl(C, "TH_Brim", 1.0, 0.12, (0, 0, 0), blk, n=24), hat)
    ch(tri_cyl(C, "TH_Crown", 0.72, 1.5, (0, 0, 0.8), blk, n=24), hat)
    ch(tri_cyl(C, "TH_Band", 0.735, 0.25, (0, 0, 0.2), band, n=24), hat)
    sash = empty(C, "SASH", OFF)         # studs (upper torso)
    s = ch(box(C, "SH_Band", (0.5, 1.1, 2.9), (0, 0, 0.1), red, 0.02), sash); s.rotation_euler = (0, math.radians(38), 0)
    ch(cyl(C, "SH_Medal", 0.32, 0.08, (0.35, -0.6, -0.25), gold, n=20, rot=(90, 0, 0)), sash)


def climbing(C):
    al, wd = mat("#c9ccd2", 0.3, metal=0.8), mat("#b07a3c", 0.7)
    for name, h, m, w in (("LADDER_S", 1.9, al, 0.45), ("LADDER_L", 5.0, wd, 0.5)):
        r = empty(C, name, OFF)          # foot at origin, rails up local +Z, leans by rotating X
        for s in (-1, 1):
            ch(box(C, f"{name}_Rail{s}", (0.06, 0.06, h), (s * w / 2, 0, h / 2), m, 0.01), r)
        n = int(h / 0.3)
        for k in range(1, n + 1):
            ch(box(C, f"{name}_Rung{k}", (w, 0.04, 0.04), (0, 0, k * h / (n + 1)), m, 0.005), r)
    tr = empty(C, "TRAMPOLINE", OFF)
    ch(tri_cyl(C, "TP_Pad", 1.25, 0.1, (0, 0, 0.62), mat("#2f5fd0", 0.5), n=32), tr)
    ch(tri_cyl(C, "TP_Mat", 1.05, 0.105, (0, 0, 0.625), mat("#1a1a1a", 0.6), n=32), tr)
    for k in range(6):
        a = k * math.pi / 3
        ch(box(C, f"TP_Leg{k}", (0.06, 0.06, 0.6), (math.cos(a) * 1.15, math.sin(a) * 1.15, 0.3), mat("#888c94", 0.3, metal=0.7), 0.01), tr)


def small(C):
    tb = empty(C, "TREATBAG", OFF)       # metres
    ch(box(C, "TB_Bag", (0.16, 0.07, 0.2), (0, 0, 0), mat("#e6463c", 0.5), 0.015), tb)
    ch(plane(C, "TB_Label", 0.15, 0.18, (0, -0.0362, 0), lmat("treats.png", rough=0.5), rot=(90, 0, 0)), tb)
    ch(plane(C, "TB_LabelB", 0.15, 0.18, (0, 0.0362, 0), lmat("treats.png", rough=0.5), rot=(90, 0, 180)), tb)
    brn = mat("#8a5228", 0.8)
    mesh_obj(C, "TREATS", ico_mesh("TREATS", [(i * 0.13, (i % 2) * 0.05, 0.0, 1.0) for i in range(6)], 0.03, [brn], 0), OFF)
    iv = empty(C, "INVITE", OFF)
    ch(plane(C, "IV_Front", 0.26, 0.17, (0, -0.002, 0), lmat("invite.png", rough=0.4), rot=(90, 0, 0)), iv)
    ch(plane(C, "IV_Back", 0.26, 0.17, (0, 0.002, 0), lmat("invite.png", rough=0.4), rot=(90, 0, 180)), iv)
    mb = empty(C, "MOVEBOX", OFF)
    ch(box(C, "MB_Box", (0.55, 0.42, 0.4), (0, 0, 0), mat("#c4965e", 0.8), 0.01), mb)
    ch(plane(C, "MB_Label", 0.4, 0.24, (0, -0.212, 0.02), lmat("box.png"), rot=(90, 0, 0)), mb)
    ch(box(C, "MB_Tape", (0.56, 0.1, 0.005), (0, 0, 0.2), mat("#d9c08a", 0.4), 0), mb)
    # dog hair stuck all over Max (studs, upper torso bone: front = -Y)
    r = random.Random(11); fur = empty(C, "FUR", OFF)
    cols = [mat("#f2efe8", 0.95), mat("#b5783f", 0.95), mat("#2c2c30", 0.95), mat("#e0b05a", 0.95), mat("#8a8f98", 0.95)]
    pts = []
    for k in range(44):
        side = r.choice(("F", "F", "F", "L", "R"))
        if side == "F": p = (r.uniform(-0.95, 0.95), -0.55, r.uniform(-0.55, 1.35))
        else: p = ((1.02 if side == "R" else -1.02), r.uniform(-0.45, 0.45), r.uniform(-0.5, 1.3))
        pts.append((*p, r.uniform(0.7, 1.4)))
    m = mesh_obj(C, "FUR_M", ico_mesh("FUR_M", pts, 0.16, cols, 1), (0, 0, 0), fur); m.scale = (1, 0.55, 1)
    leash = mat("#d8342c", 0.5); leash.name = "LU_Leash"


def hide_snow():
    for cn in ("SNOW", "SNOWPROPS", "CLIMB", "GLOBE", "GIANT_ROOM"):
        c = bpy.data.collections.get(cn)
        if not c: continue
        for o in [x for x in list(c.all_objects) if x]:
            o.hide_render = True; o.hide_viewport = True


def build_lucia_world():
    C = coll("LUCIA")
    cat(C)
    roses(C); guitar(C); fx_props(C); statue(C); mayor_kit(C); climbing(C); small(C)
    for i in range(21):
        p = pup(C, f"DG{i}", col=i, s=1.0); p.location = OFF
    return C
