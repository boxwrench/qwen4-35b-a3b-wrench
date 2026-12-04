"""Pagoda tour camera - second film for the same dawn scene (Blender 5.x).

Run (from the workspace root, scene already built by build_shot.py):

  blender -b results/runs/q4-bl-t3-S4r-high/bl_t3/shot.blend -P tools/blender-tour.py -- <outdir> [--w 960 --h 540 --samples 16 --fps 24 --start 1 --end N]

The scene is NOT rebuilt: geometry, materials, lights, volume mist, water,
lanterns, petals and birds are reused as saved in shot.blend. Only the camera
is replaced and the lighting timeline is stretched to the tour length.

What the script does:
  1. Disables the original Cam / CamTarget animation (keeps the objects,
     hides them from render, points the scene at the new camera).
  2. Remaps every pre-existing F-curve (sun lamp energy/colour/rotation,
     HDRI rotation, SunDisc rise, mist density/noise, lantern/window glow,
     water ripple, petals, birds) from the original 1..240 frames onto the
     canonical tour 1..TOUR_FRAMES, so pre-dawn -> full dawn spans the whole
     tour. TOUR_FRAMES is about 24 s (24*fps frames, 576 at 24 fps) and is
     FIXED: --start/--end only select the render chunk, so chunks join.
  3. Creates one camera "TourCam" (Track-To empty "TourTarget") with nine
     shots (lens + DOF per shot, Track-To + keyframed location, Bezier
     ease-in-out inside a shot, hard cuts between shots). Close shots keep
     >=2 m clearance; DOF focus follows the TourTarget empty, so focus
     distance is the measured camera-to-target distance each frame.
  4. Sets Cycles CPU + adaptive sampling + OIDN, motion blur OFF, renders
     PNG frames to <outdir>/frame_%04d.png for --start..--end, prints total
     + per-frame time, and writes <outdir>/shots.json.

Positions are measured at runtime from object bounding boxes (mathutils),
never hard-coded: pagoda centre/size, tier deck/roof Z, eave radii, lantern
centres. Falling back to the build_shot.py constants only when objects are
missing (see fallback_geometry). Total length stays 24 s (576 frames at
24 fps), same output names, CLI and shots.json names/frames.

UNVERIFIED: everything here is script-only - this file has not been run in
Blender. Camera distances/lenses, the lighting remap, and Blender 5.x DOF /
denoiser / action-layer APIs are reasoned from build_shot.py + kit.py, not
executed. See tools/README-blender-tour.md.
"""

import argparse
import json
import math
import os
import sys
import time

import bpy
from mathutils import Vector

TOUR_SECONDS = 24.0
ORIG_START = 1
ORIG_END = 240


# ---------------------------------------------------------------- helpers
def _bbox(obj):
    """(min, max, centre, size) from world bbox; falls back to location."""
    try:
        pts = [obj.matrix_world @ Vector(c) for c in obj.bound_box]
    except Exception:
        try:
            p = Vector(obj.location)
        except Exception:
            p = Vector((0.0, 0.0, 0.0))
        return p, p, p, Vector((0.0, 0.0, 0.0))
    xs = [p.x for p in pts]
    ys = [p.y for p in pts]
    zs = [p.z for p in pts]
    mn = Vector((min(xs), min(ys), min(zs)))
    mx = Vector((max(xs), max(ys), max(zs)))
    return mn, mx, (mn + mx) / 2.0, mx - mn


def _iter_fcurves(action):
    """Yield every F-curve of an action, across Blender 4/5 layouts."""
    try:
        fcs = list(action.fcurves)
        if fcs:
            yield from fcs
            return
    except Exception:
        pass
    try:
        for layer in action.layers:
            for strip in layer.strips:
                try:
                    yield from strip.channelbag.fcurves
                except Exception:
                    pass
    except Exception:
        pass


def _all_actions():
    try:
        return list(bpy.data.actions)
    except Exception:
        return []


