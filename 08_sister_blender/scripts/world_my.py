"""
world_my.py: the sets + props for the sister short in MY kit style (rounded blocky boxes, saturated colours, the
three.js kit's houses/trees/lamps), laid out on the exact coordinates scenes2.py stages on.

    exec(open(SCRIPTS + "/world_my.py").read()); build_world()

Locations (world XY, metres)                     anchors scenes2.py relies on
  STREET / H_Main   home lawn around (0,-18)     lawn top z 0.29, porch top z 0.95 at y -14
  SET_Kitchen       (100, 0)                     counter + sink along y -1.8, open floor x 99.5-102 / y -1.3..1.2
  SET_Class         (200, 0)                     desk-chairs at x 199.1/201.1/202.9, y 1.0/-0.25; board face y -4.79
  SET_School/YARD   (0, 205)                     trash can (5, 203); school front y 218.5, flat roof z 9.51
  SET_Court         (100, 100)                   court floor z 0.20; bench seat at (95.2, 92.95)
  SET_Store         (200, 100)                   aisle y 99.7-101.5; counter x 205.0-205.6; cashier at x 206.35
  SET_Living        (290, -4)                    sofa seat x 287.3-288.1, y -7.4..-5.0 (faces +X)
Props (hidden sources at the origin, shown/copied by scenes): PR_Ball, PR_Backpack, PR_Money, PR_Chips, P_Trash_ROOT/P_Trash,
PIGEONB_ROOT/mesh_0. Lights: SUN + 2 area lights per interior.
"""
import bpy, bmesh, os, math
from mathutils import Vector, Matrix

ROOT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
MYD = os.path.join(ROOT, "07_mychars")
TEX = os.path.join(MYD, "tex")
PROPS = os.path.join(MYD, "props")
KIT = 0.5          # kit studs -> metres for kit-built set pieces (houses, trees, lamps)

_M = {}


def hexc(h):
    h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def mat(c, rough=0.6, emit=0.0, metal=0.0):
    k = (c, rough, emit, metal)
    if k in _M: return _M[k]
    m = bpy.data.materials.new("K_" + c.lstrip("#")); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*hexc(c), 1); b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    if emit:
        b.inputs["Emission Color"].default_value = (*hexc(c), 1); b.inputs["Emission Strength"].default_value = emit
    _M[k] = m
    return m


def tmat(name, tile_m, rough=0.75, tint=None):
    """tiling texture material using world-ish box projection on object coordinates (tile_m metres per tile)."""
    k = ("T", name, tile_m)
    if k in _M: return _M[k]
    m = bpy.data.materials.new(f"KT_{name}_{tile_m}"); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]; b.inputs["Roughness"].default_value = rough
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile_m,) * 3
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, name + ".png"), check_existing=True)
    t.projection = 'BOX'; t.projection_blend = 0.1; t.interpolation = 'Closest' if name in ("grass", "check", "check2", "check_k", "check_s") else 'Linear'
    L.new(tc.outputs["Object"], mp.inputs["Vector"]); L.new(mp.outputs["Vector"], t.inputs["Vector"])
    L.new(t.outputs["Color"], b.inputs["Base Color"])
    _M[k] = m
    return m


def imgmat(fn, emit=0.0):
    m = bpy.data.materials.new("KI_" + fn); m.use_nodes = True; m.use_backface_culling = True
    try: m.use_backface_culling_shadow = False
    except Exception: pass
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(TEX, fn), check_existing=True); t.extension = 'CLIP'
    L.new(t.outputs["Color"], b.inputs["Base Color"])
    if emit: L.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]: p.children.link(c)
    return c


def box(c_, name, size, center, m, bevel=0.04, rot=0.0):
    """rounded box: size (x, y, z) metres, center (x, y, z); m = material; rot = yaw degrees."""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c_.objects.link(o)
    o.location = center; o.rotation_euler = (0, 0, math.radians(rot))
    me.materials.append(m)
    if bevel > 0:
        bv = o.modifiers.new("bevel", 'BEVEL'); bv.width = min(bevel, min(size) * 0.45); bv.segments = 3; bv.limit_method = 'NONE'
    return o


def slab(c_, name, x0, x1, y0, y1, z0, z1, m, bevel=0.02):
    return box(c_, name, (x1 - x0, y1 - y0, z1 - z0), ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), m, bevel)


def cyl(c_, name, r, h, center, m, n=24, r2=None, rot=(0, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=n, radius1=r, radius2=r if r2 is None else r2, depth=h)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); c_.objects.link(o); o.location = center
    o.rotation_euler = [math.radians(a) for a in rot]; me.materials.append(m)
    return o


def plane(c_, name, w, h, center, m, rot=(90, 0, 0)):
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, 0))
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + 0.5, l.vert.co.y / h + 0.5)
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); c_.objects.link(o); o.location = center
    o.rotation_euler = [math.radians(a) for a in rot]; me.materials.append(m)
    return o


