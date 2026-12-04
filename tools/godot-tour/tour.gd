extends Node
## Tour autoload (registered as `Tour` in a COPY of the pagoda project).
##
## Active only when env PGTOUR=1. When active it disables the walker, makes its
## own Camera3D current, and steps that camera along a 10-shot path (about 60 s
## at 24 fps = 1440 frames) with one step per rendered frame (`_process`), so
## it records correctly under `godot --fixed-fps 24`.
##
## Geometry is read from results/runs/q4-gd-t3-S4r-high/gd_t3/game/pagoda.gd
## (voxel edge E=0.5 m, FH=8 voxels = 4 m floor-to-floor, widths below).
## To adjust a shot, edit its constants in the _shot_* functions.
## UNVERIFIED: this file was written without running Godot.

const FPS := 24
const EYE := 1.7  # eye height above the floor, m (player capsule is 1.8 m)
# Frame counts per shot (sum = 1440 = 60 s at 24 fps).
const F1 := 108
const F2 := 108
const F3 := 72
const F4 := 96
const F5 := 48
const F6 := 96
const F7 := 624
const F8 := 144
const F9 := 72
const F10 := 72
const TOTAL := 1440
const LIGHT_ENERGY := 3.0  # travelling interior light peak (task: 2 to 4)
const LIGHT_RANGE := 10.0  # metres (task: 8 to 12)
const AMBIENT_BUMP := 0.35  # extra ambient while inside (a little)
# Day-night: main.gd `t` (PGT) with DAY_LENGTH=150 s. t=31 is late afternoon
# (sun_alt ~ +0.27, golden), t=38 is dusk (sun_alt ~ -0.02, lanterns ~0.96).
const T_START := 31.0
const T_END := 38.0

var _active := false
var _setup_done := false
var _cam: Camera3D
var _light: OmniLight3D
var _main: Node
var _pagoda = null  # untyped: pagoda.gd `set_lantern_level` is a script method
var _env: Environment
var _frame := 0
var _frame_limit := -1
var _climb_pts: Array = []
var _climb_frames: Array = []  # cumulative frame offset per climb point

func floor_eye(i: int) -> float:
	# Walking floor top = i*FH*E + 0.25 = i*4.0 + 0.25 m (pagoda._emit puts the
	# collider top at i*4.0 + 0.25 and the voxel top face there too; see README).
	# Eye is EYE above it.
	return float(i) * 4.0 + 0.25 + EYE

func _ready() -> void:
	if OS.get_environment("PGTOUR") != "1":
		set_process(false)
		return
	var s := OS.get_environment("PGTOURFRAMES")
	if s != "":
		_frame_limit = int(s)

func _process(_delta: float) -> void:
	if not _setup_done:
		if not _try_setup():
			return
		_setup_done = true
		_active = true
	_frame += 1
	var n: int = _frame - 1  # 0-based frame index
	_drive_time(n)
	_place(n)
	_apply_light(n)
	if _frame_limit > 0 and _frame >= _frame_limit:
		get_tree().quit()

func _drive_time(n: int) -> void:
	# Use the project's own time-of-day control: main.gd `t` (PGT hook).
	# main._process adds delta to t, but we overwrite it every frame, so the
	# drift is negligible. main also calls pagoda.set_lantern_level().
	if _main != null and _main.get("t") != null:
		var k: float = clampf(float(n) / float(TOTAL - 1), 0.0, 1.0)
		_main.t = T_START + (T_END - T_START) * k