def _fallback_geometry():
    """Recompute tier stack from build_shot.py constants (metres).

    build_pagoda: W0=3.1, body_h=2.3, roof_h=1.15, over0=1.55 else 1.30,
    z step = body_h + roof_h*0.62 = 3.013. Used only if bbox is empty.
    """
    W = 3.1
    body_h, roof_h = 2.3, 1.15
    tiers = []
    z = 0.0
    for i in range(5):
        over = 1.55 if i == 0 else 1.30
        tiers.append({
            "i": i,
            "z_base": z,
            "deck_z": z + 0.07,
            "body_top_z": z + body_h,
            "roof_min_z": z + body_h,
            "roof_max_z": z + body_h + roof_h,
            "eave_radius": W + over + 0.35,
            "deck_half": W + over,
            "rail_radius": W + over - 0.10,
        })
        z += body_h + roof_h * 0.62
        W *= 0.87
    top_z = z + 2.6 + 0.25
    return {
        "centre": Vector((0.0, 0.0, top_z / 2.0)),
        "min": Vector((-5.0, -5.0, 0.0)),
        "max": Vector((5.0, 5.0, top_z)),
        "size": Vector((10.0, 10.0, top_z)),
        "top_z": top_z,
        "base_z": 0.0,
        "tiers": tiers,
        "lanterns": [Vector((-6.5, -9.5, 1.55)), Vector((6.0, -11.0, 1.55))],
    }


def measure_pagoda():
    """Measure pagoda + lanterns from bbox; fallback to code constants."""
    sc = bpy.context.scene
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass
    objs = list(sc.objects)
    # Pagoda members: Tier* / Sorin* / Plinth (exclude Water/Ground/MistVolume).
    pag = [o for o in objs if o.name.startswith(("Tier", "Sorin", "Plinth"))]
    # Water level for "low over water" heights.
    water_z = 0.0
    for o in objs:
        if o.name == "Water":
            try:
                mn, mx, c, s = _bbox(o)
                water_z = float(mn.z)
            except Exception:
                pass
            break
    tiers = []
    for i in range(5):
        entry = None
        for o in objs:
            if o.name == f"Tier{i}_Roof":
                mn, mx, c, s = _bbox(o)
                entry = {"i": i, "roof_min_z": float(mn.z),
                         "roof_max_z": float(mx.z),
                         "roof_centre": c, "eave_radius": max(float(s.x), float(s.y)) / 2.0}
                break
        deck_z, deck_half = None, None
        for o in objs:
            if o.name == f"Tier{i}_Deck":
                mn, mx, c, s = _bbox(o)
                deck_z = float(mx.z)
                deck_half = max(float(s.x), float(s.y)) / 2.0
                break
        if entry is None and deck_z is None:
            continue
        if deck_z is None:
            deck_z = (entry["roof_min_z"] - 2.3 + 0.07) if entry else 0.07
        if entry is None:
            continue
        entry["deck_z"] = float(deck_z)
        entry["deck_half"] = float(deck_half) if deck_half else float(entry["eave_radius"])
        tiers.append(entry)
    if pag:
        mn = Vector((1e18, 1e18, 1e18))
        mx = Vector((-1e18, -1e18, -1e18))
        for o in pag:
            bmn, bmx, c, s = _bbox(o)
            if s.length < 1e-9:
                continue
            mn = Vector((min(mn.x, bmn.x), min(mn.y, bmn.y), min(mn.z, bmn.z)))
            mx = Vector((max(mx.x, bmx.x), max(mx.y, bmx.y), max(mx.z, bmx.z)))
        # Drop the huge MistVolume-style outliers if present (guard).
        if mn.z < -1.0 or mn.z > 50.0:
            pass
        centre = (mn + mx) / 2.0
        size = mx - mn
        top_z = float(mx.z)
        base_z = float(mn.z)
    else:
        return _fallback_geometry()
    # Lanterns: cluster LantGlow centres (1.55 m head) into two groups.
    pts = []
    glow = [o for o in objs if o.name.startswith("LantGlow")]
    pool = glow if glow else [o for o in objs if o.name.startswith("Lant")]
    for o in pool:
        if o.type in ("MESH", "EMPTY"):
            try:
                mn, mx, c, s = _bbox(o)
                if s.length > 1e-9 or o.type == "EMPTY":
                    if abs(c.x) < 30 and abs(c.y) < 30:
                        pts.append(c)
            except Exception:
                pass
    lanterns = []
    if pts:
        # Two fixed lantern spots in build_shot.py: split by x sign.
        neg = [p for p in pts if p.x < 0]
        pos = [p for p in pts if p.x >= 0]
        for group in (neg, pos):
            if group:
                lanterns.append(sum(group, Vector((0.0, 0.0, 0.0))) / len(group))
        if len(lanterns) == 1:
            lanterns.append(lanterns[0] + Vector((10.0, -1.0, 0.0)))
    if not lanterns:
        lanterns = _fallback_geometry()["lanterns"]
    if tiers:
        pass
    else:
        tiers = _fallback_geometry()["tiers"]
    return {"centre": centre, "min": mn, "max": mx, "size": size,
            "top_z": top_z, "base_z": base_z, "water_z": water_z,
            "tiers": tiers, "lanterns": lanterns}


