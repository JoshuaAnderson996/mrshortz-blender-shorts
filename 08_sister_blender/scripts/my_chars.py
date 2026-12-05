"""
my_chars.py: drop-in replacement for sister_chars.py that uses MY blocky kit characters (the MrShortz three.js
look) instead of the Roblox Starter Rig + catalog clothes. Same API: CAST, build_cast(), set_face(arm, face),
RIG_<n> armatures with the kreelux bone names, meshes <n>_Head/_Torso/_LeftArm/_RightArm/_LeftLeg/_RightLeg in CHR_<n>.

    exec(open(SCRIPTS + "/my_chars.py").read()); build_cast()

Source art: 07_mychars/glb/<Role>.glb + 07_mychars/faces/<Role>/<Face>.png, made by `node 07_mychars/export.mjs
07_mychars/facemap.json` from ~/roblox-family-shorts/engine (kit.js, cast.js, cast2.js).

Rig (rest pose, armature units = studs, faces +Y, character's right = +X):
  Master   (0,0,0)->(0,-1,0) local Z up     -> pose location = hip offset
  Hips z2.0, Lowertorso z2.3, Uppertorso z2.6, Head z4.0 (+Head.001 anchor z4.75): pivot at that height, bone points
      BACK (-Y), local Z up => X+ = lean forward / look DOWN, Z = twist / turn, Y = tilt; facing = -bone Y
  Upperarm 3.6->3.0, Lowerarm 3.0->2.4, Hand 2.4->2.0 at x=+-1.5; Upperleg 2.0->1.0, Lowerleg 1.0->0.0 at x=+-0.5:
      point down, local Z forward => X+ = swing forward / bend elbow; R arm out = -Z, L arm out = +Z; knee bend = -X
Elbows, knees and the waist are soft-skinned over +-0.15 studs (loops added by bisect) so bends stay blocky but closed.
"""
import bpy, bmesh, os, math
from mathutils import Vector, Matrix

ROOT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
MY = os.path.join(ROOT, "07_mychars")
RIG_SCALE = 0.27

CAST = {
  "Sister":   dict(scale=0.80, faces=["Smiling Girl", "Smug", "Mischievous", "Super Happy Joy", "Absolutely Shocked", "Crying",
                                      "Don't Wake Me Up", "Daring", "Know It All Grin", "Laughing Fun Face",
                                      "Meanie", "Drill Sergeant", "Sly Guy Face"]),
  "Narrator": dict(scale=0.95, faces=["Default Roblox Face", "Awkward Grin", "Aghast", "Laughing Fun Face", "Nervous", "Disbelief",
                                      "Absolutely Shocked", "Skeptic", "Concerned", "Mildly Irritated Face"]),
  "Dad":      dict(scale=1.18, faces=["Man Face", "Friendly Grin", "Aghast", "Crying", "Joyous Surprise", "Concerned",
                                      "Absolutely Shocked", "Know It All Grin", "Nervous"]),
  "Teacher":  dict(scale=1.18, faces=["Skeptic", "Disbelief", "Absolutely Shocked", "Mildly Irritated Face", "Crying", "Sad"]),
  "Bully":    dict(scale=1.06, faces=["Meanie", "Sinister", "Aghast", "Crying", "Embarrassed", "Absolutely Shocked"]),
  "Coach":    dict(scale=1.20, faces=["Drill Sergeant", "Daring Beard", "Joyous Surprise", "Aghast", "Super Happy Joy", "Sad"]),
  "Robber":   dict(scale=1.15, faces=["Sinister", "Sly Guy Face", "Aghast", "Crying", "Absolutely Shocked"]),
  "Cashier":  dict(scale=1.08, faces=["Cheerful Grin", "Absolutely Shocked", "Nervous", "Super Happy Joy", "Joyous Surprise"]),
  "Grandma":  dict(scale=1.05, faces=["Optimist", "Friendly Smile", "Concerned", "Absolutely Shocked", "Don't Wake Me Up", "Joyous Surprise"]),
  "Fire1":    dict(scale=1.15, faces=["Daring", "Disbelief", "Aghast"]),
  "Fire2":    dict(scale=1.12, faces=["Disbelief", "Daring", "Aghast"]),
  "Kid1":     dict(scale=0.90, faces=["Cheerful Grin", "Aghast", "Laughing Fun Face", "Joyous Surprise"]),
  "Kid2":     dict(scale=0.88, faces=["Smiling Girl", "Aghast", "Laughing Fun Face", "Joyous Surprise"]),
  "Kid3":     dict(scale=0.90, faces=["Super Happy Joy", "Aghast", "Laughing Fun Face", "Nervous"]),
  "Brother":  dict(scale=0.80, faces=["Default Roblox Face", "Know It All Grin", "Aghast", "Laughing Fun Face", "Nervous",
                                      "Joyous Surprise", "Mischievous", "Absolutely Shocked", "Super Happy Joy"]),
}