func _try_setup() -> bool:
	var scene: Node = get_tree().current_scene
	if scene == null:
		return false
	var player: Node = scene.find_child("Player", true, false)
	if player == null:
		return false
	_main = scene
	# Disable the walker: stop physics/input so it cannot move or trigger the
	# top ending (player._check_top runs in _physics_process).
	player.set_physics_process(false)
	player.set_process(false)
	player.set_process_unhandled_input(false)
	if player.has_method("set_process_input"):
		player.set_process_input(false)
	player.set("velocity", Vector3.ZERO)
	var pcam: Node = player.find_child("Cam", true, false)
	if pcam != null:
		pcam.set("current", false)
	_cam = Camera3D.new()
	_cam.name = "TourCam"
	_cam.fov = 55.0  # matches the ending camera in main.gd
	_cam.near = 0.05
	_cam.far = 600.0
	_cam.current = true
	scene.add_child(_cam)
	# Warm travelling interior light (child of the camera so it travels with
	# it). Shadows off so it reads through the open shaft; range 10 m, peak
	# energy 3.0 (faded by _apply_light, so it is off outside).
	_light = OmniLight3D.new()
	_light.name = "TourLight"
	_light.light_color = Color(1.0, 0.62, 0.25)  # warm orange, like the lanterns
	_light.light_energy = 0.0
	_light.omni_range = LIGHT_RANGE
	_light.shadow_enabled = false
	_light.position = Vector3.ZERO
	_cam.add_child(_light)
	# Keep references for the ambient bump and the lantern boost. Both are
	# re-applied every frame; whether they survive main._process is
	# UNVERIFIED (autoload order); the Omni above is order-independent.
	_pagoda = scene.find_child("Pagoda", true, false)
	var env_obj: Object = _main.get("env")
	if env_obj != null:
		_env = env_obj as Environment
	Input.mouse_mode = Input.MOUSE_MODE_VISIBLE
	_build_climb()
	return true

func _ease(x: float) -> float:
	return x * x * (3.0 - 2.0 * x)

func _look(target: Vector3) -> void:
	# look_at needs a non-degenerate up; all shots keep a horizontal offset.
	_cam.look_at(target, Vector3.UP)

func _inside_factor(n: int) -> float:
	# 0 outside, 1 inside. Rises while paused at the doorway (so the pause
	# sees a lit hall), holds through the climb, fades during the balcony exit.
	var o1 := F1
	var o2 := o1 + F2
	var o3 := o2 + F3
	var o4 := o3 + F4
	var o5 := o4 + F5
	var o6 := o5 + F6
	var o7 := o6 + F7
	var o8 := o7 + F8
	if n < o4:
		return 0.0
	elif n < o5:
		var k: float = float(n - o4) / float(maxi(F5, 1))
		return 0.75 * _ease(clampf(k, 0.0, 1.0))
	elif n < o6:
		var k: float = float(n - o5) / float(maxi(F6, 1))
		return lerpf(0.75, 1.0, _ease(clampf(k, 0.0, 1.0)))
	elif n < o7:
		return 1.0
	elif n < o8:
		var m: int = n - o7
		var half: int = maxi(F8 / 2, 1)
		if m < half:
			var k: float = float(m) / float(half)
			return 1.0 - _ease(clampf(k, 0.0, 1.0))
		return 0.0
	return 0.0

func _apply_light(n: int) -> void:
	var inside: float = _inside_factor(n)
	if _light != null:
		_light.light_energy = LIGHT_ENERGY * inside
	# Ambient bump: recompute main's daylight curve from the driven `t`
	# (same constants as main._process: DAY_LENGTH 150, offset 37.5) and add
	# a little while inside, keeping the dusk look outside. UNVERIFIED vs
	# main._process order; the Omni is the order-independent fill.
	if _env != null and _main != null and _main.get("t") != null:
		var t: float = float(_main.get("t"))
		var phase: float = fmod(t + 37.5, 150.0) / 150.0
		var sun_alt: float = sin(phase * TAU)
		var day: float = clampf(sun_alt * 1.6 + 0.25, 0.0, 1.0)
		_env.ambient_light_energy = 0.08 + 0.5 * day + AMBIENT_BUMP * inside
	# Make the pagoda lanterns visible from inside: force them on while the
	# camera is in. Outside, leave main's dusk curve alone. UNVERIFIED vs
	# main._process order (main also calls set_lantern_level every frame).
	if inside > 0.01 and _pagoda != null:
		_pagoda.call("set_lantern_level", inside)

