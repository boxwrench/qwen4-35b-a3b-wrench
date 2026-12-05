# Re-render overrides (ours, not Qwen's): HIP on one R9700, Qwen's authored mist volume back on,
# its fallback fog sheets off, more samples. Env: RR_SAMPLES, RR_VARIANT (vol|sheets)
import bpy, os
sc = bpy.context.scene
p = bpy.context.preferences.addons["cycles"].preferences
p.compute_device_type = "HIP"; p.get_devices()
for d in p.devices: d.use = (d.type == "HIP")
print("devices:", [(d.name, d.type, d.use) for d in p.devices])
sc.cycles.device = "GPU"
sc.cycles.samples = int(os.environ.get("RR_SAMPLES", "256"))
v = os.environ.get("RR_VARIANT", "vol")
for o in bpy.data.objects:
    mats = [s.material.name for s in o.material_slots if s.material]
    if o.name == "mist_volume": o.hide_render = (v != "vol")
    elif "fog_sheet" in mats: o.hide_render = (v == "vol")
sc.render.filepath = os.environ.get("RR_OUT", "//rr/f_")
if os.environ.get("RR_FIXSURF") == "1":
    # Qwen's mist material still had new_mat()'s default Principled BSDF wired to Surface, so the
    # 340x560x56 m box was an opaque shell around the whole set (sun blocked -> black frame).
    nt = bpy.data.materials["mist"].node_tree
    out = nt.nodes["Material Output"]
    for l in list(out.inputs["Surface"].links): nt.links.remove(l)
    print("mist surface link removed")
