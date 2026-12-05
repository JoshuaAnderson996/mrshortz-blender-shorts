# blender -b --python 07_mychars/test_cast.py  -> builds my cast, checks pose axes numerically, renders lineup + pose sheet
import bpy, os, math, sys
ROOT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))); S = os.path.join(ROOT, "08_sister_blender", "scripts")
OUT = os.path.join(ROOT, "07_mychars", "check")
bpy.ops.wm.read_factory_settings(use_empty=True)
exec(open(os.path.join(S, "my_chars.py")).read())
exec(open(os.path.join(S, "anim_core.py")).read())
exec(open(os.path.join(S, "scenes2.py")).read().split("def yaw_to2")[0].split("import bpy, math, random")[-1].replace("from mathutils import Vector", ""))
sc = bpy.context.scene
cast = build_cast()
names = list(CAST)
# ---------------- numeric axis checks (Dad) ----------------
D = cast["Dad"]; prep_rig(D)
def W(bone, end="tail"):
    bpy.context.view_layer.update(); pb = D.pose.bones[bone]
    return D.matrix_world @ (pb.tail if end == "tail" else pb.head)
def tryp(P, hip=(0, 0, 0)):
    for b in BONES: D.pose.bones[b].rotation_euler = (0, 0, 0)
    for b, v in P.items(): D.pose.bones[b].rotation_euler = tuple(math.radians(a) for a in v)
    D.pose.bones["Master"].location = hip
def headfwd():
    bpy.context.view_layer.update(); pb = D.pose.bones["Head"]
    return -(D.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ Vector((0, 1, 0))).normalized()
def headup():
    bpy.context.view_layer.update(); pb = D.pose.bones["Head"]
    return (D.matrix_world.to_3x3() @ pb.matrix.to_3x3() @ Vector((0, 0, 1))).normalized()
