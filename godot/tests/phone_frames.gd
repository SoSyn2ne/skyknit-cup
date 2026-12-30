extends SceneTree

# Run with --headless --audio-driver Dummy --fixed-fps 60, 90 or 120.
# Compare render positions with the fixed simulation, without changing its input.
var game
var failures := 0

func _initialize() -> void:
	run.call_deferred()

func expect(ok: bool, label: String) -> void:
	if not ok:
		printerr("FAIL ", label)
		failures += 1

func displayed(node: Node3D) -> Vector3:
	if not physics_interpolation: return node.global_position
	return node.get_global_transform_interpolated().origin

func expect_snap(label: String) -> void:
	for node: Node3D in [game.camera, game.body]:
		expect(displayed(node).distance_to(node.global_position) < .01, label + " " + node.name)

func run() -> void:
	game = preload("res://main.tscn").instantiate()
	game.initial_course = "lava"
	game.phone = true
	root.add_child(game)
	game.launch_run()
	expect(Engine.physics_ticks_per_second == 60, "keep physics at 60 Hz")
	expect(physics_interpolation, "mobile flight interpolation")
	displayed(game.camera)
	displayed(game.body)
	for i in 720:
		if game.race.distance >= 8.: break
		await process_frame
	expect(game.race.distance >= 8., "flight started after countdown")
	var eye := displayed(game.camera)
	var rider := displayed(game.body)
	var moved := 0
	var start := Engine.get_physics_frames()
	var elapsed: float = game.race.elapsed
	for i in 240:
		await process_frame
		var next_eye := displayed(game.camera)
		var next_rider := displayed(game.body)
		if eye.distance_to(next_eye) > .001 and rider.distance_to(next_rider) > .001:
			moved += 1
		eye = next_eye
		rider = next_rider
	var ticks := Engine.get_physics_frames() - start
	print("Flight frames ", moved, "/240, physics ticks ", ticks, ", distance ", game.race.distance)
	expect(moved == 240, "camera and rider must advance between physics ticks")
	expect(absf(game.race.elapsed - elapsed - ticks / 60.) < .0001, "race clock follows physics")
	game.race.pause()
	elapsed = game.race.elapsed
	for i in 3: await physics_frame
	await process_frame
	expect(game.race.elapsed == elapsed, "pause freezes race time")
	expect_snap("pause")
	game.race.pause()
	var recoveries: int = game.race.recoveries
	game.race.pos.x += 160.
	await physics_frame
	await process_frame
	expect(game.race.recoveries == recoveries + 1, "off-course recovery")
	expect_snap("recovery")
	for i in 30: await physics_frame
	await process_frame
	game.launch_run()
	await physics_frame
	await process_frame
	expect_snap("restart")
	game.queue_free()
	await process_frame
	if not failures: print("PASS mobile flight motion and resets")
	quit(int(failures > 0))
