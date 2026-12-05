# Showcase camera tour (ours, not Qwen's): fly in over the lake, skim the water, orbit, pass the lanterns, pull out.
# The scene's own dawn animation (frames 1-240) is time-stretched x2 so the light still runs pre-dawn -> morning.
import bpy, os
sc = bpy.context.scene
sc.render.frame_map_old = 100; sc.render.frame_map_new = 200
sc.frame_start = 1; sc.frame_end = 480
tgt = bpy.data.objects.new("tour_target", None); sc.collection.objects.link(tgt)
cd = bpy.data.cameras.new("tour_cam"); cd.lens = 32; cd.clip_end = 2000
cam = bpy.data.objects.new("tour_cam", cd); sc.collection.objects.link(cam)
c = cam.constraints.new("TRACK_TO"); c.target = tgt; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
K = [  # frame, camera position, look-at
    (1,   (20, -220, 3),  (0, 0, 8)),
    (96,  (6, -70, 1.6),  (0, 0, 10)),
    (160, (-34, -30, 9),  (0, 0, 12)),
    (225, (-36, 22, 16),  (0, 0, 14)),
    (280, (6, 40, 22),    (0, 0, 16)),
    (330, (7, -11, 8),    (1.6, -4.2, 9)),
    (370, (-6, -10, 15),  (-1.4, -3.6, 15)),
    (420, (16, -46, 1.1), (0, 0, 11)),
    (480, (50, -170, 52), (0, 0, 10)),
]
for f, p, t in K:
    cam.location = p; cam.keyframe_insert("location", frame=1 + (f - 1) / 2)
    tgt.location = t; tgt.keyframe_insert("location", frame=1 + (f - 1) / 2)
sc.camera = cam
if os.environ.get("TOUR_PREVIEW") == "1":
    sc.render.resolution_percentage = 25; sc.cycles.samples = 16
