"""
Poly Haven downloader + importer for Blender (CC0 assets, https://polyhaven.com).

Usage inside Blender:
    import sys; sys.path.append(SCRIPTS_DIR); import polyhaven as ph
    objs = ph.import_model("fir_tree_01", res="1k")       # appends the model's objects, returns list
    ph.hdri("kloppenheim_07_puresky", res="2k")            # path to .hdr / .exr
    mat = ph.material("wood_planks", res="1k")             # builds a PBR material
Files are cached in 04_blender/assets/ so re-running never re-downloads.
"""
import bpy, json, os, urllib.request

ROOT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
ASSETS = os.path.join(ROOT, "04_blender", "assets")
UA = {"User-Agent": "RobloxClaudeAnimation/1.0 (personal project)"}


def _get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()


def _dl(url, path):
    if not os.path.exists(path) or os.path.getsize(path) == 0:
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "wb") as f:
            f.write(_get(url))
    return path


def files(asset_id):
    return json.loads(_get(f"https://api.polyhaven.com/files/{asset_id}"))


def download_model(asset_id, res="1k"):
    info = files(asset_id)["blend"]
    if res not in info:
        res = sorted(info.keys(), key=lambda r: int(r[:-1]))[0]
    entry = info[res]["blend"]
    folder = os.path.join(ASSETS, "models", asset_id)
    blend = _dl(entry["url"], os.path.join(folder, os.path.basename(entry["url"])))
    for rel, inc in entry.get("include", {}).items():
        _dl(inc["url"], os.path.join(folder, rel))
    return blend


def import_model(asset_id, res="1k", collection=None, link_collection=True):
    """Append all objects of the model. Returns the new objects (parent-less roots first)."""
    path = download_model(asset_id, res)
    with bpy.data.libraries.load(path, link=False) as (src, dst):
        dst.objects = list(src.objects)
    coll = collection or bpy.context.scene.collection
    new = [o for o in dst.objects if o is not None]
    for o in new:
        if o.name not in coll.objects:
            coll.objects.link(o)
    for o in new:
        o["ph_asset"] = asset_id
    bpy.ops.file.make_paths_absolute() if False else None
    return new


def hdri(asset_id, res="2k"):
    info = files(asset_id)["hdri"]
    if res not in info:
        res = sorted(info.keys(), key=lambda r: int(r[:-1]))[0]
    e = info[res]["exr"] if "exr" in info[res] else info[res]["hdr"]
    return _dl(e["url"], os.path.join(ASSETS, "hdri", os.path.basename(e["url"])))


def material(asset_id, res="1k", scale=1.0, name=None):
    """Build a PBR material from a Poly Haven texture set (diffuse, normal GL, rough, ao, disp ignored)."""
    name = name or f"PH_{asset_id}"
    if name in bpy.data.materials:
        return bpy.data.materials[name]
    info = files(asset_id)
    maps = {}
    for key in ("Diffuse", "nor_gl", "Rough", "AO", "arm"):
        if key in info and res in info[key]:
            fmt = "jpg" if "jpg" in info[key][res] else list(info[key][res].keys())[0]
            u = info[key][res][fmt]["url"]
            maps[key] = _dl(u, os.path.join(ASSETS, "textures", asset_id, os.path.basename(u)))
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]
    tc = N.new("ShaderNodeTexCoord"); mp = N.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    L.new(tc.outputs["UV"], mp.inputs["Vector"])

    def tex(path, non_color=False):
        t = N.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path, check_existing=True)
        if non_color: t.image.colorspace_settings.name = "Non-Color"
        L.new(mp.outputs["Vector"], t.inputs["Vector"]); return t
    if "Diffuse" in maps:
        d = tex(maps["Diffuse"])
        if "AO" in maps:
            ao = tex(maps["AO"], True); mix = N.new("ShaderNodeMix"); mix.data_type = "RGBA"; mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 0.6
            L.new(d.outputs["Color"], mix.inputs["A"]); L.new(ao.outputs["Color"], mix.inputs["B"])
            L.new(mix.outputs["Result"], bsdf.inputs["Base Color"])
        else:
            L.new(d.outputs["Color"], bsdf.inputs["Base Color"])
    if "Rough" in maps:
        r = tex(maps["Rough"], True); L.new(r.outputs["Color"], bsdf.inputs["Roughness"])
    if "nor_gl" in maps:
        n = tex(maps["nor_gl"], True); nm = N.new("ShaderNodeNormalMap")
        L.new(n.outputs["Color"], nm.inputs["Color"]); L.new(nm.outputs["Normal"], bsdf.inputs["Normal"])
    return m
