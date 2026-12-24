extends SceneTree

const Game = preload("res://main.tscn")
const DT := 1. / 60.
var flight

func _initialize() -> void:
	run.call_deferred()

func press(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	flight._unhandled_key_input(event)

func run() -> void:
	flight = Game.instantiate()
	root.add_child(flight)
	flight.set_physics_process(false)
	flight.race.save_enabled = false
	assert(flight.race.route.id == "lava")
	assert(flight.music.stream.resource_path.ends_with("/fireflight.ogg") and flight.music.stream.loop)
	assert(flight.world.blocked(Vector3(562,80,173)))
	var smelter := flight.world.get_node_or_null("Foundry") as Node3D
	assert(smelter and smelter.has_node("Wheel"))
	var wheel := smelter.get_node("Wheel") as Node3D
	var bearing := wheel.rotation.z
	flight.advance(DT,Vector2.ZERO,false)
	assert(wheel.rotation.z != bearing)
	var indicator: Vector2 = flight.hud.marker_anchor(Vector2(98.,135.))
	assert(indicator.y > 185.)
	assert(flight.race.laps == 3 and flight.world.blocked(Vector3(51,28,-266)))
	assert(flight.world.blocked(Vector3(0,71,-266)))
	assert(flight.world.blocked(Vector3(658,37,-610)))
	assert(not flight.world.blocked(Vector3(698,37,-610)))
	assert(flight.world.blocked(Vector3(0,0,0)))
	for s in range(0,ceili(flight.race.route.length),2):
		var p: Vector3 = flight.race.route.point(s)
		var side: Vector3 = flight.race.route.tangent(s).cross(Vector3.UP).normalized()
		for offset in [Vector3.ZERO, side*9., -side*9., Vector3.DOWN*6.]:
			assert(not flight.world.blocked(p+offset),"narrow line %s at %s" % [s, p+offset])
	print("PASS clearance through bridge, rim, skull and rib cage")
	press(KEY_TAB)
	press(KEY_M)
	press(KEY_V)
	press(KEY_LEFT)
	assert(flight.race.route.id == "eldorado" and flight.race.laps == 1)
	assert(flight.music.stream.resource_path.ends_with("/sunrise.ogg"))
	assert(flight.world.get_node_or_null("RoyalCourt"))
	press(KEY_RIGHT)
	assert(flight.hud.reduced_motion and flight.music.volume_db < -60.)
	assert(flight.race.route.id == "lava" and flight.race.laps == 1 and flight.race.elapsed == 0.)
	press(KEY_V)
	press(KEY_ENTER)
	press(KEY_LEFT)
	assert(flight.race.route.id == "lava" and flight.race.running)
	press(KEY_ESCAPE)
	press(KEY_RIGHT)
	assert(flight.race.paused and flight.race.route.id == "lava")
	var still := flight.world.get_node("Foundry/Wheel") as Node3D
	bearing = still.rotation.z
	flight.advance(DT,Vector2.ZERO,false)
	assert(flight.race.countdown == 3. and is_equal_approx(bearing,still.rotation.z))
	press(KEY_BACKSPACE)
	assert(not flight.race.running and not flight.race.paused and flight.race.route.id == "lava")
	press(KEY_ENTER)
	press(KEY_ESCAPE)
	assert(flight.race.paused)
	press(KEY_ESCAPE)
	assert(flight.race.running and not flight.race.paused)
	press(KEY_R)
	for tick in 390: flight.advance(DT, flight.race.pilot(),false)
	var r = flight.race
	var before: float = r.elapsed
	assert(r.index == 1)
	r.pos = Vector3(51,28,-266)
	flight.advance(DT,Vector2.ZERO,false)
	assert(r.recoveries == 1 and r.elapsed > before and r.index == 1 and r.pos == r.safe_position)
	assert(flight.rush == 0. and not flight.airflow.visible)
	print("PASS map switching, settings, pause, restart and timed recovery")
	press(KEY_R)
	await finish(1)
	press(KEY_TAB)
	press(KEY_ENTER)
	await finish(3)
	press(KEY_LEFT)
	assert(flight.race.route.id == "eldorado" and not flight.race.finished and flight.race.laps == 3)
	press(KEY_ENTER)
	assert(flight.race.running and flight.race.index == 0)
	print("PASS return to El Dorado, new flight")
	flight.music.stop()
	flight.music.stream = null
	flight.queue_free()
	await create_timer(.58).timeout
	quit()

func finish(laps: int) -> void:
	var r = flight.race
	var fastest := 0.
	var minimum := INF
	var passed := 0
	for tick in 7500*laps:
		var old: int = r.index
		var boost: bool = laps == 3 and (r.countdown < .12 and r.countdown > 0. or fmod(r.elapsed,14.) < 2.2)
		flight.advance(DT,r.pilot(true),boost)
		if r.index != old: passed += 1
		fastest = maxf(fastest,r.speed)
		minimum = minf(minimum, r.pos.y-flight.world.ground_at(r.pos.x,r.pos.z))
		assert(not r.recoveries, "blocked %s at %s" % [r.index,r.pos])
		assert(flight.fx.track.is_empty() and flight.camera.fov == 58.)
		assert(absf(flight.camera.rotation.z) < .001)
		if r.finished: break
		if tick%600 == 0: await process_frame
	assert(r.finished and r.lap_times.size() == laps and passed == 18*laps and not r.cuts)
	print("PASS lava ",laps," lap(s), ",r.lap_times," gates=",passed," peak=",fastest," clearance=",minimum," recoveries=",r.recoveries)
