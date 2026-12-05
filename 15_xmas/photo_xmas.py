"""photo_xmas.py: render the three family photos (Dad, Mom, Grandma - never Max) into 15_xmas/tex/photo{0,1,2}.png
   blender -b 14_snow/SnowCast.blend --python 15_xmas/photo_xmas.py"""
import bpy, math, os
from mathutils import Vector
R = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))) + "/"
OUT = R + "15_xmas/tex/"
sc = bpy.context.scene
for o in bpy.data.objects:
    if o.name.startswith("RIG_"): o.location = (0, 900, -50)
def put(n, x, y, z, yaw, face):
    a = bpy.data.objects["RIG_" + n]; a.location = (x, y, z); a.rotation_euler = (0, 0, math.radians(yaw))
    names = a["faces"].split(","); a["face"] = names.index(face) if face in names else 0
cam = bpy.data.objects.get("PHOTO_CAM") or bpy.data.objects.new("PHOTO_CAM", bpy.data.cameras.new("PHOTO_CAM"))
if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
sc.camera = cam; cam.data.sensor_width = 36; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.clip_end = 2000
def aim(loc, tgt, lens):
    cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
sc.render.resolution_x = 640; sc.render.resolution_y = 480; sc.render.resolution_percentage = 100
sc.eevee.taa_render_samples = 32
for nm in ("Coach_Acc_607702162",):
    if bpy.data.objects.get(nm): bpy.data.objects[nm].hide_render = True
SHOTS = [
  ([("Dad", 289.0, -6.95, 0, -90, "Friendly Grin"), ("Teacher", 289.0, -6.1, 0, -90, "Friendly Smile"), ("Grandma", 289.0, -5.25, 0, -90, "Optimist")],
   (292.6, -6.1, 1.25), (289.0, -6.1, 1.05), 30),
  ([("Dad", -3.4, -13.7, 0.95, 180, "Joyous Surprise"), ("Teacher", -2.2, -13.7, 0.95, 180, "Friendly Smile")],
   (-2.8, -19.3, 1.9), (-2.8, -13.7, 1.75), 34),
  ([("Teacher", 100.05, 0.6, 0, 8, "Cheerful Grin"), ("Dad", 100.85, 0.5, 0, 0, "Friendly Grin"), ("Grandma", 101.65, 0.6, 0, -8, "Friendly Smile")],
   (100.85, 3.6, 1.25), (100.85, 0.6, 1.05), 26),
]
for i, (cast, loc, tgt, lens) in enumerate(SHOTS):
    for o in bpy.data.objects:
        if o.name.startswith("RIG_"): o.location = (0, 900, -50)
    for c in cast: put(*c)
    aim(loc, tgt, lens); sc.frame_set(1)
    sc.render.filepath = OUT + f"photo{i}.png"; bpy.ops.render.render(write_still=True)
# info for Santa
co = bpy.data.objects["RIG_Coach"]
for c in co.children_recursive:
    if c.type == 'MESH':
        for m in c.data.materials:
            if m and m.node_tree:
                b = m.node_tree.nodes.get("Principled BSDF")
                if b: print("MAT", c.name, m.name, tuple(round(v, 2) for v in b.inputs["Base Color"].default_value))
        lo = [Vector(v) for v in c.bound_box]
        print("BB", c.name, [round(min(p[i] for p in lo), 2) for i in range(3)], [round(max(p[i] for p in lo), 2) for i in range(3)], c.parent_type, c.parent_bone)
print("PHOTOS DONE")