func _place(n: int) -> void:
	if n < F1:
		_shot1(float(n) / float(F1))
	elif n < F1 + F2:
		_shot2(float(n - F1) / float(F2))
	elif n < F1 + F2 + F3:
		_shot3(float(n - F1 - F2) / float(F3))
	elif n < F1 + F2 + F3 + F4:
		_shot4(float(n - F1 - F2 - F3) / float(F4))
	elif n < F1 + F2 + F3 + F4 + F5:
		_shot5(float(n - F1 - F2 - F3 - F4) / float(F5))
	elif n < F1 + F2 + F3 + F4 + F5 + F6:
		_shot6(float(n - F1 - F2 - F3 - F4 - F5) / float(F6))
	elif n < F1 + F2 + F3 + F4 + F5 + F6 + F7:
		_shot7(float(n - F1 - F2 - F3 - F4 - F5 - F6) / float(F7))
	elif n < F1 + F2 + F3 + F4 + F5 + F6 + F7 + F8:
		_shot8(float(n - F1 - F2 - F3 - F4 - F5 - F6 - F7) / float(F8))
	elif n < F1 + F2 + F3 + F4 + F5 + F6 + F7 + F8 + F9:
		_shot9(float(n - F1 - F2 - F3 - F4 - F5 - F6 - F7 - F8) / float(F9))
	else:
		_shot10(float(n - F1 - F2 - F3 - F4 - F5 - F6 - F7 - F8 - F9) / float(F10))

# 1: far wide approach from the grounds (spawn is at z=-19, apron edge z=-15).
func _shot1(t: float) -> void:
	var a := Vector3(8.0, 5.0, -32.0)
	var b := Vector3(-4.0, 3.5, -24.0)
	_cam.position = a.lerp(b, _ease(clampf(t, 0.0, 1.0)))
	_look(Vector3(0.0, 6.0, 0.0))

# 2: slow orbit, mid distance (radius 20 m around -Z, so the entrance shows).
func _shot2(t: float) -> void:
	var ang: float = lerpf(-0.96, 0.96, t)
	var r := 20.0
	_cam.position = Vector3(sin(ang) * r, 11.0, -cos(ang) * r)
	_look(Vector3(0.0, 10.0, 0.0))

# 3: close on eaves/brackets/lantern, +X side. Tier-0 eave outer half 7.5 m,
# brackets at x=6.5 m / y=2.5 m; ground lantern at (7, 1.5, 0).
func _shot3(t: float) -> void:
	var a := Vector3(11.0, 3.2, 4.5)
	var b := Vector3(8.2, 2.4, 1.8)
	_cam.position = a.lerp(b, _ease(clampf(t, 0.0, 1.0)))
	_look(Vector3(6.7, 2.4, 0.0))

# 4: walk toward the doorway and stop just outside it. Door on the -Z face
# (wall z=-6 m, gap x in [-1.25, 0.75]); apron top 0.5 m so eye is 2.2 m.
# Opening top is 2.25 m, so no duck is needed (see README, unverified).
func _shot4(t: float) -> void:
	_cam.position = Vector3(0.0, 2.2, lerpf(-10.5, -7.5, _ease(clampf(t, 0.0, 1.0))))
	_look(Vector3(0.0, 1.95, 3.0))

# 5: establishing pause at the doorway looking in (2 s hold, interior light
# fades up so the hall reads through the door). Distance to the wall plane
# is 1.5 m (see README clearance note).
func _shot5(_t: float) -> void:
	_cam.position = Vector3(0.0, 2.2, -7.5)
	_look(Vector3(0.0, 1.95, 3.0))

# 6: walk in through the doorway to the tier-0 hall centre, looking forward
# (+Z, stairs at the far end) with a slight up tilt. Eye settles from the
# apron (2.2 m) to the floor (1.95 m) after the threshold.
func _shot6(t: float) -> void:
	var k: float = _ease(clampf(t, 0.0, 1.0))
	_cam.position = Vector3(0.0, lerpf(2.2, 1.95, k), lerpf(-7.5, -0.5, k))
	_look(Vector3(0.0, 2.45, 4.5))

