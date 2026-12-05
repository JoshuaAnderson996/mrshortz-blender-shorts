import bpy, os
B = (os.environ.get("MRSHORTZ_ROOT") or os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))) + "/08_sister_blender"
d = os.path.join(B, "frames", "final_v7")
files = sorted(f for f in os.listdir(d) if f.startswith("f_") and f.endswith(".png"))
sc = bpy.data.scenes.new("ENC")
bpy.context.window_manager.windows[0].scene = sc if bpy.context.window_manager.windows else None
sc.render.fps = 24
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = 1440, 2560, 100
sc.sequence_editor_create()
ed = sc.sequence_editor
strips = ed.strips if hasattr(ed, "strips") else ed.sequences
st = strips.new_image("seq", os.path.join(d, files[0]), 1, 1)
for f in files[1:]:
    st.elements.append(f)
sc.frame_start = 1; sc.frame_end = len(files)
sc.view_settings.view_transform = 'Standard'; sc.view_settings.look = 'None'
st.colorspace_settings.name = 'sRGB'
r = sc.render
try: r.image_settings.media_type = 'VIDEO'
except Exception as ex: print('media_type', ex)
r.image_settings.file_format = 'FFMPEG'
r.ffmpeg.format = 'MPEG4'; r.ffmpeg.codec = 'H264'
r.ffmpeg.constant_rate_factor = 'PERC_LOSSLESS'; r.ffmpeg.ffmpeg_preset = 'GOOD'
r.ffmpeg.audio_codec = 'NONE'
os.makedirs(os.path.join(B, "renders"), exist_ok=True)
r.filepath = os.path.join(B, "renders", "SisterCopies_v7_raw.mp4")
r.use_sequencer = True
print("frames", len(files))
bpy.ops.render.render(animation=True, scene=sc.name)
print("ENC_DONE")
