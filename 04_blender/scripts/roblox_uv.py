"""
roblox_uv.py — build a UV map "RbxTemplate" on each body part that matches Roblox's classic clothing template
(585 x 559 px). Each polygon is assigned to a template rectangle by its dominant normal (rig space, rest pose; rig
faces +Y), and its vertices are projected into that rectangle.

Template rectangles (x, y, w, h in pixels, origin top-left) — official Roblox layout:
  Torso:     U(231,8,128,64)  R(165,74,64,128)  F(231,74,128,128)  L(361,74,64,128)  B(427,74,128,128)  D(231,204,128,64)
  Right arm/leg: L(19,355) B(85,355) R(151,355) F(217,355) each 64x128;  U(217,289,64,64)  D(217,485,64,64)
  Left  arm/leg: F(308,355) L(374,355) B(440,355) R(506,355) each 64x128; U(308,289,64,64)  D(308,485,64,64)
Shirt template → torso + arms, Pants template → torso + legs (legs use the arm rectangles of the pants image).
"""
import bpy
from mathutils import Vector

W, H = 585.0, 559.0
RECTS = {
    "torso": {"U": (231, 8, 128, 64), "R": (165, 74, 64, 128), "F": (231, 74, 128, 128), "L": (361, 74, 64, 128),
              "B": (427, 74, 128, 128), "D": (231, 204, 128, 64)},
    "right": {"L": (19, 355, 64, 128), "B": (85, 355, 64, 128), "R": (151, 355, 64, 128), "F": (217, 355, 64, 128),
              "U": (217, 289, 64, 64), "D": (217, 485, 64, 64)},
    "left": {"F": (308, 355, 64, 128), "L": (374, 355, 64, 128), "B": (440, 355, 64, 128), "R": (506, 355, 64, 128),
             "U": (308, 289, 64, 64), "D": (308, 485, 64, 64)},
}
PAD = 0.6  # px inset to avoid bleeding


def _uv(rect, s, t):
    x, y, w, h = rect
    s = min(max(s, 0.0), 1.0); t = min(max(t, 0.0), 1.0)
    px = x + PAD + s * (w - 2 * PAD); py = y + PAD + t * (h - 2 * PAD)
    return (px / W, 1.0 - py / H)


def template_uv(obj, arm, kind):
    me = obj.data
    to_rig = arm.matrix_world.inverted() @ obj.matrix_world
    pts = [to_rig @ v.co for v in me.vertices]
    mn = Vector([min(p[i] for p in pts) for i in range(3)]); mx = Vector([max(p[i] for p in pts) for i in range(3)])
    sz = mx - mn
    rot = to_rig.to_3x3().normalized()
    uvl = me.uv_layers.get("RbxTemplate") or me.uv_layers.new(name="RbxTemplate")
    rects = RECTS[kind]
    for poly in me.polygons:
        n = rot @ poly.normal
        ax = max(range(3), key=lambda i: abs(n[i]))
        if ax == 1: face = "F" if n.y > 0 else "B"
        elif ax == 0: face = "R" if n.x > 0 else "L"
        else: face = "U" if n.z > 0 else "D"
        for li in poly.loop_indices:
            p = pts[me.loops[li].vertex_index]
            fx = (p.x - mn.x) / sz.x; fy = (p.y - mn.y) / sz.y; fz = (p.z - mn.z) / sz.z
            if face == "F": s, t = 1 - fx, 1 - fz
            elif face == "B": s, t = fx, 1 - fz
            elif face == "R": s, t = fy, 1 - fz
            elif face == "L": s, t = 1 - fy, 1 - fz
            elif face == "U": s, t = 1 - fx, fy
            else: s, t = 1 - fx, 1 - fy
            uvl.data[li].uv = _uv(rects[face], s, t)
    return uvl


def apply_template_uvs():
    n = 0
    for arm in [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.name.startswith("RIG_")]:
        name = arm.name[4:]
        for part, kind in (("Torso", "torso"), ("RightArm", "right"), ("RightLeg", "right"), ("LeftArm", "left"), ("LeftLeg", "left")):
            o = bpy.data.objects.get(f"{name}_{part}")
            if not o: continue
            if o.data.users > 1: o.data = o.data.copy()
            template_uv(o, arm, kind); n += 1
    for m in bpy.data.materials:
        if "_Rbx" in m.name and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'UVMAP' and nd.uv_map == "Faceless": nd.uv_map = "RbxTemplate"
    return n
