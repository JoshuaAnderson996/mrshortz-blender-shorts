"""Run on the PC:
  blender -b SisterCopies.blend --python scripts/render_pc.py -- 400 1162
Renders frames START..END at 1440x2560 into frames/final_v7/ next to the .blend (skips frames already there)."""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
start, end = (int(argv[0]), int(argv[1])) if len(argv) >= 2 else (1, 1162)
sc = bpy.context.scene
# REMAP Mac texture paths -> folders copied next to 08_sister_blender (e.g. Downloads\04_blender, Downloads\Roblox Starter Rigs)
ROOT = os.path.dirname(bpy.path.abspath("//").rstrip("\\/"))
miss = []
for im in bpy.data.images:
    if im.source != 'FILE' or im.packed_file or not im.filepath: continue
    fp = im.filepath.replace("/", "\\")
    key = "RobloxClaudeAnimation\\"
    if key in fp:
        fp = os.path.join(ROOT, fp.split(key, 1)[1])
        im.filepath = fp
    if not os.path.exists(bpy.path.abspath(im.filepath)): miss.append(im.filepath)
    else:
        try: im.reload()
        except Exception: pass
print("MISSING TEXTURES:", len(miss)); [print("  ", m) for m in miss[:40]]
if miss and "--allow-missing" not in sys.argv:
    raise SystemExit("textures missing - copy them first")
for o in bpy.data.objects:
    if o.name.startswith("TIMER_") or o.name == "LA_Outline":
        o.hide_render = True
e = sc.eevee
try:
    bpy.context.preferences.system.gl_texture_limit = 'CLAMP_2048'
except Exception as ex: print("texlimit", ex)
try: e.shadow_pool_size = '256'
except Exception as ex: print("pool", ex)
e.taa_render_samples = 24
e.use_raytracing = True
e.ray_tracing_method = 'SCREEN'
e.ray_tracing_options.resolution_scale = '2'
e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 8
e.use_fast_gi = True; e.fast_gi_ray_count = 4
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
out = bpy.path.abspath("//frames/final_v7/")
os.makedirs(out, exist_ok=True)
sc.render.filepath = out + "f_"
sc.render.use_overwrite = False; sc.render.use_placeholder = True
sc.frame_start, sc.frame_end = start, end
# LOC_GROUPS: only keep the set that this frame range is in (saves GPU memory)
LOC_GROUPS = {
  "home": ["H_Cottage", "H_Suburb", "H_American", "STREET"],
  "kitchen": ["SET_Kitchen"], "class": ["SET_Class"],
  "yard": ["SET_School", "YARD", "P_Trash", "P_Playground", "P_Bench"],
  "court": ["SET_Court", "COURT_BENCH"], "store": ["SET_Store"], "living": ["SET_Living"]}
SEGS = [(1, 125, "home"), (126, 198, "kitchen"), (199, 292, "class"), (293, 632, "yard"), (633, 775, "court"),
        (776, 968, "store"), (969, 1000, "home"), (1001, 1094, "living"), (1095, 1162, "home")]
locs = {g for a, b, g in SEGS if not (b < start or a > end)}
if len(locs) == 1:
    keep = locs.pop()
    for g, names in LOC_GROUPS.items():
        for n in names:
            c = bpy.data.collections.get(n)
            if c and g != keep:
                c.hide_render = True
    print("LOCATION ONLY:", keep)
# use the GPU if Cycles prefs exist (EEVEE uses the GPU automatically)
print(f"Rendering {start}-{end} to {out}")
bpy.ops.render.render(animation=True)
print("DONE")