PARTS = {"ACC_Hair": "Acc_Hair", "ACC_Extra": "Acc_Extra", "P_Head": "Head", "P_Torso": "Torso", "P_LeftArm": "LeftArm", "P_RightArm": "RightArm", "P_LeftLeg": "LeftLeg", "P_RightLeg": "RightLeg"}
FWD, UP = Vector((0, 1, 0)), Vector((0, 0, 1))
# name: (head, tail, parent, roll-axis)
BONE_DEF = {
  "Master":     ((0, 0, 0), (0, -1, 0), None, UP),
  "Hips":       ((0, 0, 2.0), (0, -0.5, 2.0), "Master", UP),
  "Lowertorso": ((0, 0, 2.3), (0, -0.5, 2.3), "Hips", UP),
  "Uppertorso": ((0, 0, 2.6), (0, -0.5, 2.6), "Lowertorso", UP),
  "Head":       ((0, 0, 4.0), (0, -0.5, 4.0), "Uppertorso", UP),
  "Head.001":   ((0, 0, 4.75), (0, -0.5, 4.75), "Head", UP),
}
for s, x in (("R", 1.5), ("L", -1.5)):
    BONE_DEF[f"Upperarm.{s}"] = ((x, 0, 3.6), (x, 0, 3.0), "Uppertorso", FWD)
    BONE_DEF[f"Lowerarm.{s}"] = ((x, 0, 3.0), (x, 0, 2.4), f"Upperarm.{s}", FWD)
    BONE_DEF[f"Hand.{s}"] = ((x, 0, 2.4), (x, 0, 2.0), f"Lowerarm.{s}", FWD)
for s, x in (("R", 0.5), ("L", -0.5)):
    BONE_DEF[f"Upperleg.{s}"] = ((x, 0, 2.0), (x, 0, 1.0), "Hips", FWD)
    BONE_DEF[f"Lowerleg.{s}"] = ((x, 0, 1.0), (x, 0, 0.0), f"Upperleg.{s}", FWD)

# accessory objects the reference scenes copy onto Sister (named after the Roblox asset ids scenes2.py uses)
ACC_ALIAS = {("Robber", "Acc_Hair"): "Robber_Acc_4904891637", ("Robber", "Acc_Extra"): "Robber_Acc_5700137935",
             ("Coach", "Acc_Hair"): "Coach_Acc_607702162", ("Teacher", "Acc_Extra"): "Teacher_Acc_11884330",
             ("Grandma", "Acc_Extra"): "Grandma_Acc_4197739997"}

# part -> (upper bone, lower bone, joint z) ; soft blend over +-BLEND
SPLIT = {"Torso": ("Uppertorso", "Lowertorso", 2.6), "RightArm": ("Upperarm.R", "Lowerarm.R", 3.0),
         "LeftArm": ("Upperarm.L", "Lowerarm.L", 3.0), "RightLeg": ("Upperleg.R", "Lowerleg.R", 1.0),
         "LeftLeg": ("Upperleg.L", "Lowerleg.L", 1.0)}
BLEND = 0.15


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


