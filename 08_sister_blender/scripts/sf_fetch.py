"""Download Sketchfab glTF zips (commercial-OK licenses only) into 04_blender/assets/sketchfab/<uid>/ and credit them.
Usage: python3 sf_fetch.py <uid> [<uid> ...]   (token read from .sketchfab_token, never printed)"""
import json, os, sys, urllib.request, zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ASSETS = os.path.join(ROOT, "04_blender", "assets", "sketchfab")
CREDITS = os.path.join(ROOT, "CREDITS.md")
BAD = ("NonCommercial", "NoDerivs", "Editorial")
TOKEN = open(os.path.join(ROOT, ".sketchfab_token")).read().strip()


def get(url, auth=False):
    h = {"User-Agent": "RobloxClaudeAnimation/1.0"}
    if auth: h["Authorization"] = "Token " + TOKEN
    return urllib.request.urlopen(urllib.request.Request(url, headers=h), timeout=120).read()


def fetch(uid):
    folder = os.path.join(ASSETS, uid)
    if os.path.isdir(folder) and any(f.endswith((".gltf", ".glb")) for _, _, fs in os.walk(folder) for f in fs):
        return "cached"
    meta = json.loads(get(f"https://api.sketchfab.com/v3/models/{uid}"))
    lic = (meta.get("license") or {}).get("label", "?")
    if any(b in lic for b in BAD): return "license " + lic
    d = json.loads(get(f"https://api.sketchfab.com/v3/models/{uid}/download", auth=True))
    os.makedirs(folder, exist_ok=True)
    zp = os.path.join(folder, "model.zip")
    open(zp, "wb").write(get(d["gltf"]["url"]))
    zipfile.ZipFile(zp).extractall(folder); os.remove(zp)
    line = (f"- **{meta['name']}** by {meta['user']['displayName']} (@{meta['user']['username']}) — {lic} — "
            f"https://sketchfab.com/3d-models/{uid}\n")
    ex = open(CREDITS).read() if os.path.exists(CREDITS) else "# Credits\n\n## Sketchfab models\n"
    if uid not in ex: open(CREDITS, "w").write(ex + line)
    return "ok " + meta["name"]


if __name__ == "__main__":
    for u in sys.argv[1:]:
        try: print(u, fetch(u), flush=True)
        except Exception as e: print(u, "ERR", e, flush=True)
    print("DONE", flush=True)