res = []
tryp({}); h0 = W("Hand.R"); hl0 = W("Hand.L"); top0 = W("Head.001", "head"); ft0 = W("Lowerleg.R")
def chk(label, ok, val): res.append(f"{'PASS' if ok else 'FAIL'}  {label}: {val}")
tryp({"Upperarm.R": (90, 0, 0)}); p = W("Hand.R"); chk("R arm X+90 raises forward (+Y)", p.y > h0.y + .3, tuple(round(c, 2) for c in p))
tryp({"Upperarm.R": (0, 0, -80)}); p = W("Hand.R"); chk("R arm Z-80 goes out to the right (+X)", p.x > h0.x + .3, round(p.x, 2))
tryp({"Upperarm.L": (0, 0, 80)}); p = W("Hand.L"); chk("L arm Z+80 goes out to the left (-X)", p.x < hl0.x - .3, round(p.x, 2))
tryp({"Lowerarm.R": (90, 0, 0)}); p = W("Hand.R"); chk("R elbow X+90 bends forearm forward", p.y > h0.y + .1, round(p.y, 2))
tryp({"Uppertorso": (25, 0, 0)}); p = W("Head.001", "head"); chk("torso X+25 leans forward", p.y > top0.y + .1, round(p.y, 2))
tryp({"Head": (30, 0, 0)}); f = headfwd(); chk("head X+30 looks down", f.z < -.3, tuple(round(c, 2) for c in f))
tryp({"Head": (0, 0, 40)}); f = headfwd(); u = headup(); chk("head Z turns (stays level)", abs(f.z) < .05 and abs(f.x) > .4 and u.z > .99, tuple(round(c, 2) for c in f))
tryp({"Head": (0, 20, 0)}); u = headup(); chk("head Y tilts sideways", abs(u.x) > .2, tuple(round(c, 2) for c in u))
tryp({}); f = headfwd(); chk("rest facing +Y", f.y > .99, tuple(round(c, 2) for c in f))
tryp({"Upperleg.R": (60, 0, 0)}); p = W("Lowerleg.R"); chk("leg X+60 swings forward", p.y > ft0.y + .2, round(p.y, 2))
tryp({"Upperleg.R": (90, 0, 0), "Lowerleg.R": (-90, 0, 0)}); p = W("Lowerleg.R"); k = W("Lowerleg.R", "head"); chk("knee -90 drops shin down (sit)", p.z < k.z - .2 and abs(p.y - k.y) < .05, (round(k.z, 2), round(p.z, 2)))
tryp({}, (0, 0, .12)); p = W("Head.001", "head"); chk("Master loc z+ lifts body", p.z > top0.z + .02, round(p.z - top0.z, 3))
tryp({}); sz = (W("Upperleg.R", "head").z) - .5 * .27 * CAST["Dad"]["scale"]; chk("thigh-bottom per unit scale ~= THIGH 0.403", abs(sz / CAST["Dad"]["scale"] - THIGH) < .01, round(sz / CAST["Dad"]["scale"], 3))
tryp({})
open(os.path.join(OUT, "axis_check.txt"), "w").write("\n".join(res)); print("\n".join(res))
# ---------------- render setup ----------------
sc.render.engine = 'BLENDER_EEVEE'
try: sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception as e: print("look", e)
w = bpy.data.worlds.new("W"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.45, .65, 1, 1); w.node_tree.nodes["Background"].inputs[1].default_value = 1.0
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN')); sc.collection.objects.link(sun); sun.data.energy = 3.5; sun.rotation_euler = (math.radians(50), 0, math.radians(160))
bpy.ops.mesh.primitive_plane_add(size=200); g = bpy.context.object; gm = bpy.data.materials.new("G"); gm.use_nodes = True; gm.node_tree.nodes["Principled BSDF"].inputs[0].default_value = (.35, .6, .3, 1); g.data.materials.append(gm)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.data.type = 'ORTHO'; cam.rotation_euler = (math.radians(90), 0, math.radians(180))
def row(order, poses=None, file="lineup.png"):
    x = 0.0; xs = []
    for i, n in enumerate(order):
        a = cast[n]; sp = .62 + .42 * CAST[n]["scale"]
        x += sp / 2 if i else 0; a.location = (-x, 0, 0); xs.append(x); x += sp / 2
        for b in BONES: a.pose.bones[b].rotation_euler = (0, 0, 0)
        a.pose.bones["Master"].location = (0, 0, 0)
        if poses:
            P, hip, face = poses[n]
            for b, v in P.items(): a.pose.bones[b].rotation_euler = tuple(math.radians(q) for q in v)
            a.pose.bones["Master"].location = hip; a["face"] = a["faces"].split(",").index(face)
    for n in cast:
        if n not in order: cast[n].location = (0, 900, -50)
    cam.location = (-x / 2 + .25, 30, .85); cam.data.ortho_scale = x + .6
    sc.render.resolution_x = 3200; sc.render.resolution_y = int(3200 * 2.3 / (x + .6))
    sc.render.filepath = os.path.join(OUT, file); bpy.ops.render.render(write_still=True)
row(names)
P = {"Sister": (POINT, (0, 0, 0), "Smug"), "Dad": (CRY2, (0, 0, -.05), "Crying"), "Teacher": (SHOCK2, (0, 0, 0), "Absolutely Shocked"),
     "Narrator": (LAUGH, (0, 0, 0), "Laughing Fun Face"), "Coach": (YELL, (0, 0, 0), "Drill Sergeant"), "Grandma": (SLEEP_SIT, (0, 0, -.55), "Don't Wake Me Up"),
     "Robber": (HANDS_UP, (0, 0, 0), "Aghast"), "Bully": (CROSS2, (0, 0, 0), "Meanie"), "Kid1": (WAVE_A, (0, 0, 0), "Cheerful Grin"), "Cashier": (PANIC, (0, 0, 0), "Nervous")}
row(list(P), P, "poses.png")
