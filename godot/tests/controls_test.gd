extends SceneTree

# Exercise the production input paths without a running display or external keyboard.
const Flight = preload("res://main.tscn")
var flight

func _initialize() -> void:
	run.call_deferred()

func press(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	flight._unhandled_key_input(event)

func check_palace() -> void:
	var palace := flight.world.get_node_or_null("RoyalCourt") as Node3D
	assert(palace != null)
	if not palace: return
	var sun := palace.global_position + Vector3(0,278,60)
	var pixel: Vector2 = flight.camera.unproject_position(sun)
	var top: Vector2 = flight.camera.unproject_position(sun+Vector3.UP*57.)
	var view := root.get_visible_rect().size
	assert(absf(pixel.x / view.x - .5) < .025)
	assert(top.y > view.y*.022 and top.y < view.y*.18)
	assert(pixel.y > top.y and pixel.y < view.y*.41)

func run() -> void:
	flight = Flight.instantiate()
	flight.initial_course = "eldorado"
	root.add_child(flight)
	flight.race.save_enabled = false
	flight.set_physics_process(false)
	check_palace()
	assert(flight.world.blocked(Vector3(56,9,-80)))
	assert(flight.world.blocked(Vector3(-29,12,-174)))
	assert(not flight.world.blocked(Vector3(-74,12,-140)))
	assert(flight.world.blocked(Vector3(-62,24,-316)))
	assert(flight.world.blocked(Vector3(-36,52,-316)))
	assert(flight.world.blocked(Vector3(0,195,-777)))
	assert(flight.world.blocked(Vector3(9,196,-842)))
	assert(flight.world.blocked(Vector3(-9,196,-928)))
	for s in range(0,int(flight.race.route.length),2):
		flight.world.hall.approach(flight.race.route.point(s),flight.world.get_world_3d().environment)
		assert(not flight.world.blocked(flight.race.route.point(s)),str(s))
	assert(flight.world.blocked(Vector3(0,165,-850)))
	assert(flight.world.blocked(Vector3(29,195,-785)))
	assert(flight.body.head and flight.body.eyes.size() == 2 and flight.greeting == 1.)
	assert(flight.race.laps == 3)
	press(KEY_TAB)
	assert(flight.race.laps == 1)
	press(KEY_ENTER)
	assert(flight.race.running and flight.music.playing)
	for i in 180: flight.advance(1./60.,Vector2.ZERO,false)
	flight.advance(1./60., Vector2.RIGHT, true)
	assert(flight.race.pos.x > 0 and flight.race.boosting)
	press(KEY_ESCAPE)
	var t: float = flight.race.elapsed
	flight.advance(1./60., Vector2.ZERO, false)
	assert(flight.race.elapsed == t and flight.music.stream_paused)
	press(KEY_ESCAPE)
	press(KEY_R)
	assert(flight.race.running and flight.race.elapsed == 0)
	flight.race.countdown = 0.
	flight.race.index = 1
	flight.race.pos = Vector3(65,14,-341)
	flight.advance(1./60., Vector2.ZERO, false)
	assert(flight.race.recoveries == 1 and flight.race.index == 1)
	assert(flight.rush == 0. and not flight.airflow.visible)
	press(KEY_R)
	for tick in 7500:
		flight.advance(1./60.,flight.race.pilot(),tick>=240 and tick<355)
		if tick == 60: assert(flight.greeting == 0.)
		if tick == 310:
			assert(flight.rush > .8 and flight.race.boosting and flight.race.charge < 1.)
			var trail: PackedVector3Array = flight.wing_paths[0]
			assert(trail.size() == 26 and trail[0].distance_to(trail[-1]) > 19.)
			assert(trail[0].distance_to(flight.body.wings[0].to_global(Vector3(-5.01,.77,.25))) < .01)
		assert(absf(flight.camera.rotation.z) < .0001 and flight.camera.fov == 58.)
		if flight.race.finished: break
	assert(flight.race.finished and not flight.race.recoveries)
	assert(flight.wing_paths[0].is_empty() and flight.wing_paths[1].is_empty())
	assert(flight.rush == 0. and not flight.airflow.visible)
	for tick in 60: flight.advance(1./60.,Vector2.ZERO,false)
	assert(flight.greeting == 1.)
	check_palace()
	press(KEY_ENTER)
	assert(flight.race.running and flight.race.index == 0 and flight.race.elapsed == 0)
	for tick in 7400:
		var r = flight.race
		var before: Vector3 = r.pos
		flight.advance(1./60.,r.pilot(true),false)
		assert(r.recoveries == 0,"shortcut blocked at "+str(before))
		if r.finished: break
	assert(flight.race.finished and flight.race.cuts == 2)
	print("PASS both shortcuts ",flight.race.elapsed)
	press(KEY_TAB)
	assert(not flight.race.finished and flight.race.laps == 3)
	press(KEY_ENTER)
	for tick in 21500:
		flight.advance(1./60.,flight.race.pilot(),false)
		if flight.race.finished: break
	assert(flight.race.finished and flight.race.lap_times.size() == 3 and flight.race.recoveries == 0)
	print("PASS full game 3 laps ",flight.race.lap_times)
	flight.music.stop()
	flight.music.stream = null
	flight.queue_free()
	# Give the mixer a chance to release the Ogg playback before shutdown.
	await create_timer(.58).timeout
	print("PASS flight: start, steering, pause, music, restart, aqueduct recovery, finish, retry")
	quit()
