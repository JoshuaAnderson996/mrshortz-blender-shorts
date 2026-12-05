"""
roblox.py — fetch Roblox catalog items for Blender (classic Shirts/Pants templates, hair accessories).
All downloads are cached in 04_blender/assets/roblox/<asset_id>/ so the network is only needed once.

    import roblox as rb
    rb.search("blue hoodie", "shirt")          -> [(id, name, creator), ...]
    rb.thumb(id)                               -> path to 420x420 png preview
    rb.clothing_template(id)                   -> path to the 585x559 template png (Shirt or Pants)
    rb.accessory(id)                           -> dict(mesh=path, texture=path, raw=path)
Catalog subcategories (v2 search): Classic Shirts=55, Classic Pants=56, Hair=20 (category 11 = accessories).
"""
import json, os, re, time, urllib.parse, urllib.request

ROOT = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
DIR = os.path.join(ROOT, "04_blender", "assets", "roblox")
H = {"User-Agent": "Mozilla/5.0", "Accept": "application/json"}
KINDS = {"shirt": ("3", "55"), "pants": ("3", "56"), "hair": ("11", "20"), "tshirt": ("3", "57")}


def _get(url, binary=False, tries=3):
    for i in range(tries):
        try:
            r = urllib.request.urlopen(urllib.request.Request(url, headers=H), timeout=20)
            data = r.read()
            return data if binary else json.loads(data)
        except Exception as e:
            err = e; time.sleep(1 + i)
    raise err


def search(keyword, kind="shirt", limit=30, sort="1"):
    cat, sub = KINDS[kind]
    q = urllib.parse.urlencode({"Category": cat, "Subcategory": sub, "Keyword": keyword, "Limit": str(limit), "SortType": sort})
    d = _get("https://catalog.roblox.com/v2/search/items/details?" + q)
    return [(x["id"], x["name"], x.get("creatorName", "?"), x.get("assetType")) for x in d.get("data", []) if x.get("itemType") == "Asset"]


def _save(asset_id, name, data):
    folder = os.path.join(DIR, str(asset_id)); os.makedirs(folder, exist_ok=True)
    p = os.path.join(folder, name)
    with open(p, "wb") as f: f.write(data)
    return p


def raw_asset(asset_id):
    folder = os.path.join(DIR, str(asset_id))
    p = os.path.join(folder, "asset.bin")
    if os.path.exists(p): return open(p, "rb").read()
    data = _get(f"https://assetdelivery.roblox.com/v1/asset/?id={asset_id}", binary=True)
    _save(asset_id, "asset.bin", data)
    return data


def thumb(asset_id):
    p = os.path.join(DIR, str(asset_id), "thumb.png")
    if os.path.exists(p): return p
    d = _get(f"https://thumbnails.roblox.com/v1/assets?assetIds={asset_id}&size=420x420&format=Png")
    url = d["data"][0]["imageUrl"]
    return _save(asset_id, "thumb.png", _get(url, binary=True))


def _ids_in(data):
    txt = data.decode("latin-1")
    ids = re.findall(r"(?:rbxassetid://|asset/?\?id=|assetdelivery\.roblox\.com/v1/asset/\?id=)(\d+)", txt)
    return txt, ids


def clothing_template(asset_id):
    p = os.path.join(DIR, str(asset_id), "template.png")
    if os.path.exists(p): return p
    txt, ids = _ids_in(raw_asset(asset_id))
    if not ids: raise RuntimeError(f"no template id in {asset_id}")
    img = _get(f"https://assetdelivery.roblox.com/v1/asset/?id={ids[0]}", binary=True)
    return _save(asset_id, "template.png", img)


def accessory(asset_id):
    """Hair/hat: finds MeshId + TextureId inside the asset (XML or binary rbxm) and downloads both."""
    folder = os.path.join(DIR, str(asset_id))
    meta = os.path.join(folder, "accessory.json")
    if os.path.exists(meta): return json.load(open(meta))
    data = raw_asset(asset_id)
    txt, ids = _ids_in(data)
    out = {"raw": os.path.join(folder, "asset.bin"), "ids": ids, "mesh": None, "texture": None}
    for i in dict.fromkeys(ids):
        blob = _get(f"https://assetdelivery.roblox.com/v1/asset/?id={i}", binary=True)
        if blob[:8] == b"version " and out["mesh"] is None:
            out["mesh"] = _save(asset_id, f"mesh_{i}.mesh", blob)
        elif blob[:4] == b"\x89PNG" or blob[:3] == b"\xff\xd8\xff":
            if out["texture"] is None: out["texture"] = _save(asset_id, f"tex_{i}.png", blob)
        else:
            _save(asset_id, f"other_{i}.bin", blob)
    json.dump(out, open(meta, "w"), indent=1)
    return out
