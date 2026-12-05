"""blender -b 08_sister_blender/SisterMine.blend --python 08_sister_blender/scripts/render_my.py -- START END [OUTDIR] [frame,frame,...]
Final settings from render_pc.py (EEVEE 24 samples, screen raytracing, AgX MHC, 1440x2560 PNG).
Restartable: skips frames already on disk (placeholders)."""
import bpy, sys, os
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
sc = bpy.context.scene
start, end = (int(argv[0]), int(argv[1])) if len(argv) >= 2 else (sc.frame_start, sc.frame_end)
outdir = argv[2] if len(argv) >= 3 else "final_my"
only = [int(x) for x in argv[3].split(",")] if len(argv) >= 4 else None
for o in bpy.data.objects:
    if o.name.startswith("TIMER_") or o.name == "LA_Outline": o.hide_render = True
e = sc.eevee
try: e.shadow_pool_size = '512'
except Exception as ex: print("pool", ex)
e.taa_render_samples = 24
e.use_raytracing = True; e.ray_tracing_method = 'SCREEN'; e.ray_tracing_options.resolution_scale = '2'
e.use_shadows = True; e.shadow_ray_count = 2; e.shadow_step_count = 8
e.use_fast_gi = True; e.fast_gi_ray_count = 4
sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_depth = '8'
out = bpy.path.abspath(f"//frames/{outdir}/"); os.makedirs(out, exist_ok=True)
if only:
    for f in only:
        sc.frame_set(f); sc.render.filepath = out + f"f_{f:04d}"; bpy.ops.render.render(write_still=True)
else:
    sc.render.filepath = out + "f_"; sc.render.use_overwrite = False; sc.render.use_placeholder = True
    sc.frame_start, sc.frame_end = start, end
    bpy.ops.render.render(animation=True)
print("RENDER DONE", start, end)
