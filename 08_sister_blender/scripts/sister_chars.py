"""
sister_chars.py — cast for "My little sister copies people" (Blender rebuild, studby-style).

Roblox Starter Blocky rig + REAL official Roblox catalog classic Shirt/Pants templates + REAL catalog
hair/hat/glasses meshes (placement data exported from Roblox Studio: handle CFrame relative to the R6 head,
MeshPart size) + Roblox HD face PNGs switched by arm["face"] (int) — use set_face(arm, "Smug").

    exec(open(SCRIPTS + "/sister_chars.py").read()); build_cast()
"""
import bpy, os, re, struct, json, urllib.request, time
from mathutils import Vector, Matrix

ROOT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
OLD = os.path.join(ROOT, "04_blender", "scripts")
HERE = os.path.join(ROOT, "08_sister_blender", "scripts")
RBX = os.path.join(ROOT, "04_blender", "assets", "roblox")
BLOBS = os.path.join(RBX, "_blobs")
FACES_DIR = os.path.join(ROOT, "Roblox Starter Rigs", "Roblox HD Faces")
RIG_SCALE = 0.27
exec(open(os.path.join(HERE, "acc_meta.py")).read())


def coll(name, parent=None):
    c = bpy.data.collections.get(name) or bpy.data.collections.new(name)
    p = parent or bpy.context.scene.collection
    if c.name not in [x.name for x in p.children]:
        p.children.link(c)
    return c


