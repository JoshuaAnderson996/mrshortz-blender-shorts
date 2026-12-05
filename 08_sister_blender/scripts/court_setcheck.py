"""court_setcheck.py: build CourtCast.blend (world + court world + cast) and render check stills.
   blender -b --python 08_sister_blender/scripts/court_setcheck.py -- [--rebuild]"""
import bpy, os, sys, math, time, traceback
from mathutils import Vector
R = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/"
P = R + "08_sister_blender/scripts/"
D = R + "12_court/frames/setcheck"; os.makedirs(D, exist_ok=True)
SETP = R + "12_court/CourtCast.blend"
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
G = globals(); t = time.time()
EXTRA = ["Know It All Grin", "Smug", "Sly Guy Face", "Daring", "Super Happy Joy", "Laughing Fun Face", "Sad", "Embarrassed", "Meanie", "Mildly Irritated Face", "Awkward Grin", "Friendly Grin", "Joyous Surprise", "Aghast", "Skeptic", "Nervous", "Concerned", "Absolutely Shocked", "Cheerful Grin", "Default Roblox Face", "Disbelief", "Crying"]
try:
    for f in ("my_chars.py", "world_my.py", "world_whistle.py", "world_gremlin.py", "world_court.py"): exec(open(P + f).read(), G)
    if os.path.exists(SETP) and "--rebuild" not in argv:
        bpy.ops.wm.open_mainfile(filepath=SETP)
        for f in ("my_chars.py", "world_my.py", "world_whistle.py", "world_gremlin.py", "world_court.py"): exec(open(P + f).read(), G)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        for f in ("my_chars.py", "world_my.py", "world_whistle.py", "world_gremlin.py", "world_court.py"): exec(open(P + f).read(), G)
        CAST["Kid1"]["scale"] = 1.02
        for n, spec in CAST.items():
            for f in EXTRA:
                if f not in spec["faces"]: spec["faces"].append(f)
        build_world(); build_court_world(); build_cast()
        bpy.ops.wm.save_as_mainfile(filepath=SETP)
    print("set ready", round(time.time() - t), "s", flush=True)
    sc = bpy.context.scene
    cam = bpy.data.objects.get("CHK_CAM") or bpy.data.objects.new("CHK_CAM", bpy.data.cameras.new("CHK_CAM"))
    if cam.name not in sc.collection.objects: sc.collection.objects.link(cam)
    sc.camera = cam; cam.data.sensor_width = 36; cam.data.clip_end = 1200
    sc.render.resolution_percentage = 25; sc.eevee.taa_render_samples = 8
    sc.render.resolution_x, sc.render.resolution_y = 1440, 2560
    for o in bpy.data.objects:
        if o.name.startswith("RAIN_"): o.hide_render = True
    bpy.data.objects["BALL"].location = (100.0, 100.0, 0.32)
    views = {
        "court_day": ((100.0, 84.0, 4.0), (100.0, 104.0, 2.0), 30),
        "hoop": ((101.5, 103.0, 2.6), (100.0, 107.6, 3.4), 30),
        "fence": ((95.5, 96.0, 1.3), (91.0, 98.0, 1.2), 30),
        "party": ((0.0, -33.0, 2.4), (0.0, -20.0, 1.4), 22),
        "pool": ((9.0, -26.5, 2.0), (9.0, -20.5, 0.9), 34),
        "pizza": ((-9.5, -24.2, 1.6), (-9.5, -21.0, 1.0), 34),
        "cake": ((3.6, -27.0, 1.7), (3.6, -23.6, 1.5), 34),
        "insert": ((700.0, -0.05, 2.3), (700.0, 0.0, 1.0), 30),
        "insert_new": ((703.0, -0.02, 1.9), (703.0, 0.0, 1.0), 35),
    }
    for k, (loc, tgt, lens) in views.items():
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.filepath = f"{D}/{k}.png"; bpy.ops.render.render(write_still=True)
    # night versions
    set_night(1, True); sc.frame_set(1)
    bpy.data.objects["CT_Lamp"].data.energy = 2500; bpy.data.objects["CT_Fill"].data.energy = 300
    for i in range(3): bpy.data.objects[f"PT_L{i}"].data.energy = 1500
    for k in ("court_day", "fence", "party"):
        loc, tgt, lens = views[k]
        cam.location = loc; cam.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = lens
        sc.render.filepath = f"{D}/{k}_night.png"; bpy.ops.render.render(write_still=True)
    print("DONE setcheck", round(time.time() - t), "s")
except Exception:
    traceback.print_exc()