# 7: climb the stair runs tier by tier. Lane centres and eye heights come
# from pagoda.gd (see _build_climb); each frame the camera sits EYE above the
# current step top and looks 36 frames ahead along the path (plus 0.35 m up),
# so landing turns ease over 1.5 s and the view never locks onto a wall.
func _shot7(t: float) -> void:
	var frame: float = clampf(t, 0.0, 1.0) * float(F7)
	var pos := _climb_pos(frame)
	_cam.position = pos
	var ahead := _climb_pos(minf(frame + 36.0, float(F7 - 1)))
	# Dwell (arrival pause): hold on the next flight instead of a zero-length
	# look-ahead vector.
	if ahead.distance_to(pos) < 0.01:
		_look(Vector3(2.0, 7.5, 3.5))
	else:
		_look(ahead + Vector3(0.0, 0.35, 0.0))

func _climb_pos(frame: float) -> Vector3:
	if _climb_pts.is_empty():
		return Vector3.ZERO
	if frame <= 0.0:
		return _climb_pts[0]
	if frame >= float(F7 - 1):
		return _climb_pts[_climb_pts.size() - 1]
	var idx := 0
	while idx < _climb_frames.size() - 1 and frame >= float(_climb_frames[idx + 1]):
		idx += 1
	var f0: float = float(_climb_frames[idx])
	var f1: float = float(_climb_frames[idx + 1])
	var k: float = 0.0
	if f1 > f0:
		k = (frame - f0) / (f1 - f0)
	var a: Vector3 = _climb_pts[idx]
	var b: Vector3 = _climb_pts[idx + 1]
	return a.lerp(b, _ease(clamp(k, 0.0, 1.0)))

func _build_climb() -> void:
	# Floor eye heights (top + 1.7): 1.95 / 5.95 / 9.95 / 13.95 / 17.95 m.
	# Step eyes (voxel top + 1.7): run0 2.45..5.95, run1 6.45..9.95,
	# run2 10.45..13.95, run3 14.45..17.95. Lane centres zc 4.5/3.5/3.0/2.5.
	# Each entry: [waypoint, segment frames]. Segment frames sum to F7=624.
	# Hall reads: tier-0 hall (shot 6, 96) + walk to foot (72); every flight
	# 72 frames (3 s); first-landing pause 48 frames (2 s, holding on the next
	# flight); landing turns ease via the 36-frame look-ahead (>= 1.5 s).
	# Waypoints keep the lane/hall centre line; perimeter clearance is
	# 1.25 m (see README for the arrival exceptions).
	var timed: Array = [
		[Vector3(0.0, 1.95, -0.5), 36],
		[Vector3(-3.0, 1.95, 2.0), 36],
		[Vector3(-4.5, 1.95, 3.0), 12],
		[Vector3(-4.5, 2.45, 4.5), 8],
		[Vector3(-4.0, 2.95, 4.5), 8],
		[Vector3(-3.5, 3.45, 4.5), 8],
		[Vector3(-3.0, 3.95, 4.5), 8],
		[Vector3(-2.5, 4.45, 4.5), 8],
		[Vector3(-2.0, 4.95, 4.5), 8],
		[Vector3(-1.5, 5.45, 4.5), 8],
		[Vector3(-1.0, 5.95, 4.5), 4],
		[Vector3(-0.5, 5.95, 4.5), 48],  # first-landing pause: hold here, looking up run 1
		[Vector3(-0.5, 5.95, 4.5), 16],  # duplicate point = dwell; resumes to the right below
		[Vector3(0.5, 5.95, 2.5), 16],
		[Vector3(2.5, 5.95, 2.0), 16],
		[Vector3(3.5, 5.95, 2.25), 12],
		[Vector3(3.5, 6.45, 3.5), 8],
		[Vector3(3.0, 6.95, 3.5), 8],
		[Vector3(2.5, 7.45, 3.5), 8],
		[Vector3(2.0, 7.95, 3.5), 8],
		[Vector3(1.5, 8.45, 3.5), 8],
		[Vector3(1.0, 8.95, 3.5), 8],
		[Vector3(0.5, 9.45, 3.5), 8],
		[Vector3(0.0, 9.95, 3.5), 4],
		[Vector3(-0.5, 9.95, 3.5), 24],
		[Vector3(-1.5, 9.95, 1.75), 24],
		[Vector3(-3.0, 9.95, 1.75), 12],
		[Vector3(-3.0, 10.45, 3.0), 8],
		[Vector3(-2.5, 10.95, 3.0), 8],
		[Vector3(-2.0, 11.45, 3.0), 8],
		[Vector3(-1.5, 11.95, 3.0), 8],
		[Vector3(-1.0, 12.45, 3.0), 8],
		[Vector3(-0.5, 12.95, 3.0), 8],
		[Vector3(0.0, 13.45, 3.0), 8],
		[Vector3(0.5, 13.95, 3.0), 4],
		[Vector3(1.0, 13.95, 3.0), 24],
		[Vector3(1.5, 13.95, 1.5), 24],
		[Vector3(2.5, 13.95, 1.5), 12],
		[Vector3(2.5, 14.45, 2.5), 8],
		[Vector3(2.0, 14.95, 2.5), 8],
		[Vector3(1.5, 15.45, 2.5), 8],
		[Vector3(1.0, 15.95, 2.5), 8],
		[Vector3(0.5, 16.45, 2.5), 8],
		[Vector3(0.0, 16.95, 2.5), 8],
		[Vector3(-0.5, 17.45, 2.5), 8],
		[Vector3(-1.0, 17.95, 2.5), 4],
		[Vector3(-1.5, 17.95, 2.5), 36],
		[Vector3(-2.0, 17.95, 0.0), 36],
		[Vector3(-2.0, 17.95, -2.8), 0],  # final point, no outgoing segment
	]
	# Durations are outgoing: timed[i][1] is the frames from pts[i] to
	# pts[i+1] (last point has 0). Cumulative offsets therefore have the
	# same length as the point list and end exactly at F7.
	_climb_pts = []
	for entry in timed:
		var e: Array = entry as Array
		_climb_pts.append(e[0] as Vector3)
	_climb_frames = [0]
	var acc := 0
	for i in range(timed.size() - 1):
		var e2: Array = timed[i] as Array
		acc += int(e2[1])
		_climb_frames.append(acc)