# ------------------------------------------------------------------ downloads
def blob(asset_id):
    os.makedirs(BLOBS, exist_ok=True)
    p = os.path.join(BLOBS, str(asset_id))
    if os.path.exists(p) and os.path.getsize(p) > 0:
        return p
    # older cache location from roblox.py
    for d in os.listdir(RBX):
        for f in (f"mesh_{asset_id}.mesh", f"tex_{asset_id}.png"):
            q = os.path.join(RBX, d, f)
            if os.path.exists(q):
                return q
    err = None
    for i in range(3):
        try:
            data = urllib.request.urlopen(urllib.request.Request(
                f"https://assetdelivery.roblox.com/v1/asset/?id={asset_id}", headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read()
            open(p, "wb").write(data)
            return p
        except Exception as e:
            err = e; time.sleep(1 + i)
    raise err


def template(asset_id):
    if asset_id is None: return None
    p = os.path.join(RBX, str(asset_id), "template.png")
    return p if os.path.exists(p) else None


# ------------------------------------------------------------------ Roblox .mesh (v1–v5)
def parse_mesh(path):
    if os.path.exists(path + ".json"):          # v6/v7 Draco meshes, decoded offline with DracoPy
        j = json.load(open(path + ".json"))
        return j["v"], [tuple(t) for t in j["uv"]], [tuple(f) for f in j["f"]]
    data = open(path, "rb").read()
    head = data[:12].decode("ascii", "replace")
    verts, uvs, faces = [], [], []
    if head.startswith("version 1."):
        lines = data.decode("latin-1").splitlines()
        sc = 0.5 if lines[0].strip() == "version 1.00" else 1.0
        nums = re.findall(r"\[([^\]]*)\]", " ".join(lines[2:]))
        for i in range(0, len(nums), 3):
            p = [float(x) * sc for x in nums[i].split(",")]
            t = [float(x) for x in nums[i + 2].split(",")]
            verts.append(p); uvs.append((t[0], 1.0 - t[1]))
        faces = [(i, i + 1, i + 2) for i in range(0, len(verts), 3)]
        return verts, uvs, faces
    nl = data.index(b"\n") + 1
    v = head[8]
    if v == "2":
        hsize, vsize, fsize, nv, nf = struct.unpack_from("<HBBII", data, nl); nlod = 0; nbones = 0
    elif v == "3":
        hsize, vsize, fsize, lsize, nlod, nv, nf = struct.unpack_from("<HBBHHII", data, nl); nbones = 0
    elif v in "45":
        hsize, lodtype, nv, nf, nlod, nbones, nameslen, nsub, lodhq, unused = struct.unpack_from("<HHIIHHIHBB", data, nl)
        vsize = 40
    else:
        raise RuntimeError("unknown mesh " + head)
    off = nl + hsize
    for i in range(nv):
        px, py, pz, nx, ny, nz, u, vv = struct.unpack_from("<8f", data, off + i * vsize)
        verts.append((px, py, pz)); uvs.append((u, 1.0 - vv))
    off += nv * vsize
    if v in "45" and nbones: off += nv * 8
    allf = [struct.unpack_from("<3I", data, off + i * 12) for i in range(nf)]
    off += nf * 12
    faces = allf
    if nlod >= 2:
        lods = struct.unpack_from(f"<{nlod}I", data, off)
        faces = allf[lods[0]:lods[1]]
    return verts, uvs, faces


R2B = Matrix(((1, 0, 0, 0), (0, 0, -1, 0), (0, 1, 0, 0), (0, 0, 0, 1)))   # Roblox (X,Y up,-Z front) -> rig (X,Z up,+Y front)


def acc_mesh(acc_id, tint=None, tint_mix=1.0):
    m = ACC_META[str(acc_id)]
    verts, uvs, faces = parse_mesh(blob(m["mesh"]))
    V = [Vector(p) for p in verts]
    lo = Vector((min(p.x for p in V), min(p.y for p in V), min(p.z for p in V)))
    hi = Vector((max(p.x for p in V), max(p.y for p in V), max(p.z for p in V)))
    c = (lo + hi) / 2; ext = hi - lo
    S = Vector(m["size"])
    V = [Vector(((p.x - c.x) * S.x / ext.x, (p.y - c.y) * S.y / ext.y, (p.z - c.z) * S.z / ext.z)) for p in V]
    a = m["cf"]
    CF = Matrix(((a[3], a[4], a[5], a[0]), (a[6], a[7], a[8], a[1]), (a[9], a[10], a[11], a[2]), (0, 0, 0, 1)))
    T = R2B @ CF
    V = [(T @ p.to_4d()).to_3d() for p in V]
    me = bpy.data.meshes.new(f"ME_Acc_{acc_id}")
    me.from_pydata([tuple(p) for p in V], [], [tuple(f) for f in faces])
    me.update(calc_edges=True)
    uvl = me.uv_layers.new(name="UVMap")
    for poly in me.polygons:
        poly.use_smooth = True
        for li in poly.loop_indices:
            uvl.data[li].uv = uvs[me.loops[li].vertex_index]
    mat = bpy.data.materials.new(f"M_Acc_{acc_id}"); mat.use_nodes = True
    N = mat.node_tree.nodes; L = mat.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.6
    try:
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(blob(m["tex"]), check_existing=True)
        col = t.outputs["Color"]
        if tint:
            bw = N.new("ShaderNodeRGBToBW"); L.new(col, bw.inputs[0])
            mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs["Factor"].default_value = 1
            L.new(bw.outputs[0], mx.inputs["A"]); mx.inputs["B"].default_value = (*tint, 1)
            col = mx.outputs["Result"]
        L.new(col, b.inputs["Base Color"])
        L.new(t.outputs["Alpha"], b.inputs["Alpha"])
    except Exception as e:
        print("tex fail", acc_id, e)
    me.materials.append(mat)
    return me


# ------------------------------------------------------------------ materials
def clothing_material(name, skin, layers):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.85
    uv = N.new("ShaderNodeUVMap"); uv.uv_map = "Faceless"
    rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = (*skin, 1); cur = rgb.outputs[0]
    for p in layers:
        if not p: continue
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(p, check_existing=True)
        L.new(uv.outputs["UV"], t.inputs["Vector"])
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'
        L.new(t.outputs["Alpha"], mx.inputs["Factor"]); L.new(cur, mx.inputs["A"]); L.new(t.outputs["Color"], mx.inputs["B"])
        cur = mx.outputs["Result"]
    L.new(cur, b.inputs["Base Color"])
    return m


def face_material(name, skin, faces, arm):
    m = bpy.data.materials.new(name); m.use_nodes = True
    N = m.node_tree.nodes; L = m.node_tree.links; b = N["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.5
    uv = N.new("ShaderNodeUVMap"); uv.uv_map = "Face"
    col = N.new("ShaderNodeRGB"); col.outputs[0].default_value = (*skin, 1); cur = col.outputs[0]
    for i, f in enumerate(faces):
        path = os.path.join(FACES_DIR, f + ".png")
        if not os.path.exists(path):
            print("missing face", f); continue
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True); t.extension = 'CLIP'
        L.new(uv.outputs["UV"], t.inputs["Vector"])
        sel = N.new("ShaderNodeMath"); sel.operation = 'MULTIPLY'
        L.new(t.outputs["Alpha"], sel.inputs[0])
        d = sel.inputs[1].driver_add("default_value").driver; d.expression = f"1.0 if round(v)=={i} else 0.0"
        v = d.variables.new(); v.name = "v"; v.targets[0].id_type = 'OBJECT'; v.targets[0].id = arm; v.targets[0].data_path = '["face"]'
        mx = N.new("ShaderNodeMix"); mx.data_type = 'RGBA'; L.new(sel.outputs[0], mx.inputs["Factor"])
        L.new(cur, mx.inputs["A"]); L.new(t.outputs["Color"], mx.inputs["B"]); cur = mx.outputs["Result"]
    L.new(cur, b.inputs["Base Color"])
    return m


# ------------------------------------------------------------------ cast
LIGHT, FAIR, TAN, BROWN, DARK = (0.96, 0.80, 0.66), (0.98, 0.84, 0.72), (0.86, 0.66, 0.50), (0.62, 0.42, 0.28), (0.42, 0.27, 0.17)
CAST = {
  "Sister":  dict(shirt=398633584, pants=382537950, acc=[6005325038], skin=FAIR, scale=0.80,
                  faces=["Smiling Girl", "Smug", "Mischievous", "Super Happy Joy", "Absolutely Shocked", "Crying",
                         "Don't Wake Me Up", "Daring", "Know It All Grin", "Laughing Fun Face"]),
  "Narrator": dict(shirt=144076436, pants=129458426, acc=[6823338112], skin=LIGHT, scale=0.95,
                  faces=["Default Roblox Face", "Awkward Grin", "Aghast", "Laughing Fun Face", "Nervous", "Disbelief"]),
  "Dad":     dict(shirt=398635081, pants=382537569, acc=[376548738], skin=TAN, scale=1.18,
                  faces=["Man Face", "Friendly Grin", "Aghast", "Crying", "Joyous Surprise", "Concerned"]),
  "Teacher": dict(shirt=6554200369, pants=129459077, acc=[5644883846, 11884330], skin=BROWN, scale=1.18,
                  faces=["Skeptic", "Disbelief", "Absolutely Shocked", "Mildly Irritated Face", "Crying", "Sad"]),
  "Bully":   dict(shirt=382538295, pants=398635338, acc=[1103003368], skin=LIGHT, scale=1.06,
                  faces=["Meanie", "Sinister", "Aghast", "Crying", "Embarrassed", "Absolutely Shocked"]),
  "Coach":   dict(shirt=382538059, pants=144076760, acc=[607702162], skin=TAN, scale=1.2,
                  faces=["Drill Sergeant", "Daring Beard", "Joyous Surprise", "Aghast", "Super Happy Joy", "Sad"]),
  "Robber":  dict(shirt=3670737444, pants=129459077, acc=[4904891637, 5700137935], skin=LIGHT, scale=1.15,
                  faces=["Sinister", "Sly Guy Face", "Aghast", "Crying", "Absolutely Shocked"]),
  "Cashier": dict(shirt=382537702, pants=382538503, acc=[376527350], skin=DARK, scale=1.08,
                  faces=["Cheerful Grin", "Absolutely Shocked", "Nervous", "Super Happy Joy", "Joyous Surprise"]),
  "Grandma": dict(shirt=398634295, pants=398633812, acc=[77800073, 4197739997], skin=LIGHT, scale=1.05,
                  tint={77800073: (0.88, 0.88, 0.92)},
                  faces=["Optimist", "Friendly Smile", "Concerned", "Absolutely Shocked", "Don't Wake Me Up", "Joyous Surprise"]),
  "Fire1":   dict(shirt=607785314, pants=129459077, acc=[60674654], skin=TAN, scale=1.15,
                  faces=["Daring", "Disbelief", "Aghast"]),
  "Fire2":   dict(shirt=607785314, pants=382537569, acc=[60674654], skin=DARK, scale=1.12,
                  faces=["Disbelief", "Daring", "Aghast"]),
  "Kid1":    dict(shirt=144076358, pants=382538503, acc=[376524487], skin=BROWN, scale=0.9,
                  faces=["Cheerful Grin", "Aghast", "Laughing Fun Face", "Joyous Surprise"]),
  "Kid2":    dict(shirt=382537702, pants=129458426, acc=[2956239660], skin=FAIR, scale=0.88,
                  faces=["Smiling Girl", "Aghast", "Laughing Fun Face", "Joyous Surprise"]),
  "Kid3":    dict(shirt=398634295, pants=382537950, acc=[376526888], skin=TAN, scale=0.9,
                  faces=["Super Happy Joy", "Aghast", "Laughing Fun Face", "Nervous"]),
}


def append_rig():
    path = os.path.join(ROOT, "Roblox Starter Rigs", "Rigs", "Starter_Blocky_Rig.blend")
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.collections = ["Starter Blocky Rig"]
    return dst.collections[0]


def build_character(name, spec, parent):
    rc = append_rig(); rc.name = "CHR_" + name; parent.children.link(rc)
    arm = next(o for o in rc.objects if o.type == 'ARMATURE'); arm.name = "RIG_" + name
    arm["face"] = 0; arm["faces"] = ",".join(spec["faces"])
    arm.scale = (RIG_SCALE * spec["scale"],) * 3
    head = None
    for o in list(rc.objects):
        base = o.name.split(".")[0]
        if o.type == 'MESH' and base in ("Head", "Man Head", "Woman Head"):
            if base == "Head": head = o
            else: bpy.data.objects.remove(o, do_unlink=True)
    head.hide_render = False; head.hide_viewport = False; head.name = f"{name}_Head"
    S, P = template(spec["shirt"]), template(spec["pants"])
    mt = clothing_material(f"M_{name}_Torso", spec["skin"], [P, S])
    ma = clothing_material(f"M_{name}_Arms", spec["skin"], [S])
    ml = clothing_material(f"M_{name}_Legs", spec["skin"], [P])
    for o in rc.objects:
        if o.type != 'MESH' or o == head: continue
        base = o.name.split(".")[0]
        mat = {"Torso": mt, "Left Arm": ma, "Right Arm": ma, "Left Leg": ml, "Right Leg": ml}.get(base)
        if mat:
            o.name = f"{name}_{base.replace(' ', '')}"
            o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(mat)
    head.data = head.data.copy(); head.data.materials.clear()
    head.data.materials.append(face_material(f"M_{name}_Face", spec["skin"], spec["faces"], arm))
    # accessories — built in head-local Roblox studs, centred on the head part centre
    bpy.context.view_layer.update()
    inv = arm.matrix_world.inverted()
    hb = [inv @ (head.matrix_world @ Vector(c)) for c in head.bound_box]
    hc = sum(hb, Vector()) / 8
    hh = max(p.z for p in hb) - min(p.z for p in hb)
    k = hh / 1.2          # rig units per stud (classic head mesh is 1.2 studs tall)
    arm["stud"] = k
    for aid in spec["acc"]:
        me = acc_mesh(aid, (spec.get("tint") or {}).get(aid))
        o = bpy.data.objects.new(f"{name}_Acc_{aid}", me); rc.objects.link(o)
        o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = "Head.001"
        bpy.context.view_layer.update()
        o.matrix_world = arm.matrix_world @ Matrix.Translation(hc) @ Matrix.Scale(k, 4)
    return arm


def set_face(arm, face, frame=None):
    names = arm["faces"].split(",")
    arm["face"] = names.index(face) if face in names else 0
    if frame is not None:
        arm.keyframe_insert('["face"]', frame=frame)
        fc = arm.animation_data.action.fcurves.find('["face"]')
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'


def build_cast(names=None):
    root = coll("CAST")
    out = {}
    for n, spec in CAST.items():
        if names and n not in names: continue
        out[n] = bpy.data.objects.get("RIG_" + n) or build_character(n, spec, root)
    exec(open(os.path.join(OLD, "roblox_uv.py")).read(), globals())
    apply_template_uvs()
    for m in bpy.data.materials:
        if m.name.startswith("M_") and m.use_nodes:
            for nd in m.node_tree.nodes:
                if nd.type == 'UVMAP' and nd.uv_map == "Faceless": nd.uv_map = "RbxTemplate"
    return out