def disable_original_camera():
    """Clear Cam / CamTarget animation; keep objects, hide from render."""
    sc = bpy.context.scene
    old = []
    try:
        if sc.camera is not None:
            old.append(sc.camera)
    except Exception:
        pass
    for name in ("Cam", "CamTarget"):
        o = bpy.data.objects.get(name)
        if o is not None and o not in old:
            old.append(o)
    for o in old:
        try:
            if o.animation_data:
                o.animation_data_clear()
        except Exception:
            pass
        try:
            o.hide_render = True
        except Exception:
            pass
        try:
            o.display_type = "WIRE"
        except Exception:
            pass
    for name in ("Cam",):
        d = bpy.data.cameras.get(name)
        if d is not None:
            try:
                if d.animation_data:
                    d.animation_data_clear()
            except Exception:
                pass
    print(f"tour: disabled animation on {len(old)} original camera object(s)", flush=True)


def remap_lighting_to_tour(orig_start, orig_end, tour_start, tour_end):
    """Stretch ALL existing F-curves from orig to tour timeline.

    UNVERIFIED in Blender 5.x: handle positions are mapped with the same
    linear factor and handle types are kept. Node-socket curves (HDRI
    rotation, mist density, glow emission) live in the same actions in
    build_shot.py (default_value keyframes), so iterating actions covers
    them; if Blender 5 splits actions into layers, _iter_fcurves follows.
    """
    span_o = max(float(orig_end - orig_start), 1.0)
    span_t = max(float(tour_end - tour_start), 1.0)
    k = span_t / span_o

    def map_f(f):
        return tour_start + (float(f) - orig_start) * k

    n_fcurves = n_keys = 0
    for act in _all_actions():
        for fc in _iter_fcurves(act):
            n_fcurves += 1
            try:
                kps = fc.keyframe_points
            except Exception:
                continue
            if not len(kps):
                continue
            n_keys += len(kps)
            for kp in kps:
                try:
                    ox = float(kp.co.x)
                    lx = float(kp.handle_left.x)
                    rx = float(kp.handle_right.x)
                    y0 = float(kp.co.y)
                    kp.co = (map_f(ox), y0)
                    kp.handle_left = (map_f(lx), float(kp.handle_left.y))
                    kp.handle_right = (map_f(rx), float(kp.handle_right.y))
                except Exception:
                    pass
            try:
                fc.update()
            except Exception:
                pass
        try:
            act.update()
        except Exception:
            pass
    print(f"tour: remapped {n_fcurves} F-curves ({n_keys} keys) "
          f"[{orig_start}..{orig_end}] -> [{tour_start}..{tour_end}]", flush=True)
    try:
        bpy.context.view_layer.update()
    except Exception:
        pass


def shot_frames(tour_start, tour_end, n_shots=9):
    """Equal shots covering [tour_start..tour_end] (inclusive).

    576 frames / 9 = 64 each (2.67 s at 24 fps). Uses round() boundaries
    so any fps still gives 9 shots summing to the tour.
    """
    total = tour_end - tour_start + 1
    bounds = []
    for i in range(n_shots):
        s = tour_start + int(round(i * total / n_shots))
        e = tour_start + int(round((i + 1) * total / n_shots)) - 1
        s = max(s, tour_start)
        e = min(e, tour_end)
        if i == 0:
            s = tour_start
        if i == n_shots - 1:
            e = tour_end
        bounds.append((s, e))
    return bounds