# 8: step out on the top balcony (tier-4 eave top 19.25 m, eye 20.95 m) and
# pan 180 degrees. Exit through the tier-4 -Z west window (x ~ -2.0,
# opening y 17.25-18.25 m), swing out beyond the eave edge (z < -5.0 m),
# rise, glide back to the balcony centre, then pan from the grounds (-Z)
# through +X to the pagoda (+Z) at 60 degrees/s (72 frames).
func _shot8(t: float) -> void:
	var start := Vector3(-2.0, 17.95, -2.8)
	var low := Vector3(-2.0, 18.05, -6.2)
	var high := Vector3(0.0, 20.95, -4.0)
	if t < 0.25:
		var k: float = _ease(t / 0.25)
		_cam.position = start.lerp(low, k)
		_look(Vector3(-2.0, 18.0, -20.0))
	elif t < 0.5:
		var k: float = _ease((t - 0.25) / 0.25)
		_cam.position = low.lerp(high, k)
		_look(Vector3(0.0, 18.0, 0.0))
	else:
		_cam.position = high
		var a: float = lerpf(0.0, PI, clampf((t - 0.5) / 0.5, 0.0, 1.0))
		_look(Vector3(sin(a) * 30.0, 15.0, -cos(a) * 30.0))

# 9: at the top, pan slowly up the finial (tip ~23.5 m) then to the horizon.
# Camera stays on the balcony (both looks are outside, so the finial is
# actually visible).
func _shot9(t: float) -> void:
	_cam.position = Vector3(0.0, 20.95, -4.0)
	if t < 0.6:
		var k: float = _ease(t / 0.6)
		_look(Vector3(0.0, lerpf(20.5, 23.5, k), 0.0))
	else:
		var k: float = _ease((t - 0.6) / 0.4)
		_look(Vector3(0.0, 23.5, 0.0).lerp(Vector3(0.0, 14.0, -30.0), k))

# 10: pull-out crane back to a far wide.
func _shot10(t: float) -> void:
	var a := Vector3(0.0, 20.95, -4.0)
	var b := Vector3(-14.0, 10.0, -34.0)
	_cam.position = a.lerp(b, _ease(clampf(t, 0.0, 1.0)))
	_look(Vector3(0.0, 10.0, 0.0))
