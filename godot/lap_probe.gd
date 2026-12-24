extends RefCounted

# The replay uses the same input and collision path as the playable scene.
# Readbacks and movie encoding stay out of the timing pass.
# Section number, fraction flown, and optional alternate view suffix.
const ORIGINAL_SHOTS := [
	[1, .57, ""], [2, .26, ""], [2, .64, "-reveal"],
	[3, .36, ""], [3, .78, "-doors"], [4, .35, ""], [4, .78, "-exit"],
	[5, .10, "-vista"], [5, .38, ""], [5, .74, "-falls"], [5, .91, "-crest"],
	[6, .32, ""], [6, .72, "-pool"], [7, .13, "-entry"], [7, .42, ""], [7, .86, "-market"],
	[8, .16, "-canal"], [8, .38, ""], [8, .74, "-harbor"], [8, .92, "-turn"], [9, .29, ""]
]
var args := OS.get_cmdline_user_args()
var output := args[1] if args.size() > 1 else OS.get_executable_path().get_base_dir()
var benchmark := "--benchmark" in args
var capture := "--capture" in args
var frame := 0
var finished_frames := 0
var next_shot := 0
var shots: Array = []
var previous_us := 0
var first_draw_ms := 0.0
var samples: Array[Vector3] = []
var sections: Array[Array] = []

func tick(flight) -> void:
	frame += 1
	var race = flight.race
	var view: Viewport = flight.get_viewport()
	var rid := view.get_viewport_rid()
	if frame == 1:
		if benchmark:
			RenderingServer.viewport_set_measure_render_time(rid, true)
			for i in race.route.names.size(): sections.append([])
		if DirAccess.make_dir_recursive_absolute(output) != OK:
			_fail(flight, "Cannot create " + output)
			return
	if frame == 2:
		first_draw_ms = Time.get_ticks_usec() * .001
		print("FIRST_DRAW_MS ", first_draw_ms)
	if frame == 20:
		race.laps = 1
		race.start()
		if "--tour" in args: flight.music.play()
	if benchmark and frame >= 20 and not race.finished:
		var now := Time.get_ticks_usec()
		if previous_us:
			var sample := Vector3((now - previous_us) * .001,
				RenderingServer.viewport_get_measured_render_time_cpu(rid),
				RenderingServer.viewport_get_measured_render_time_gpu(rid))
			samples.append(sample)
			sections[race.route.section(race.distance)].append(sample)
		previous_us = now
	for i in (8 if capture else 3):
		var input: Vector2 = race.pilot() if race.running else Vector2.ZERO
		flight.advance(1.0 / 60.0, input, race.countdown > 0 and race.countdown < .17)
	if race.finished: finished_frames += 1
	if capture:
		var shot := _shot(race)
		if shot != "":
			await RenderingServer.frame_post_draw
			var path := output.path_join(shot + ".png")
			if view.get_texture().get_image().save_png(path) != OK:
				_fail(flight, "Cannot write " + path)
				return
			print("CAPTURE ", shot, " ", race.index, " ", race.pos)
	if race.recoveries or frame >= 2950:
		_fail(flight, "Course failure at checkpoint %d, position %s" % [race.index, race.pos])
		return
	if finished_frames < (15 if capture else 40): return
	if capture and next_shot != shots.size():
		_fail(flight, "Missing section shots")
		return
	if benchmark and not _write_report(view, race):
		_fail(flight, "Missing performance data")
		return
	var elapsed: float = race.elapsed
	if capture:
		race.start()
		if not race.running or race.elapsed != 0 or race.index != 0:
			_fail(flight, "Retry failed")
			return
	print("COMPLETE ", args[0], " time=", elapsed, " recoveries=0")
	flight.get_tree().quit()

func _shot(race) -> String:
	if shots.is_empty():
		if race.route.id in ["eldorado","lava"]:
			shots = ORIGINAL_SHOTS
		else:
			for i in range(1,race.route.sections.size()+1):
				shots.append([i,.12,"-in"])
				shots.append([i,.48,""])
				shots.append([i,.85,"-out"])
	if frame == 14: return "00"
	if frame == 30: return "countdown"
	if finished_frames == 12: return "%02d"%(race.route.sections.size()+1)
	if frame < 20 or race.finished or next_shot >= shots.size(): return ""
	var starts = race.route.sections
	var shot: Array = shots[next_shot]
	var n: int = shot[0]
	var end: float = starts[n] if n < starts.size() else race.route.length
	if race.distance >= lerpf(starts[n - 1], end, shot[1]):
		next_shot += 1
		return "%02d%s" % [n, shot[2]]
	return ""

func _stats(frames: Array) -> Dictionary:
	var durations := PackedFloat32Array()
	var total := Vector3.ZERO
	for sample: Vector3 in frames:
		total += sample
		durations.append(sample.x)
	durations.sort()
	var mean := total / frames.size()
	return {"frames": frames.size(), "fps": 1000.0 / mean.x, "avg_ms": mean.x,
		"p95_ms": durations[ceili(.95 * frames.size()) - 1],
		"p99_ms": durations[ceili(.99 * frames.size()) - 1], "max_ms": durations[-1],
		"viewport_cpu_ms": mean.y, "viewport_gpu_ms": mean.z}

func _write_report(view: Viewport, race) -> bool:
	var parts: Array[Dictionary] = []
	for i in sections.size():
		if sections[i].is_empty(): return false
		var part := _stats(sections[i])
		part["name"] = race.route.names[i]
		parts.append(part)
	var report := {"course": race.route.id, "gates": race.index, "device": RenderingServer.get_video_adapter_name(),
		"resolution": str(view.get_window().size), "first_draw_ms": first_draw_ms,
		"elapsed": race.elapsed, "recoveries": race.recoveries, "distance_m": race.route.length,
		"overall": _stats(samples), "sections": parts, "physics_steps_per_frame": 3}
	var file := FileAccess.open(output.path_join("benchmark.json"), FileAccess.WRITE)
	if not file: return false
	file.store_string(JSON.stringify(report, "  "))
	file.flush()
	print("BENCH ", report.resolution, " ", report.overall)
	return file.get_error() == OK

func _fail(flight, reason: String) -> void:
	push_error(reason)
	flight.get_tree().quit(1)