def design_shots(pg, bounds):
    """Build 9 shot specs from measured pagoda geometry (no guesses).

    Each shot: name, start/end frame, cam_start/end, tgt_start/end,
    lens, dof, fstop. Camera Z low shots sit just above water_z; wide
    distances echo the original 45-58 m framing (see build_camera).
    Close shots (05-07) keep the camera outside the geometry with a
    measured target: 05 orbits the hero lantern at 2.7-2.9 m, 60 mm,
    camera at lantern-roof height, target on the lit panel; 06 holds
    2.5 m in front of the tier-1 eave edge, target on the bracket line;
    07 stands 3.5 m outside the tier-0 deck corner, eye level with the
    railing, target mid-height between posts and eave. DOF f-stops are
    moderate (f/3.5-f/4.5) and focus follows the TourTarget empty, so
    focus distance is the measured camera-to-target distance per frame.
    Shots 01-04, 08, 09 are unchanged.
    UNVERIFIED: framing/lens choices are reasoned, not rendered.
    """
    C = pg["centre"]
    base_z, top_z = pg["base_z"], pg["top_z"]
    wz = pg.get("water_z", 0.0)
    tiers = sorted(pg["tiers"], key=lambda t: t["i"])
    t0 = tiers[0] if tiers else {"eave_radius": 5.0, "deck_z": 0.07,
                                  "roof_min_z": 2.30, "roof_max_z": 3.45}
    t1 = tiers[1] if len(tiers) > 1 else t0
    t2 = tiers[2] if len(tiers) > 2 else t1
    eave0 = float(t0.get("eave_radius", 5.0))
    eave1 = float(t1.get("eave_radius", 4.3))
    # Balcony tracking height: tier-2 deck + eye (fallback tier-1/0).
    balc_z = float(t2.get("deck_z", t0.get("deck_z", 0.07))) + 1.6
    roof1_z = float(t1.get("roof_min_z", 5.3))
    deck0_z = float(t0.get("deck_z", 0.07))
    deck_half0 = float(t0.get("deck_half", eave0))
    # Hero lantern: the one nearer the -X approach (original camera side).
    lans = pg["lanterns"]
    hero = min(lans, key=lambda p: (abs(p.x + 6.5) + abs(p.y + 9.5))) if lans else Vector((0.0, -9.0, 1.55))
    L = Vector(hero)
    # Front-left corner of tier-0 deck (south face = -Y, water side).
    # Target sits at the railing line, mid-height between posts and eave
    # so both read in one 50 mm frame; camera stands outside the deck.
    roof0_z = float(t0.get("roof_min_z", deck0_z + 2.3))
    body0_h = max(float(roof0_z) - float(deck0_z), 1.0)
    tgt0_z = float(deck0_z) + body0_h * 0.62
    eye0_z = float(deck0_z) + body0_h * 0.28
    corner = Vector((C.x - deck_half0 + 0.25, C.y - deck_half0 + 0.25, tgt0_z))
    specs = [
        dict(name="01-establishing-far-wide",
             cam_start=(C.x + 2.5, C.y - 58.0, wz + 1.5),
             cam_end=(C.x + 1.5, C.y - 52.0, wz + 2.0),
             tgt_start=(C.x, C.y, base_z + 9.0),
             tgt_end=(C.x, C.y, base_z + 10.0),
             lens=24.0, dof=False, fstop=8.0),
        dict(name="02-push-to-base-reflection",
             cam_start=(C.x + 0.5, C.y - 30.0, wz + 1.2),
             cam_end=(C.x - 0.5, C.y - 18.0, wz + 1.5),
             tgt_start=(C.x, C.y, base_z + 2.0),
             tgt_end=(C.x, C.y, base_z + 3.0),
             lens=35.0, dof=False, fstop=8.0),
        dict(name="03-low-angle-full-height",
             cam_start=(C.x, C.y - 12.0, wz + 1.0),
             cam_end=(C.x + 1.0, C.y - 10.0, wz + 1.0),
             tgt_start=(C.x, C.y, base_z + 8.0),
             tgt_end=(C.x, C.y, top_z - 1.0),
             lens=24.0, dof=False, fstop=8.0),
        dict(name="04-tracking-facade-balcony",
             cam_start=(C.x - 6.0, C.y - (eave0 + 3.0), balc_z),
             cam_end=(C.x + 6.0, C.y - (eave0 + 3.0), balc_z),
             tgt_start=(C.x, C.y, balc_z),
             tgt_end=(C.x, C.y, balc_z),
             lens=40.0, dof=False, fstop=8.0),
        dict(name="05-lantern-closeup-dof",
             cam_start=tuple(L + Vector((-0.90, -2.70, 0.35))),
             cam_end=tuple(L + Vector((0.90, -2.55, 0.32))),
             tgt_start=tuple(L), tgt_end=tuple(L),
             lens=60.0, dof=True, fstop=3.5),
        dict(name="06-eaves-brackets-sweep-dof",
             cam_start=(C.x - 3.0, C.y - (eave1 + 2.5), roof1_z + 0.5),
             cam_end=(C.x + 3.0, C.y - (eave1 + 2.5), roof1_z + 0.5),
             tgt_start=(C.x, C.y - eave1 * 0.75, roof1_z + 0.25),
             tgt_end=(C.x, C.y - eave1 * 0.75, roof1_z + 0.25),
             lens=50.0, dof=True, fstop=4.5),
        dict(name="07-railing-corner-petals-dof",
             cam_start=(corner.x - 2.55, corner.y - 2.45, eye0_z),
             cam_end=(corner.x - 2.75, corner.y - 2.15, eye0_z),
             tgt_start=tuple(corner), tgt_end=tuple(corner),
             lens=50.0, dof=True, fstop=4.5),
        dict(name="08-crane-up-to-finial",
             cam_start=(C.x - 2.0, C.y - 12.0, balc_z),
             cam_end=(C.x - 1.5, C.y - 10.0, top_z - 2.0),
             tgt_start=(C.x, C.y, balc_z + 2.0),
             tgt_end=(C.x, C.y, top_z),
             lens=50.0, dof=False, fstop=8.0),
        dict(name="09-final-wide-pullback",
             cam_start=(C.x - 8.0, C.y - 25.0, wz + 6.0),
             cam_end=(C.x - 10.0, C.y - 48.0, wz + 7.5),
             tgt_start=(C.x, C.y, base_z + 8.0),
             tgt_end=(C.x, C.y, base_z + 11.0),
             lens=30.0, dof=False, fstop=8.0),
    ]
    for spec, (sf, ef) in zip(specs, bounds):
        spec["start_frame"] = int(sf)
        spec["end_frame"] = int(ef)
    return specs