def face_material(name, role, faces, arm):
    """kit faces are transparent overlays on a face strip in front of the head: colour + alpha picked by arm["face"]."""
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    uv = N.new("ShaderNodeUVMap"); uv.uv_map = "UVMap"
    flip = N.new("ShaderNodeMapping"); flip.inputs["Location"].default_value[1] = 1.0; flip.inputs["Scale"].default_value[1] = -1.0
    L.new(uv.outputs["UV"], flip.inputs["Vector"])     # kit canvas faces come through glTF upside-down
    col = None; alp = None
    for i, f in enumerate(faces):
        path = os.path.join(MY, "faces", role, f + ".png")
        if not os.path.exists(path):
            print("missing face", role, f); continue
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
        t.interpolation = 'Cubic'
        L.new(flip.outputs["Vector"], t.inputs["Vector"])
        sel = N.new("ShaderNodeValue")
        d = sel.outputs[0].driver_add("default_value").driver; d.expression = f"1.0 if round(v)=={i} else 0.0"
        v = d.variables.new(); v.name = "v"; v.targets[0].id_type = 'OBJECT'; v.targets[0].id = arm; v.targets[0].data_path = '["face"]'
        a = N.new("ShaderNodeMath"); a.operation = 'MULTIPLY'; L.new(t.outputs["Alpha"], a.inputs[0]); L.new(sel.outputs[0], a.inputs[1])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(sel.outputs[0], mx.inputs["Factor"])
        if col is None:
            mx.inputs["A"].default_value = (0, 0, 0, 1)
        else:
            L.new(col, mx.inputs["A"])
        L.new(t.outputs["Color"], mx.inputs["B"]); col = mx.outputs["Result"]
        if alp is None:
            alp = a.outputs[0]
        else:
            s = N.new("ShaderNodeMath"); s.operation = 'ADD'; s.use_clamp = True
            L.new(alp, s.inputs[0]); L.new(a.outputs[0], s.inputs[1]); alp = s.outputs[0]
    if col is not None:
        L.new(col, b.inputs["Base Color"]); L.new(alp, b.inputs["Alpha"])
    return m


