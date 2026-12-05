"""gremlin_setcheck.py: build (or load) the gremlin set+cast and render check stills of every new set piece.
   blender -b --python 08_sister_blender/scripts/gremlin_setcheck.py -- [--rebuild]"""
import bpy, os, sys, math, time, traceback
from mathutils import Vector
R = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/"
P = R + "08_sister_blender/scripts/"
D = R + "11_gremlin/frames/setcheck"; os.makedirs(D, exist_ok=True)
SETP = R + "11_gremlin/GremlinCast.blend"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G = globals(); t = time.time()
EXTRA = ["Friendly Grin", "Joyous Surprise", "Aghast", "Skeptic", "Nervous", "Concerned", "Absolutely Shocked", "Cheerful Grin", "Default Roblox Face", "Disbelief", "Crying"]
try:
    if os.path.exists(SETP) and "--rebuild" not in argv:
        bpy.ops.wm.open_mainfile(filepath=SETP)
        for f in ("my_chars.py", "world_my.py", "world_whistle.py", "world_gremlin.py"): exec(open(P + f).read(), G)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for f in ("my_chars.py", "world_my.py", "world_whistle.py", "world_gremlin.py"): exec(open(P + f).read(), G)
        for n, spec in CAST.items():
            for f in EXTRA:
                if f not in spec["faces"]: spec["faces"].append(f)
        build_world(); build_gremlin_world(); build_cast()
        bpy.ops.wm.save_as_mainfile(filepath=SETP)
    print("set ready", round(time.time() - t), "s", flush=True)
    sc = bpy.context.scene
    cam = bpy.data.objects.get("CHK_CAM") or bpy.data.objects.new("CHK_CAM", bpy.data.cameras.new("CHK_CAM"))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 1200
    sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 8
    g = bpy.data.objects["GR0"]; g.location = (-0.5, -24.2, 0.29); g.rotation_euler = (0, 0, math.radians(180))
    bpy.data.objects["GR0_ARML"].rotation_euler = (math.radians(70), 0, 0)
    bpy.data.objects["GR1"].location = (-200.0, 16.0, 0.36); bpy.data.objects["GR1"].rotation_euler = (0, 0, math.radians(180))
    for o in bpy.data.objects:
        if o.name.startswith("STU_Spot"): o.data.energy = 400000
        if o.name.startswith("STU_Wash"): o.data.energy = 3000000
    views = {
        "gremlin_cu": ((-0.5, -25.3, 0.62), (-0.5, -24.2, 0.42), 50),
        "gremlin_full": ((-0.2, -26.6, 0.8), (-0.5, -24.2, 0.35), 30),
        "stop": ((-8.0, -32.0, 1.6), (-9.0, -27.6, 1.6), 30),
        "tower": ((48.0, -78.0, 3.0), (48.0, -57.0, 12.0), 22),
        "square": ((-200.0, -30.0, 3.5), (-200.0, 20.0, 10.0), 22),
        "square_s": ((-200.0, 14.0, 4.0), (-200.0, -30.0, 2.0), 24),
        "studio": ((-200.0, -140.0, 60.0), (-200.0, 120.0, 40.0), 24),
        "shelves": ((-140.0, 110.0, 70.0), (-230.0, 200.0, 60.0), 30),
        "insert": ((600.1, -0.9, 1.0), (600.0, 0.0, 1.0), 50),
        "pigeons": ((-5.0, -31.0, 6.8), (-5.4, -25.9, 8.2), 40),
    }
    for k, (loc, tgt, lens) in views.items():
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        if k == "studio":
            bpy.data.objects["SKY_SHEET"].data.shape_keys.key_blocks["K3"].value = 1.0
            next(n for n in sc.world.node_tree.nodes if n.type == "BACKGROUND").inputs["Strength"].default_value = 0.0
            bpy.data.objects["SUN"].data.energy = 0.0
        sc.render.filepath = f"{D}/{k}.png"; bpy.ops.render.render(write_still=True)
    print("DONE setcheck", round(time.time() - t), "s")
except Exception:
    traceback.print_exc()