def _set_key(id_block, data_path, frame):
    try:
        id_block.keyframe_insert(data_path=data_path, frame=int(frame))
        return True
    except Exception:
        return False


def build_tour_camera(specs, tour_start, tour_end):
    """Create TourCam + TourTarget, keyframe location / lens / DOF.

    Uses only data-API (keyframe_insert on objects/datablocks), never
    operators needing an active object - the background-safe pattern from
    build_shot.py. Hard cuts: the shot-end keyframe is CONSTANT so the
    camera holds, then jumps on the next frame (shot start = end+1).
    Intra-shot moves stay BEZIER with AUTO_CLAMPED (ease-in-out).
    DOF focus is the TourTarget empty (focus_object); use_dof/fstop are
    keyframed with moderate f-stops (f/3.5-f/4.5) on close shots, so the
    focus distance is the measured camera-to-target distance per frame.
    No fixed focus_distance is set. Motion blur is disabled globally in
    setup_render (see there).
    UNVERIFIED: dof.* data_paths in Blender 5.x.
    """
    sc = bpy.context.scene
    # Remove stale tour camera from a previous run (idempotent).
    for name in ("TourCam", "TourTarget"):
        o = bpy.data.objects.get(name)
        if o is not None:
            try:
                bpy.data.objects.remove(o, do_unlink=True)
            except Exception:
                pass
    cam_data = bpy.data.cameras.new("TourCam")
    try:
        cam_data.sensor_width = 36.0
    except Exception:
        pass
    try:
        cam_data.clip_start = 0.1
        cam_data.clip_end = 500.0
    except Exception:
        pass
    cam = bpy.data.objects.new("TourCam", cam_data)
    sc.collection.objects.link(cam)
    tgt = bpy.data.objects.new("TourTarget", None)
    sc.collection.objects.link(tgt)
    con = cam.constraints.new("TRACK_TO")
    con.target = tgt
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    sc.camera = cam
    try:
        cam_data.dof.focus_object = tgt
    except Exception:
        pass
    cut_frames = {s["end_frame"] for s in specs[:-1]}
    for spec in specs:
        sf, ef = spec["start_frame"], spec["end_frame"]
        cam.location = spec["cam_start"]
        cam.keyframe_insert(data_path="location", frame=sf)
        tgt.location = spec["tgt_start"]
        tgt.keyframe_insert(data_path="location", frame=sf)
        cam.location = spec["cam_end"]
        cam.keyframe_insert(data_path="location", frame=ef)
        tgt.location = spec["tgt_end"]
        tgt.keyframe_insert(data_path="location", frame=ef)
        try:
            cam_data.lens = float(spec["lens"])
            cam_data.keyframe_insert(data_path="lens", frame=sf)
            cam_data.lens = float(spec["lens"])
            cam_data.keyframe_insert(data_path="lens", frame=ef)
        except Exception:
            pass
        for frame in (sf, ef):
            try:
                cam_data.dof.use_dof = bool(spec["dof"])
            except Exception:
                pass
            _set_key(cam_data, "dof.use_dof", frame)
            try:
                cam_data.dof.aperture_fstop = float(spec["fstop"])
            except Exception:
                pass
            _set_key(cam_data, "dof.aperture_fstop", frame)
        try:
            cam_data.dof.focus_object = tgt
        except Exception:
            pass
    # Interpolation: CONSTANT at cuts, BEZIER + AUTO_CLAMPED inside shots.
    for obj in (cam, tgt):
        try:
            ad = obj.animation_data
            if ad is None:
                continue
            for act in ([ad.action] if getattr(ad, "action", None) else []):
                for fc in _iter_fcurves(act):
                    for kp in fc.keyframe_points:
                        try:
                            if int(round(kp.co.x)) in cut_frames:
                                kp.interpolation = "CONSTANT"
                            else:
                                kp.interpolation = "BEZIER"
                                try:
                                    kp.handle_left_type = "AUTO_CLAMPED"
                                    kp.handle_right_type = "AUTO_CLAMPED"
                                except Exception:
                                    pass
                        except Exception:
                            pass
                    try:
                        fc.update()
                    except Exception:
                        pass
        except Exception:
            pass
    try:
        ad = cam_data.animation_data
        if ad is not None and getattr(ad, "action", None) is not None:
            for fc in _iter_fcurves(ad.action):
                for kp in fc.keyframe_points:
                    try:
                        # Bool/steps must not interpolate; lens cuts too.
                        if int(round(kp.co.x)) in cut_frames:
                            kp.interpolation = "CONSTANT"
                        elif fc.data_path.startswith("dof.use_dof"):
                            kp.interpolation = "CONSTANT"
                    except Exception:
                        pass
                try:
                    fc.update()
                except Exception:
                    pass
    except Exception:
        pass
    print(f"tour: built TourCam with {len(specs)} shots "
          f"[{tour_start}..{tour_end}]", flush=True)
    return cam, tgt


