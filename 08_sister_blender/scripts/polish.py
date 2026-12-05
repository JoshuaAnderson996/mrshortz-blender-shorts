"""Final-look render settings (exec after build)."""
import bpy
sc = bpy.context.scene
e = sc.eevee
e.taa_render_samples = 24
e.use_raytracing = True
e.ray_tracing_method = 'SCREEN'
o = e.ray_tracing_options
o.resolution_scale = '2'
try: o.use_denoise = True
except Exception: pass
e.use_shadows = True
e.shadow_ray_count = 2
e.shadow_step_count = 8
e.use_fast_gi = True
e.fast_gi_ray_count = 4
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: sc.view_settings.look = 'None'
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1080, 1920, 100
sc.render.film_transparent = False