def import_parts(role):
    """import the kit GLB; return {Part: [mesh objects]} with geometry baked to world space, turned to face +Y."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(MY, "glb", role + ".glb"))
    new = [o for o in bpy.data.objects if o not in before]
    bpy.context.view_layer.update()
    turn = Matrix.Rotation(math.pi, 4, 'Z')            # glTF importer gives -Y facing; kreelux rigs face +Y
    parts = {p: [] for p in PARTS.values()}
    for o in new:
        if o.type != 'MESH': continue
        p = o; part = None
        while p is not None:
            base = p.name.split(".")[0]
            if base in PARTS: part = PARTS[base]; break
            p = p.parent
        if part is None: print("unassigned mesh", o.name); continue
        o.data = o.data.copy(); o.data.transform(turn @ o.matrix_world)
        parts[part].append(o)
    return parts, new


def join(objs, name, coll_):
    objs = sorted(objs, key=lambda o: -(o.dimensions.x * o.dimensions.y * o.dimensions.z + 1e-6 * len(o.data.vertices)))
    keep = objs[0]                                       # biggest piece first -> its material is slot 0 (shirt on the torso)
    for o in objs:
        o.parent = None; o.matrix_world = Matrix.Identity(4)
    if len(objs) > 1:
        with bpy.context.temp_override(active_object=keep, selected_editable_objects=objs, selected_objects=objs):
            bpy.ops.object.join()
    keep.name = name; keep.data.name = name
    for c in list(keep.users_collection): c.objects.unlink(keep)
    coll_.objects.link(keep)
    return keep


def cut_and_weight(o, part):
    me = o.data
    if part in SPLIT:
        up, lo, z = SPLIT[part]
        bm = bmesh.new(); bm.from_mesh(me)
        for zc in (z - BLEND, z, z + BLEND):
            g = bm.verts[:] + bm.edges[:] + bm.faces[:]
            bmesh.ops.bisect_plane(bm, geom=g, plane_co=(0, 0, zc), plane_no=(0, 0, 1))
        bm.to_mesh(me); bm.free()
        gu = o.vertex_groups.new(name=up); gl = o.vertex_groups.new(name=lo)
        for v in me.vertices:
            w = min(1.0, max(0.0, (v.co.z - (z - BLEND)) / (2 * BLEND)))   # 1 above the joint band, 0 below
            w = w * w * (3 - 2 * w)
            if w > 0: gu.add([v.index], w, 'REPLACE')
            if w < 1: gl.add([v.index], 1 - w, 'REPLACE')
    else:
        g = o.vertex_groups.new(name="Head"); g.add([v.index for v in me.vertices], 1.0, 'REPLACE')
    for p in me.polygons: p.use_smooth = False


def make_armature(name, coll_):
    ad = bpy.data.armatures.new("RIG_" + name); arm = bpy.data.objects.new("RIG_" + name, ad); coll_.objects.link(arm)
    with bpy.context.temp_override(active_object=arm, object=arm, selected_objects=[arm], selected_editable_objects=[arm]):
        bpy.context.view_layer.objects.active = arm
        bpy.ops.object.mode_set(mode='EDIT')
        eb = ad.edit_bones
        for bn, (h, t, par, rollv) in BONE_DEF.items():
            b = eb.new(bn); b.head = h; b.tail = t; b.align_roll(rollv)
            if par: b.parent = eb[par]; b.use_connect = False
            b.use_deform = bn not in ("Master", "Hips", "Head.001") and not bn.startswith("Hand")
        bpy.ops.object.mode_set(mode='OBJECT')
    for pb in arm.pose.bones: pb.rotation_mode = 'XYZ'
    ad.display_type = 'STICK'
    return arm


def build_character(name, spec, parent):
    c = coll("CHR_" + name, parent)
    bpy.context.view_layer.active_layer_collection = bpy.context.view_layer.layer_collection
    arm = make_armature(name, c)
    arm["face"] = 0; arm["faces"] = ",".join(spec["faces"]); arm["stud"] = 1.0
    parts, imported = import_parts(name)
    empties = [o.name for o in imported if o.type == 'EMPTY']
    for part, objs in parts.items():
        if not objs: continue
        if part.startswith("Acc_"):
            o = join(objs, ACC_ALIAS.get((name, part), f"{name}_{part}"), c)
            for p in o.data.polygons: p.use_smooth = False
            b = arm.data.bones["Head.001"]
            o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = "Head.001"
            o.matrix_parent_inverse = (b.matrix_local @ Matrix.Translation((0, b.length, 0))).inverted()
            continue
        o = join(objs, f"{name}_{part}", c)
        for ms in o.material_slots:
            if ms.material and ms.material.name.startswith("FACEMAT"):
                ms.material = face_material(f"M_{name}_Face", name, spec["faces"], arm)
        cut_and_weight(o, part)
        o.parent = arm; o.matrix_parent_inverse = Matrix.Identity(4)
        md = o.modifiers.new("Armature", 'ARMATURE'); md.object = arm; md.use_deform_preserve_volume = True
    for nm in empties:                                   # leftover glTF empties
        if nm in bpy.data.objects: bpy.data.objects.remove(bpy.data.objects[nm], do_unlink=True)
    for m in bpy.data.materials:                         # glTF decals: keep alpha clean in EEVEE
        if m.users and m.use_nodes and m.name != "FACEMAT":
            m.use_backface_culling = False
    arm.scale = (RIG_SCALE * spec["scale"],) * 3
    return arm


def set_face(arm, face, frame=None):
    names = arm["faces"].split(",")
    arm["face"] = names.index(face) if face in names else 0
    if frame is not None:
        arm.keyframe_insert('["face"]', frame=frame)


def build_cast(names=None):
    root = coll("CAST")
    out = {}
    for n, spec in CAST.items():
        if names and n not in names: continue
        out[n] = bpy.data.objects.get("RIG_" + n) or build_character(n, spec, root)
    for m in list(bpy.data.materials):
        if m.name.startswith("FACEMAT") and not m.users: bpy.data.materials.remove(m)
    return out
