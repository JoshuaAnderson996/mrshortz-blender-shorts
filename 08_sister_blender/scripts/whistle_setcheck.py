import bpy, os, sys, math, traceback
from mathutils import Vector
P = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender/scripts/"
OUT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/10_whistle/frames/setcheck/"; os.makedirs(OUT, exist_ok=True)
G = globals()
try:
    bpy.ops.wm.read_factory_settings(use_empty=True)
    for f in ("my_chars.py", "world_my.py", "world_whistle.py", "anim_core.py"): exec(open(P + f).read(), G)
    build_world(); build_whistle_world()
    bpy.ops.wm.save_as_mainfile(filepath=(os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/10_whistle/WhistleSet.blend")
    sc = bpy.context.scene
    cam = bpy.data.objects.new("TCAM", bpy.data.cameras.new("TCAM")); sc.collection.objects.link(cam); sc.camera = cam
    cam.data.clip_end = 2000
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 33; sc.eevee.taa_render_samples = 8
    views = {"street_north": ((-2, -40, 2.0), (-2, 20, 9), 24), "street_south": ((0, -20, 3.0), (10, -70, 10), 24),
             "hill_close": ((-4, 10, 3), (-4, 60, 14), 28), "dio_wide": ((-760, -380, 80), (-790, 0, 30), 35),
             "dio_close": ((-650, -150, 70), (-715, 0, 50), 35), "kettle": ((99.9, -0.6, 1.4), (99.6, -1.82, 1.05), 35),
             "wires": ((-6, -34, 6.5), (-6, -26, 8.2), 35), "yard": ((12, 198, 2.0), (12, 206, 1.4), 30)}
    # a pup in view for the street shot
    p = bpy.data.objects["PUP_0"]; p.location = (-4, -22, 0.29); p.rotation_euler = (0, 0, math.radians(200)); p.scale = (1.4, 1.4, 1.4)
    for n, (loc, tgt, lens) in views.items():
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.filepath = OUT + n + ".png"; bpy.ops.render.render(write_still=True)
    print("SETCHECK OK")
except Exception:
    traceback.print_exc()