def kit(c_, name, glb, loc, yaw=0.0, s=KIT, sz=None):
    """import a kit GLB (front = -Y after import), join it into one object, place it."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(PROPS, glb + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    ms = [o for o in new if o.type == 'MESH']
    others = [o.name for o in new if o.type != 'MESH']
    for o in ms:
        o.data = o.data.copy(); o.data.transform(o.matrix_world); o.parent = None; o.matrix_world = Matrix.Identity(4)
    keep = ms[0]
    if len(ms) > 1:
        with bpy.context.temp_override(active_object=keep, selected_editable_objects=ms, selected_objects=ms):
            bpy.ops.object.join()
    for nm in others:
        if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    keep.name = name
    for cc in list(keep.users_collection): cc.objects.unlink(keep)
    c_.objects.link(keep)
    keep.location = loc; keep.rotation_euler = (0, 0, math.radians(yaw)); keep.scale = sz or (s, s, s)
    return keep


def area(c_, name, loc, size, energy, rot=(0, 0, 0), col=(1, 0.95, 0.88)):
    ld = bpy.data.lights.new(name, 'AREA'); ld.shape = 'RECTANGLE'; ld.size = size[0]; ld.size_y = size[1]
    ld.energy = energy; ld.color = col
    o = bpy.data.objects.new(name, ld); c_.objects.link(o); o.location = loc; o.rotation_euler = [math.radians(a) for a in rot]
    return o


# ======================================================================== sky + sun
def build_sky():
    sc = bpy.context.scene
    w = bpy.data.worlds.get("SKY") or bpy.data.worlds.new("SKY"); sc.world = w; w.use_nodes = True
    N = w.node_tree.nodes; L = w.node_tree.links; N.clear()
    tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Generated"], sp.inputs[0])
    mr = N.new("ShaderNodeMapRange"); mr.inputs["From Min"].default_value = -0.05; mr.inputs["From Max"].default_value = 0.65
    L.new(sp.outputs["Z"], mr.inputs["Value"])
    ramp = N.new("ShaderNodeValToRGB"); L.new(mr.outputs["Result"], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (*hexc("#cfe6ff"), 1); ramp.color_ramp.elements[1].color = (*hexc("#2f7bff"), 1)
    bg = N.new("ShaderNodeBackground"); bg.inputs["Strength"].default_value = 1.0; L.new(ramp.outputs["Color"], bg.inputs["Color"])
    out = N.new("ShaderNodeOutputWorld"); L.new(bg.outputs["Background"], out.inputs["Surface"])
    sun = bpy.data.objects.get("SUN")
    if not sun:
        sun = bpy.data.objects.new("SUN", bpy.data.lights.new("SUN", 'SUN')); sc.collection.objects.link(sun)
    sun.data.energy = 4.2; sun.data.angle = math.radians(3); sun.data.color = (1, 0.95, 0.88)
    sun.rotation_euler = (math.radians(38), 0, math.radians(-30))


# ======================================================================== locations
def build_home():
    C = coll("STREET"); H = coll("H_Main")
    grass, lawn = tmat("grass", 1.2), tmat("grass", 1.2)
    slab(C, "ST_Ground", -70, 70, -80, 25, -0.2, 0.0, grass, 0)
    slab(C, "ST_Lawn", -40, 40, -27.0, -6, 0.0, 0.29, lawn, 0.03)                 # raised front yards, top z 0.29
    slab(C, "ST_Walk", -70, 70, -28.6, -27.0, 0.0, 0.14, mat("#c9c5bb", 0.85), 0.02)
    slab(C, "ST_Road", -70, 70, -36.4, -28.6, -0.05, 0.02, tmat("asphalt", 2.0), 0)
    for i in range(-9, 10):
        slab(C, f"ST_Dash{i}", i * 7 - 1.2, i * 7 + 1.2, -32.6, -32.4, 0.0, 0.025, mat("#f5e9a8"), 0)
    slab(C, "ST_Walk2", -70, 70, -38.0, -36.4, 0.0, 0.14, mat("#c9c5bb", 0.85), 0.02)
    slab(C, "ST_Path", -3.0, -1.0, -27.0, -15.9, 0.0, 0.295, mat("#d8d0c0", 0.85), 0.02)   # front path to the porch
    # Josh-kit houses: our house (yellow) + neighbours; houses across the street face north
    kit(H, "H_Main_House", "house_yel", (-2.0, -9.7, 0.29), 0)
    kit(C, "H_Next_W", "house_blu", (-14.0, -9.0, 0.29), 0); kit(C, "H_Next_E", "house_red", (10.5, -9.0, 0.29), 0)
    kit(C, "H_Next_EE", "house_grn", (23.0, -9.0, 0.29), 0); kit(C, "H_Next_WW", "house_pur", (-26.5, -9.0, 0.29), 0)
    for i, (x, g) in enumerate(((-16, "house_red"), (-3, "house_grn"), (10, "house_blu"), (23, "house_pur"), (-29, "house_yel"))):
        kit(C, f"H_Across_{i}", g, (x, -45.0, 0.0), 180)
    # porch (top 0.95) + two steps down to the lawn
    pm = tmat("wood", 0.6)
    slab(H, "H_Porch", -5.0, 1.0, -15.0, -12.3, 0.29, 0.95, pm, 0.03)
    slab(H, "H_Step1", -3.0, -1.0, -15.45, -15.0, 0.29, 0.73, pm, 0.02)
    slab(H, "H_Step2", -3.0, -1.0, -15.9, -15.45, 0.29, 0.51, pm, 0.02)
    for x in (-4.85, 0.85):
        box(H, f"H_PorchPost{x}", (0.16, 0.16, 2.0), (x, -14.85, 1.95), mat("#ffffff"), 0.03)
    slab(H, "H_PorchRoof", -5.3, 1.3, -15.2, -12.2, 2.95, 3.1, mat("#8a5a2a"), 0.03)
    for x, y, s in ((-8.6, -19.5, 0.95), (7.0, -21.5, 1.05), (-18.5, -18.0, 1.0), (16.5, -20.0, 0.9), (-24, -40.5, 1.0), (19, -41, 1.1)):
        kit(C, f"ST_Tree_{x}", "tree", (x, y, 0.29 if y > -27 else 0.0), 0, KIT * s)
    for x, y in ((-6.3, -12.6), (2.3, -12.6), (-12, -14.0), (8.0, -14.5), (5.5, -12.8)):
        kit(C, f"ST_Bush_{x}", "bush", (x, y, 0.29), 0, KIT * 0.8)
    for x in (-12, 14):
        kit(C, f"ST_Lamp_{x}", "lamp", (x, -27.8, 0.14), 0, KIT * 0.6)
    kit(C, "ST_Car", "car_blu", (8.0, -30.6, 0.02), 90, KIT * 0.42)
    box(C, "ST_MailPost", (0.1, 0.1, 1.0), (1.2, -26.4, 0.79), mat("#7b4a2a"), 0.02)
    box(C, "ST_Mailbox", (0.3, 0.5, 0.3), (1.2, -26.4, 1.36), mat("#2f5fd0"), 0.08)


def build_kitchen():
    C = coll("SET_Kitchen")
    slab(C, "KI_Floor", 97.0, 104.0, -2.2, 3.8, -0.1, 0.0, tmat("check_k", 0.9), 0)
    wp = tmat("paper", 1.4)
    slab(C, "KI_WallS", 97.0, 104.0, -2.35, -2.2, 0.0, 2.8, wp, 0.0)
    slab(C, "KI_WallE", 104.0, 104.15, -2.35, 3.8, 0.0, 2.8, wp, 0.0)
    slab(C, "KI_WallW", 96.85, 97.0, -2.35, 3.8, 0.0, 2.8, wp, 0.0)
    for nm, (x0, x1, y0, y1) in (("S", (97.0, 104.0, -2.2, -2.12)), ("E", (103.92, 104.0, -2.2, 3.8)), ("W", (97.0, 97.08, -2.2, 3.8))):
        slab(C, f"KI_Trim{nm}", x0, x1, y0, y1, 0.0, 0.14, mat("#ffffff"), 0.0)
    # counter run along the south wall, sink at x 101.5
    slab(C, "KI_CounterBody", 97.2, 103.0, -2.2, -1.5, 0.0, 0.86, mat("#7fb7e8"), 0.03)
    slab(C, "KI_CounterTop", 97.15, 103.05, -2.22, -1.45, 0.86, 0.93, mat("#f3f3f0", 0.3), 0.02)
    for i, x in enumerate((97.9, 98.9, 99.9, 100.9, 102.1)):
        box(C, f"KI_Knob{i}", (0.12, 0.04, 0.04), (x, -1.48, 0.72), mat("#e8eef2", 0.3, metal=0.6), 0.01)
    slab(C, "KI_SinkBasin", 101.15, 101.85, -2.05, -1.62, 0.80, 0.935, mat("#b9c0c8", 0.25, metal=0.7), 0.04)
    cyl(C, "KI_Faucet", 0.035, 0.36, (101.5, -2.08, 1.1), mat("#c5ccd4", 0.2, metal=0.8))
    cyl(C, "KI_Spout", 0.03, 0.26, (101.5, -1.97, 1.28), mat("#c5ccd4", 0.2, metal=0.8), rot=(90, 0, 0))
    slab(C, "KI_UpperW", 97.2, 99.8, -2.2, -1.85, 1.55, 2.3, mat("#7fb7e8"), 0.03)
    slab(C, "KI_UpperE", 102.5, 103.0, -2.2, -1.85, 1.55, 2.3, mat("#7fb7e8"), 0.03)
    slab(C, "KI_WinFrame", 100.6, 102.4, -2.22, -2.14, 1.25, 2.25, mat("#ffffff"), 0.02)
    slab(C, "KI_WinGlass", 100.7, 102.3, -2.2, -2.12, 1.35, 2.15, mat("#9ed4f5", 0.1, emit=0.6), 0.0)
    slab(C, "KI_Fridge", 103.2, 103.9, -1.45, -0.6, 0.0, 1.95, mat("#f4f6f8", 0.35), 0.06)
    box(C, "KI_FridgeHandle", (0.04, 0.04, 0.5), (103.18, -0.75, 1.3), mat("#b9c0c8", 0.3, metal=0.6), 0.01)
    # table + chairs (north-east corner; the camera works from the north-west)
    slab(C, "KI_Table", 102.3, 103.7, 1.8, 3.2, 0.7, 0.76, mat("#c98f55"), 0.03)
    for x in (102.4, 103.6):
        for y in (1.9, 3.1):
            box(C, f"KI_TLeg{x}{y}", (0.07, 0.07, 0.7), (x, y, 0.35), mat("#8a5a32"), 0.0)
    for x in (102.65, 103.35):
        slab(C, f"KI_Chair{x}", x - 0.22, x + 0.22, 1.25, 1.7, 0.42, 0.48, mat("#e0574a"), 0.03)
        slab(C, f"KI_ChairB{x}", x - 0.22, x + 0.22, 1.25, 1.32, 0.48, 0.95, mat("#e0574a"), 0.02)
    kit(C, "KI_Cereal", "cereal", (98.3, -1.85, 0.93), 0, 0.17)
    kit(C, "KI_Bowl", "bowl", (98.9, -1.8, 0.93), 0, 0.2)
    cyl(C, "KI_LampShade", 0.28, 0.22, (100.4, 0.3, 2.45), mat("#ffe3a0", emit=2.0), r2=0.12)
    area(C, "LT_KitA", (100.4, 0.8, 2.7), (3.0, 3.0), 30)
    area(C, "LT_KitB", (99.0, 3.2, 1.9), (2.0, 1.5), 18, rot=(70, 0, 180))


def build_class():
    C = coll("SET_Class")
    slab(C, "CL_Floor", 196.5, 205.5, -5.0, 4.5, -0.1, 0.0, tmat("wood", 0.7), 0)
    wm = tmat("classwall", 1.4)
    slab(C, "CL_WallS", 196.5, 205.5, -5.15, -5.0, 0.0, 3.0, wm, 0)
    slab(C, "CL_WallE", 205.5, 205.65, -5.15, 4.5, 0.0, 3.0, wm, 0)
    slab(C, "CL_WallW", 196.35, 196.5, -5.15, 4.5, 0.0, 3.0, wm, 0)
    slab(C, "CL_TrimS", 196.5, 205.5, -5.0, -4.92, 0.0, 0.3, mat("#8a5a32"), 0)
    # chalkboard: face at y -4.79 (chalk strokes sit at y -4.76)
    slab(C, "CL_BoardFrame", 197.7, 204.1, -4.98, -4.86, 0.85, 2.55, mat("#8a5a32"), 0.02)
    slab(C, "CL_Board", 197.8, 204.0, -4.86, -4.79, 0.92, 2.48, mat("#2c6b50", 0.85), 0.0)
    slab(C, "CL_Ledge", 197.8, 204.0, -4.86, -4.7, 0.86, 0.9, mat("#8a5a32"), 0.0)
    plane(C, "CL_MathSign", 1.2, 0.4, (200.9, -4.97, 2.8), imgmat("sign_math.png"), rot=(90, 0, 0))
    # teacher desk (east of the board)
    slab(C, "CL_TDesk", 202.9, 204.5, -3.75, -2.95, 0.0, 0.74, mat("#a9713d"), 0.03)
    slab(C, "CL_TDeskTop", 202.85, 204.55, -3.8, -2.9, 0.74, 0.79, mat("#c28a50"), 0.02)
    kit(C, "CL_Apple", "bush", (203.2, -3.35, 0.79), 0, 0.04)
    # student desk-chairs: students face south (-Y); chair seat centred on the seat point, desk in front
    seats = [(x, y) for y in (1.0, -0.25, 2.25) for x in (199.1, 201.1, 202.9)]
    for i, (x, y) in enumerate(seats):
        slab(C, f"CL_Seat{i}", x - 0.24, x + 0.24, y - 0.22, y + 0.24, 0.40, 0.45, mat("#4a7fd0"), 0.03)
        slab(C, f"CL_Back{i}", x - 0.24, x + 0.24, y + 0.24, y + 0.3, 0.45, 0.95, mat("#4a7fd0"), 0.02)
        for dx in (-0.2, 0.2):
            for dy in (-0.18, 0.26):
                box(C, f"CL_SLeg{i}{dx}{dy}", (0.04, 0.04, 0.40), (x + dx, y + dy, 0.2), mat("#7d8896"), 0.0)
        slab(C, f"CL_Desk{i}", x - 0.4, x + 0.4, y - 0.82, y - 0.36, 0.68, 0.73, mat("#d9a86a"), 0.02)
        for dx in (-0.35, 0.35):
            for dy in (-0.78, -0.4):
                box(C, f"CL_DLeg{i}{dx}{dy}", (0.04, 0.04, 0.68), (x + dx, y + dy, 0.34), mat("#7d8896"), 0.0)
    # wall decor: windows on the east wall, posters, clock
    for y in (-2.0, 1.5):
        slab(C, f"CL_WinF{y}", 205.42, 205.5, y - 0.9, y + 0.9, 1.0, 2.4, mat("#ffffff"), 0.02)
        slab(C, f"CL_WinG{y}", 205.38, 205.46, y - 0.8, y + 0.8, 1.1, 2.3, mat("#9ed4f5", 0.1, emit=0.7), 0)
    for i, c in enumerate(("#e74c3c", "#f1c40f", "#3498db")):
        slab(C, f"CL_Poster{i}", 196.5, 196.56, -2.5 + i * 1.6, -1.6 + i * 1.6, 1.4, 2.2, mat(c), 0.0)
    cyl(C, "CL_Clock", 0.25, 0.05, (198.6, -4.95, 2.75), mat("#ffffff"), rot=(90, 0, 0))
    area(C, "LT_ClassA", (200.6, -1.0, 2.9), (4.0, 3.0), 110)
    area(C, "LT_ClassB", (200.9, 3.8, 1.8), (3.0, 1.5), 50, rot=(70, 0, 180))


def trash_can(C):
    root = bpy.data.objects.get("P_Trash_ROOT") or bpy.data.objects.new("P_Trash_ROOT", None)
    if root.name not in C.objects: C.objects.link(root)
    me = bpy.data.meshes.new("P_Trash"); bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=32, radius1=0.52, radius2=0.58, depth=1.08)
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, 0, 0.54))
    # bottom disc + thick rim
    b2 = bmesh.ops.create_circle(bm, cap_ends=True, segments=32, radius=0.52)
    bmesh.ops.translate(bm, verts=b2["verts"], vec=(0, 0, 0.02))
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new("P_Trash", me); C.objects.link(o); o.parent = root
    me.materials.append(mat("#3f8f5a", 0.5, metal=0.3))
    sol = o.modifiers.new("thick", 'SOLIDIFY'); sol.thickness = 0.04
    rim = cyl(C, "P_TrashRim", 0.6, 0.06, (0, 0, 1.08), mat("#2f6b45", 0.5, metal=0.3)); rim.parent = root
    for i in range(4):
        a = i * math.pi / 2
        r = box(C, f"P_TrashRib{i}", (0.06, 0.04, 1.0), (math.cos(a) * 0.56, math.sin(a) * 0.56, 0.54), mat("#2f6b45"), 0.01); r.parent = root
        r.rotation_euler = (0, 0, a)
    root.location = (5.0, 203.0, 0.0); root.scale = (1, 1, 1)
    return root


def build_school():
    C = coll("SET_School"); Y = coll("YARD")
    slab(Y, "YA_Grass", -45, 45, 185, 245, -0.2, 0.0, tmat("grass", 1.2), 0)
    slab(Y, "YA_Asphalt", -20, 20, 193, 218.5, -0.05, 0.005, tmat("asphalt", 2.0), 0)
    for i, (x0, y0) in enumerate(((-9, 196), (-6, 196), (-9, 199), (-6, 199))):        # four-square court
        for (a, b, c, d) in ((x0, x0 + 3, y0, y0 + 0.08), (x0, x0 + 0.08, y0, y0 + 3)):
            slab(Y, f"YA_Line{i}{a}{c}", a, b, c, d, 0.004, 0.012, mat("#f5f2e6"), 0)
    # school building: brick box, flat roof at 9.51, parapet on sides/back only (Sister flies in over the front)
    slab(C, "SC_Body", -14, 14, 218.5, 230, 0.0, 9.51, tmat("brick", 1.2), 0.02)
    slab(C, "SC_RoofCap", -14.1, 14.1, 218.4, 230.1, 9.41, 9.51, mat("#d8ccb0", 0.8), 0.0)
    slab(C, "SC_RoofTop", -13.9, 13.9, 218.6, 229.9, 9.505, 9.512, mat("#8d8f94", 0.9), 0)
    for nm, (a, b, c, d) in (("W", (-14.1, -13.8, 218.4, 230.1)), ("E", (13.8, 14.1, 218.4, 230.1)), ("N", (-14.1, 14.1, 229.8, 230.1))):
        slab(C, f"SC_Parapet{nm}", a, b, c, d, 9.51, 9.85, mat("#d8ccb0", 0.8), 0.01)
    slab(C, "SC_Band", -14.05, 14.05, 218.42, 218.5, 4.6, 4.85, mat("#e6dcc4"), 0)
    for row, z in enumerate((2.3, 7.0)):
        for x in (-11, -7.5, -4, 4, 7.5, 11):
            slab(C, f"SC_WinF{row}{x}", x - 1.1, x + 1.1, 218.38, 218.5, z - 1.0, z + 1.0, mat("#ffffff"), 0.02)
            slab(C, f"SC_WinG{row}{x}", x - 0.95, x + 0.95, 218.34, 218.42, z - 0.85, z + 0.85, mat("#9ed4f5", 0.1), 0)
    slab(C, "SC_DoorFrame", -1.6, 1.6, 218.36, 218.5, 0.0, 2.9, mat("#e6dcc4"), 0.02)
    for x in (-0.75, 0.75):
        slab(C, f"SC_Door{x}", x - 0.7, x + 0.7, 218.32, 218.4, 0.05, 2.7, mat("#2f5fd0"), 0.02)
    plane(C, "SC_Sign", 5.0, 1.07, (0, 218.3, 3.65), imgmat("sign_school.png"), rot=(90, 0, 0))
    slab(C, "SC_Steps", -2.5, 2.5, 217.6, 218.5, 0.0, 0.15, mat("#cfc7b8"), 0.02)
    cyl(C, "SC_FlagPole", 0.06, 8.0, (-17.0, 216.0, 4.0), mat("#c5ccd4", 0.3, metal=0.7))
    box(C, "SC_Flag", (1.4, 0.03, 0.9), (-16.25, 216.0, 7.4), mat("#e23b3b"), 0.0)
    trash_can(C)
    # yard furniture away from the action
    for x in (-12.0, 13.0):
        slab(Y, f"YA_Bench{x}", x - 1.2, x + 1.2, 195.6, 196.0, 0.4, 0.46, mat("#c98f55"), 0.02)
        slab(Y, f"YA_BenchB{x}", x - 1.2, x + 1.2, 196.0, 196.08, 0.46, 0.9, mat("#c98f55"), 0.02)
        for dx in (-1.0, 1.0): box(Y, f"YA_BLeg{x}{dx}", (0.08, 0.35, 0.4), (x + dx, 195.85, 0.2), mat("#39424e"), 0.0)
    for x in (-19.5, 19.5):
        for y in range(193, 219, 3):
            box(Y, f"YA_FPost{x}{y}", (0.07, 0.07, 1.4), (x, y, 0.7), mat("#7d8896"), 0.0)
        slab(Y, f"YA_FRail{x}", x - 0.03, x + 0.03, 193, 218, 1.35, 1.42, mat("#7d8896"), 0)
    for x, y, s in ((-24, 222, 1.1), (23, 221, 1.0), (-26, 205, 1.0), (25, 200, 1.2), (-22, 190, 0.9)):
        kit(Y, f"YA_Tree{x}{y}", "tree", (x, y, 0), 0, KIT * s)
    for i, x in enumerate((-30, -17, -4, 9, 22, 35)):       # houses + trees south of the yard (firefighter shot looks south)
        kit(Y, f"YA_House{i}", ("house_red", "house_blu", "house_grn", "house_yel", "house_pur", "house_red")[i], (x, 180.0, 0.0), 180)
        kit(Y, f"YA_STree{i}", "tree", (x + 6.5, 184.0, 0.0), 0, KIT * 0.9)
    fire_truck(Y, (-5.2, 207.2, 0.0), 0)


def fire_truck(C, loc, yaw):
    g = []
    red, chrome = mat("#d8342c", 0.35), mat("#c5ccd4", 0.25, metal=0.7)
    g.append(box(C, "FT_Body", (6.6, 2.3, 1.9), (0, 0, 1.5), red, 0.15))
    g.append(box(C, "FT_Cab", (2.0, 2.3, 1.2), (2.6, 0, 3.0), red, 0.15))
    g.append(box(C, "FT_Wind", (0.06, 2.0, 0.8), (3.62, 0, 3.0), mat("#a8dcf7", 0.1), 0.02))
    g.append(box(C, "FT_Stripe", (6.62, 2.32, 0.18), (0, 0, 1.2), mat("#f5f2e6"), 0.0))
    g.append(box(C, "FT_Ladder", (5.0, 0.8, 0.12), (-0.7, 0, 2.55), chrome, 0.02))
    g.append(box(C, "FT_Siren", (0.5, 1.4, 0.2), (2.6, 0, 3.7), mat("#ff3b3b", emit=1.5), 0.05))
    for x in (-2.2, 2.2):
        for y in (-1.15, 1.15):
            g.append(cyl(C, f"FT_Wheel{x}{y}", 0.55, 0.4, (x, y, 0.55), mat("#1f1f22", 0.8), rot=(90, 0, 0)))
            g.append(cyl(C, f"FT_Hub{x}{y}", 0.25, 0.42, (x, y, 0.55), chrome, rot=(90, 0, 0)))
    root = bpy.data.objects.new("FT_ROOT", None); C.objects.link(root)
    for o in g: o.parent = root
    root.location = loc; root.rotation_euler = (0, 0, math.radians(yaw))


def build_court():
    C = coll("SET_Court")
    slab(C, "CO_Grass", 80, 120, 80, 120, -0.2, 0.0, tmat("grass", 1.2), 0)
    slab(C, "CO_Floor", 91.5, 108.5, 90.5, 108.5, 0.0, 0.2, tmat("court", 1.6), 0.02)
    w = mat("#ffffff", 0.7)
    for nm, (a, b, c, d) in (("S", (92.3, 107.7, 91.2, 91.3)), ("N", (92.3, 107.7, 107.7, 107.8)), ("W", (92.3, 92.4, 91.2, 107.8)),
                             ("E", (107.6, 107.7, 91.2, 107.8)), ("Mid", (92.3, 107.7, 99.45, 99.55))):
        slab(C, f"CO_Line{nm}", a, b, c, d, 0.2, 0.206, w, 0)
    slab(C, "CO_Key", 98.2, 101.8, 103.0, 107.7, 0.2, 0.204, mat("#c94a3a", 0.7), 0)
    ring = bpy.data.meshes.new("CO_Circle"); bm = bmesh.new()
    bmesh.ops.create_circle(bm, segments=48, radius=1.8); bm.to_mesh(ring); bm.free()
    o = bpy.data.objects.new("CO_Circle", ring); C.objects.link(o); o.location = (100, 99.5, 0.205)
    o.modifiers.new("w", 'WIREFRAME').thickness = 0.08; ring.materials.append(w)
    # hoop on the north end, facing south
    cyl(C, "CO_Pole", 0.1, 3.4, (100, 108.6, 1.9), mat("#39424e", 0.4, metal=0.5))
    box(C, "CO_Arm", (0.12, 0.8, 0.12), (100, 108.25, 3.4), mat("#39424e"), 0.0)
    box(C, "CO_Board", (1.8, 0.06, 1.1), (100, 107.85, 3.6), mat("#ffffff", 0.3), 0.02)
    box(C, "CO_BoardSq", (0.6, 0.07, 0.45), (100, 107.83, 3.4), mat("#e0574a"), 0.0)
    rim = bpy.data.meshes.new("CO_Rim"); bm = bmesh.new()
    bmesh.ops.create_circle(bm, segments=32, radius=0.23); bm.to_mesh(rim); bm.free()
    o = bpy.data.objects.new("CO_Rim", rim); C.objects.link(o); o.location = (100, 107.55, 3.05)
    o.modifiers.new("w", 'WIREFRAME').thickness = 0.03; rim.materials.append(mat("#f58a25", 0.4))
    # team bench by the south-west corner: seat along X at y 92.95, back on the north side
    bm_ = mat("#2f5fd0", 0.5)
    slab(C, "CO_BenchSeat", 93.8, 96.6, 92.73, 93.17, 0.6, 0.66, bm_, 0.02)
    slab(C, "CO_BenchBack", 93.8, 96.6, 93.17, 93.25, 0.66, 1.15, bm_, 0.02)
    for x in (94.0, 96.4):
        box(C, f"CO_BLeg{x}", (0.08, 0.4, 0.4), (x, 92.95, 0.4), mat("#39424e"), 0.0)
    slab(C, "CO_Cooler2", 96.9, 97.4, 92.75, 93.2, 0.2, 0.62, mat("#e23b3b"), 0.05)
    # fence on the west, north and east sides
    for x in (91.0, 109.0):
        for y in range(90, 110, 2):
            box(C, f"CO_FP{x}{y}", (0.07, 0.07, 3.0), (x, y, 1.5), mat("#7d8896"), 0.0)
        slab(C, f"CO_FR{x}", x - 0.03, x + 0.03, 90, 109, 2.95, 3.02, mat("#7d8896"), 0)
        plane(C, f"CO_FN{x}", 19, 2.9, (x, 99.5, 1.5), mat("#9aa3ad", 0.8), rot=(90, 0, 90)).modifiers.new("w", 'WIREFRAME').thickness = 0.015
    for x in range(91, 110, 2):
        box(C, f"CO_FPn{x}", (0.07, 0.07, 3.0), (x, 109.0, 1.5), mat("#7d8896"), 0.0)
    for x, y, s in ((86, 112, 1.1), (113, 111, 1.0), (85, 96, 0.9), (114, 95, 1.1)):
        kit(C, f"CO_Tree{x}{y}", "tree", (x, y, 0), 0, KIT * s)


def build_store():
    C = coll("SET_Store")
    slab(C, "SR_Floor", 192.5, 207.5, 96.0, 103.5, -0.1, 0.0, tmat("check_s", 0.8), 0)
    wm = mat("#f0c35a", 0.8)
    slab(C, "SR_WallN", 192.5, 207.5, 103.5, 103.65, 0.0, 3.2, wm, 0)
    slab(C, "SR_WallE", 207.5, 207.65, 96.0, 103.65, 0.0, 3.2, wm, 0)
    slab(C, "SR_WallW", 192.35, 192.5, 96.0, 103.65, 0.0, 3.2, wm, 0)
    slab(C, "SR_WallS_W", 192.35, 198.0, 95.85, 96.0, 0.0, 3.2, wm, 0)
    slab(C, "SR_WallS_E", 200.2, 207.65, 95.85, 96.0, 0.0, 3.2, wm, 0)
    slab(C, "SR_WallS_Top", 198.0, 200.2, 95.85, 96.0, 2.3, 3.2, wm, 0)
    for x0, x1 in ((193.0, 197.4), (200.8, 206.8)):
        slab(C, f"SR_Win{x0}", x0, x1, 95.8, 96.05, 0.8, 2.5, mat("#bfe8ff", 0.1, emit=0.9), 0.0)
    slab(C, "SR_Door", 198.0, 200.2, 95.9, 95.95, 0.0, 2.3, mat("#bfe8ff", 0.1, emit=0.9), 0.0)
    slab(C, "SR_Trim", 192.5, 207.5, 103.42, 103.5, 0.0, 0.25, mat("#1f9a8a"), 0)
    plane(C, "SR_Sign", 4.4, 0.8, (199.0, 103.42, 2.65), imgmat("sign_mart.png"), rot=(90, 0, 0))   # faces -Y (into the store), reads left-to-right
    cols = ["#d8342c", "#2f7fd0", "#2fa35a", "#f2c230", "#8a4fb5", "#f58a25", "#ff7fb0"]
    def shelf(nm, x0, x1, y0, y1):
        slab(C, nm, x0, x1, y0, y1, 0.0, 1.6, mat("#f3efe4"), 0.03)
        k = 0
        for side, yy in ((-1, y0 - 0.12), (1, y1 + 0.12)):
            for lvl, z in enumerate((0.25, 0.75, 1.25)):
                x = x0 + 0.15
                while x < x1 - 0.35:
                    w_ = 0.22 + (k % 3) * 0.06; h_ = 0.28 + (k % 4) * 0.04
                    slab(C, f"{nm}_P{k}", x, x + w_, yy - 0.11, yy + 0.11, z, z + h_, mat(cols[k % len(cols)], 0.5), 0.02)
                    x += w_ + 0.05; k += 1
    shelf("SR_ShelfA", 193.2, 201.3, 98.6, 99.3)           # between the front strip and the main aisle
    shelf("SR_ShelfB", 193.2, 203.0, 102.0, 102.7)         # north of the aisle
    # counter (cashier behind it at x 206.35)
    slab(C, "SR_Counter", 205.0, 205.6, 99.7, 101.5, 0.0, 0.9, mat("#1f9a8a"), 0.03)
    slab(C, "SR_CounterTop", 204.95, 205.65, 99.65, 101.55, 0.9, 0.95, mat("#333333", 0.4), 0.01)
    slab(C, "SR_Register", 205.1, 205.5, 101.05, 101.4, 0.95, 1.2, mat("#444444", 0.4), 0.03)
    slab(C, "SR_RegScreen", 205.05, 205.1, 101.1, 101.35, 1.1, 1.25, mat("#7dff9a", emit=1.0), 0.0)
    slab(C, "SR_BackShelf", 207.0, 207.5, 99.0, 103.0, 0.0, 2.0, mat("#f3efe4"), 0.03)
    for i, z in enumerate((0.6, 1.1, 1.6)):
        for j, y in enumerate((99.3, 100.1, 100.9, 101.7, 102.5)):
            slab(C, f"SR_BS{i}{j}", 206.85, 207.0, y - 0.3, y + 0.3, z, z + 0.3, mat(cols[(i * 5 + j) % len(cols)], 0.5), 0.02)
    for y in (97.0, 102.0):
        slab(C, f"SR_Fridge{y}", 192.5, 193.1, y - 0.9, y + 0.9, 0.0, 2.1, mat("#e8eef2", 0.3), 0.04)
        slab(C, f"SR_FridgeG{y}", 193.1, 193.14, y - 0.8, y + 0.8, 0.2, 1.95, mat("#bfe8ff", 0.1, emit=0.5), 0.0)
    area(C, "LT_StoreA", (199.5, 100.0, 3.0), (6.0, 3.0), 60)
    area(C, "LT_StoreB", (204.5, 97.2, 2.0), (2.5, 1.5), 20, rot=(70, 0, 30))


def build_living():
    C = coll("SET_Living")
    slab(C, "LV_Floor", 285.8, 295.0, -11.0, 3.0, -0.1, 0.0, tmat("wood", 0.7), 0)
    wp = tmat("greenpaper", 1.4)
    slab(C, "LV_WallW", 285.65, 285.8, -11.0, 3.0, 0.0, 4.6, wp, 0)
    slab(C, "LV_WallN", 285.65, 295.0, 3.0, 3.15, 0.0, 4.6, wp, 0)
    slab(C, "LV_WallS", 285.65, 295.0, -11.15, -11.0, 0.0, 4.6, wp, 0)
    slab(C, "LV_Rug", 287.0, 292.6, -8.6, -3.4, 0.0, 0.012, mat("#d98a6a", 0.95), 0)
    # sofa facing +X: seat x 287.3-288.1, y -7.4..-5.0 (Sister/Grandma sit at x 287.65)
    sb = mat("#4a7fb5", 0.7); sc_ = mat("#5a92c8", 0.7)
    slab(C, "LV_SofaBase", 287.0, 288.15, -7.65, -4.75, 0.0, 0.32, sb, 0.06)
    slab(C, "LV_SofaSeat", 287.3, 288.15, -7.4, -5.0, 0.32, 0.45, sc_, 0.06)
    slab(C, "LV_SofaBack", 286.95, 287.35, -7.65, -4.75, 0.3, 1.0, sb, 0.08)
    for y0, y1 in ((-7.65, -7.4), (-5.0, -4.75)):
        slab(C, f"LV_SofaArm{y0}", 287.0, 288.15, y0, y1, 0.3, 0.68, sb, 0.06)
    slab(C, "LV_Pillow", 287.38, 287.5, -7.3, -6.95, 0.45, 0.8, mat("#f2c230", 0.8), 0.06)
    slab(C, "LV_Table", 289.65, 290.15, -6.45, -5.55, 0.38, 0.43, mat("#a8693a"), 0.03)
    for x in (289.7, 290.1):
        for y in (-6.4, -5.6):
            box(C, f"LV_TLeg{x}{y}", (0.05, 0.05, 0.38), (x, y, 0.19), mat("#8a5229"), 0.0)
    kit(C, "LV_Bowl", "bowl", (289.9, -6.1, 0.43), 0, 0.16)
    # bookcase, frames, lamp, window
    slab(C, "LV_Bookcase", 285.8, 286.2, -1.5, 0.6, 0.0, 2.0, mat("#7b4a2a"), 0.03)
    cols = ["#d8342c", "#2f7fd0", "#2fa35a", "#f2c230", "#8a4fb5"]
    for lvl, z in enumerate((0.15, 0.6, 1.05, 1.5)):
        y = -1.4; k = 0
        while y < 0.4:
            slab(C, f"LV_Book{lvl}_{k}", 285.85, 286.15, y, y + 0.12, z, z + 0.32, mat(cols[(lvl + k) % 5], 0.6), 0.01); y += 0.15; k += 1
    for i, (y, c) in enumerate(((-8.0, "#9ed4f5"), (-6.0, "#f7a45a"), (-4.0, "#a3d68b"))):
        slab(C, f"LV_Frame{i}", 285.8, 285.86, y - 0.45, y + 0.45, 1.35, 2.0, mat("#ffffff"), 0.01)
        slab(C, f"LV_Pic{i}", 285.86, 285.88, y - 0.38, y + 0.38, 1.42, 1.93, mat(c, 0.6), 0.0)
    cyl(C, "LV_LampPole", 0.03, 1.6, (286.3, -9.2, 0.8), mat("#777777", 0.4, metal=0.5))
    cyl(C, "LV_LampShade", 0.3, 0.35, (286.3, -9.2, 1.7), mat("#ffe3a0", emit=1.5), r2=0.18)
    slab(C, "LV_WinF", 288.5, 291.5, 2.9, 3.0, 1.0, 2.4, mat("#ffffff"), 0.02)
    slab(C, "LV_WinG", 288.65, 291.35, 2.86, 2.94, 1.1, 2.3, mat("#9ed4f5", 0.1, emit=0.8), 0)
    kit(C, "LV_Plant", "bush", (294.2, 2.3, 0), 0, 0.3)
    area(C, "LT_LivA", (290.0, -5.0, 2.8), (4.0, 4.0), 110)
    area(C, "LT_LivB", (293.5, -5.5, 1.8), (2.0, 2.0), 45, rot=(0, -70, 0))


# ======================================================================== props
def single(name, parts, C):
    """join meshes `parts` into one object `name` at the origin (bevels applied first: join drops other objects' modifiers)."""
    for o in parts:
        if o.modifiers.get("bevel"):
            with bpy.context.temp_override(object=o, active_object=o, selected_editable_objects=[o], selected_objects=[o]):
                bpy.ops.object.modifier_apply(modifier="bevel")
    keep = parts[0]
    if len(parts) > 1:
        with bpy.context.temp_override(active_object=keep, selected_editable_objects=parts, selected_objects=parts):
            bpy.ops.object.join()
    keep.name = name; keep.data.name = name
    return keep


def build_props():
    C = coll("PROPS")
    # sizes are in "studs": held copies inherit the rig scale (0.27 x char scale), see post_fix_my()
    b = cyl(C, "tmpBall", 0.5, 1.0, (0, 0, 0), mat("#f58a25", 0.6), n=32)
    bpy.data.objects.remove(b, do_unlink=True)
    me = bpy.data.meshes.new("PR_Ball"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=32, v_segments=16, radius=0.5); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ball = bpy.data.objects.new("PR_Ball", me); C.objects.link(ball); me.materials.append(mat("#f58a25", 0.6)); me.materials.append(mat("#222222", 0.6))
    for p in me.polygons:                                  # black seams
        c = p.center
        if abs(c.x) < 0.04 or abs(c.z) < 0.04: p.material_index = 1
    # backpack
    parts = [box(C, "bp1", (1.1, 0.55, 1.4), (0, 0, 0), mat("#2f7fd0"), 0.18), box(C, "bp2", (0.8, 0.25, 0.6), (0, -0.35, -0.25), mat("#2560b0"), 0.1),
             box(C, "bp3", (0.12, 0.2, 1.2), (-0.32, 0.35, 0.0), mat("#222222"), 0.04), box(C, "bp4", (0.12, 0.2, 1.2), (0.32, 0.35, 0.0), mat("#222222"), 0.04)]
    single("PR_Backpack", parts, C)
    # money bag (kit), 1 object
    mb = kit(C, "PR_Money", "moneybag", (0, 0, -0.9), 0, 0.6)
    bpy.context.view_layer.update(); mb.data.transform(mb.matrix_world); mb.matrix_world = Matrix.Identity(4)
    # chips: one big pillow bag
    parts = [box(C, "ch1", (1.0, 0.3, 1.3), (0, 0, 0), mat("#f2c230", 0.4), 0.14), box(C, "ch2", (0.8, 0.32, 0.45), (0, 0, 0.05), mat("#d8342c", 0.4), 0.08),
             box(C, "ch3", (1.02, 0.18, 0.12), (0, 0, 0.66), mat("#c9a020", 0.4), 0.03)]
    single("PR_Chips", parts, C)
    for n in ("PR_Ball", "PR_Backpack", "PR_Money", "PR_Chips"):
        o = bpy.data.objects[n]; o.location = (0, 0, -50); o.hide_render = True; o.hide_viewport = True
    # pigeon (kit), root + mesh_0
    pc = coll("PIGEON_B")
    root = bpy.data.objects.get("PIGEONB_ROOT") or bpy.data.objects.new("PIGEONB_ROOT", None)
    if root.name not in pc.objects: pc.objects.link(root)
    pg = kit(pc, "mesh_0", "pigeon", (0, 0, 0), 180, 0.22)   # kit front -Y; turned to face +Y like the rigs
    pg.parent = root; root["z0"] = 0.01; root.location = (0, 900, 0)
    coll("PIGEON_A")


def build_world():
    sc = bpy.context.scene
    build_sky(); build_home(); build_kitchen(); build_class(); build_school(); build_court(); build_store(); build_living(); build_props()
    sc.render.engine = 'BLENDER_EEVEE'
    try:
        sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception as e:
        print("look", e)
    sc.render.fps = 24; sc.render.resolution_x = 1440; sc.render.resolution_y = 2560