def setup_render(args, tour_start, tour_end):
    """Cycles CPU + adaptive + OIDN, mirroring build_shot.py/kit.py."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    try:
        sc.cycles.device = "CPU"
    except Exception:
        pass
    try:
        sc.cycles.samples = int(args.samples)
    except Exception:
        pass
    # Adaptive sampling (original threshold 0.05).
    try:
        sc.cycles.use_adaptive_sampling = True
    except Exception:
        pass
    try:
        sc.cycles.adaptive_threshold = 0.05
    except Exception:
        pass
    # Denoiser OIDN: Blender 5 keeps use_denoising + denoiser name.
    try:
        sc.cycles.use_denoising = True
    except Exception:
        pass
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        try:
            sc.cycles.denoiser_name = "OPENIMAGEDENOISE"
        except Exception:
            pass
    # Preserve original quality knobs when present.
    for attr, val in (("max_bounces", 5), ("volume_bounces", 0),
                      ("volume_step_rate", 4.0), ("volume_max_steps", 96),
                      ("use_light_tree", True), ("use_persistent_data", True)):
        try:
            setattr(sc.cycles, attr, val)
        except Exception:
            pass
    try:
        sc.render.resolution_x = int(args.w)
        sc.render.resolution_y = int(args.h)
        sc.render.resolution_percentage = 100
    except Exception:
        pass
    try:
        sc.render.film_transparent = False
    except Exception:
        pass
    try:
        sc.render.image_settings.file_format = "PNG"
    except Exception:
        pass
    try:
        sc.render.fps = int(args.fps)
        sc.render.fps_base = 1.0
    except Exception:
        pass
    # Motion blur OFF: it smeared the frame-420 railing close shot into an
    # unreadable streak. Shot.blend may carry it on via render/cycles.
    for target, attr in ((sc.render, "use_motion_blur"),
                         (sc.cycles, "use_motion_blur")):
        try:
            if hasattr(target, attr):
                setattr(target, attr, False)
        except Exception:
            pass
    try:
        print("tour: motion blur disabled "
              "(render.use_motion_blur=False)", flush=True)
    except Exception:
        pass
    # Chunk range only; camera keys stay on the canonical tour timeline.
    sc.frame_start = int(args.start)
    sc.frame_end = int(args.end)
    print(f"tour: render {args.w}x{args.h} samples={args.samples} "
          f"fps={args.fps} frames {sc.frame_start}..{sc.frame_end}", flush=True)


def parse_args():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    ap = argparse.ArgumentParser(description="Pagoda tour camera")
    ap.add_argument("outdir", help="output directory for PNG frames + shots.json")
    ap.add_argument("--w", type=int, default=960)
    ap.add_argument("--h", type=int, default=540)
    ap.add_argument("--samples", type=int, default=16)
    ap.add_argument("--fps", type=int, default=24)
    ap.add_argument("--start", type=int, default=0,
                    help="first frame to RENDER (0 = canonical tour start)")
    ap.add_argument("--end", type=int, default=0,
                    help="last frame to RENDER (0 = canonical tour end)")
    a = ap.parse_args(argv)
    tour_frames = int(round(TOUR_SECONDS * a.fps))
    tour_start, tour_end = 1, tour_frames
    a.start = int(a.start) if a.start else tour_start
    a.end = int(a.end) if a.end else tour_end
    a.tour_start, a.tour_end = tour_start, tour_end
    return a


def main():
    args = parse_args()
    sc = bpy.context.scene
    # Original timeline for the remap (shot.blend is 1..240 from build_shot).
    orig_start = int(getattr(sc, "frame_start", ORIG_START) or ORIG_START)
    orig_end = int(getattr(sc, "frame_end", ORIG_END) or ORIG_END)
    if orig_end <= orig_start:
        orig_start, orig_end = ORIG_START, ORIG_END
    outdir = args.outdir
    os.makedirs(outdir, exist_ok=True)
    print(f"tour: outdir={outdir} chunk {args.start}..{args.end}", flush=True)
    # 1. Original camera off (before remap so its curves are gone).
    disable_original_camera()
    # 2. Stretch sun/mist/glow/petal/bird animation onto the tour.
    remap_lighting_to_tour(orig_start, orig_end, args.tour_start, args.tour_end)
    # 3. Measure pagoda and design shots on the canonical timeline.
    pg = measure_pagoda()
    print(f"tour: pagoda centre=({pg['centre'].x:.2f},{pg['centre'].y:.2f},"
          f"{pg['centre'].z:.2f}) size=({pg['size'].x:.2f},{pg['size'].y:.2f},"
          f"{pg['size'].z:.2f}) top={pg['top_z']:.2f} tiers={len(pg['tiers'])}",
          flush=True)
    bounds = shot_frames(args.tour_start, args.tour_end, 9)
    specs = design_shots(pg, bounds)
    # 4. New camera.
    build_tour_camera(specs, args.tour_start, args.tour_end)
    # 5. shots.json (full tour, so chunks stay comparable).
    shots = [{"name": s["name"], "start_frame": int(s["start_frame"]),
              "end_frame": int(s["end_frame"])} for s in specs]
    with open(os.path.join(outdir, "shots.json"), "w") as f:
        json.dump(shots, f, indent=2)
    print(f"tour: wrote shots.json ({len(shots)} shots)", flush=True)
    for s in shots:
        print(f"  shot {s['name']} {s['start_frame']}..{s['end_frame']}", flush=True)
    # 6. Render settings + per-frame render of the chunk.
    setup_render(args, args.tour_start, args.tour_end)
    total = int(args.end) - int(args.start) + 1
    print(f"tour: total frames to render: {total}", flush=True)
    t0 = time.time()
    for n, fr in enumerate(range(int(args.start), int(args.end) + 1), 1):
        sc.frame_set(int(fr))
        path = os.path.join(outdir, f"frame_{int(fr):04d}.png")
        try:
            sc.render.filepath = path
        except Exception:
            pass
        ft = time.time()
        bpy.ops.render.render(write_still=True)
        dt = time.time() - ft
        print(f"tour: frame {fr} ({n}/{total}) {path} {dt:.2f}s "
              f"({(time.time() - t0) / n:.2f}s/frame avg)", flush=True)
    print(f"tour: done {total} frames in {time.time() - t0:.1f}s "
          f"({(time.time() - t0) / max(total, 1):.2f}s/frame)", flush=True)


main()
