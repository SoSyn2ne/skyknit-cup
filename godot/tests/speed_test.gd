extends SceneTree

const Course = preload("res://course.gd")
const Flight = preload("res://main.tscn")
const DT := 1.0 / 60.0

func _initialize() -> void:
	run.call_deferred()

func check_pace() -> void:
	var r := Course.new()
	r.start()
	for tick in 180: r.step(DT,Vector2.ZERO,false)
	assert(r.countdown == 0. and r.elapsed == 0. and r.pos == Course.START)
	for tick in 60: r.step(DT,Vector2.ZERO,false)
	assert(is_equal_approx(r.speed,42.),"Cruise must reach 42 m/s")
	assert(absf(r.pos.distance_to(Course.START)-42.) < .1)
	for tick in 36: r.step(DT,Vector2.ZERO,true)
	assert(is_equal_approx(r.speed,60.) and r.boosting)
	assert(absf(r.charge-(1.-.6/3.5)) < .001)
	for tick in 75: r.step(DT,Vector2.ZERO,true,true)
	assert(r.braking and not r.boosting and r.speed == 24.)
	r.reset()
	r.start()
	for tick in 180: r.step(DT,Vector2.ZERO,tick > 171)
	assert(r.launch > 0. and r.speed > 54. and r.charge == 1.)
	print("PASS cruise, boost response, brake and launch")

func press(flight, key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	flight._unhandled_key_input(event)

func check_boost_lap(flight) -> void:
	press(flight,KEY_R)
	var r = flight.race
	var peak := 0.
	for i in 7000:
		var gas: bool = (r.elapsed > .83 and r.elapsed < 2.68) or (r.elapsed > 8.2 and r.elapsed < 9.5)
		flight.advance(DT,r.pilot(),gas)
		assert(r.recoveries == 0,"Boost lap collision at "+str(r.distance))
		peak = maxf(peak,r.speed)
		if r.finished: break
	assert(r.finished and r.lap_times.size() == 1 and r.index == 18)
	assert(peak > Course.BOOST_SPEED and r.elapsed < 89.48)
	assert(not flight.airflow.visible and flight.rush == 0.)
	print("PASS two harbor boosts, all gates, lap=",r.elapsed," s peak=",peak)

func run() -> void:
	check_pace()
	var flight = Flight.instantiate()
	flight.initial_course = "eldorado"
	root.add_child(flight)
	flight.set_physics_process(false)
	var race = flight.race
	race.laps = 1
	race.start()
	for tick in 179: flight.advance(DT,Vector2.ZERO,false)
	assert(flight.rush == 0. and not flight.airflow.visible)
	for tick in 46: flight.advance(DT,race.pilot(),false)
	assert(flight.rush > .22 and flight.rush < .45,"Cruise wind is missing")
	var cruise_range: float = flight.camera.position.distance_to(race.pos)
	assert(flight.airflow.thrust == 0. and flight.airflow.impulse == 0.)
	var cruise_pitch: float = flight.sound.wind.pitch_scale
	var cruise_volume: float = flight.sound.wind.volume_db
	assert(flight.airflow.visible and not flight.fx.track.is_empty())
	for jet in flight.fx.spray: assert(not jet.emitting)
	for tick in 10: flight.advance(DT,race.pilot(),true)
	assert(flight.airflow.impulse > .7 and flight.airflow.thrust > .8)
	assert(flight.camera.fov == 58. and flight.camera.position.distance_to(race.pos) > cruise_range + 1.)
	for tick in 43: flight.advance(DT,race.pilot(),true)
	assert(flight.airflow.thrust > .99 and flight.airflow.impulse < .01)
	assert(flight.rush > .9 and flight.camera.position.distance_to(race.pos) > cruise_range+1.)
	assert(flight.camera.fov == 58. and absf(flight.camera.rotation.z) < .0001)
	assert(flight.sound.wind.pitch_scale > cruise_pitch and flight.sound.wind.volume_db > cruise_volume)
	print("PASS speed feedback and level chase camera")
	var travel: float = flight.airflow.travel
	press(flight,KEY_ESCAPE)
	flight.advance(DT,Vector2.ZERO,true)
	assert(not flight.airflow.visible and flight.airflow.travel == travel)
	press(flight,KEY_ESCAPE)
	var boosted: float = flight.camera.position.distance_to(race.pos)
	press(flight,KEY_V)
	flight.advance(DT,race.pilot(),true)
	assert(not flight.airflow.visible and flight.hud.reduced_motion)
	assert(flight.airflow.thrust == 0. and flight.airflow.impulse == 0.)
	assert(absf(flight.camera.position.distance_to(race.pos)-boosted)<.25,"Motion toggle jumps")
	for i in 24: flight.advance(DT,race.pilot(),true)
	assert(flight.camera.position.distance_to(race.pos)<cruise_range and race.speed>=Course.BOOST_SPEED)
	press(flight,KEY_V)
	for i in 25: flight.advance(DT,race.pilot(),true)
	assert(flight.airflow.visible and not flight.hud.reduced_motion)
	for i in 50: flight.advance(DT,race.pilot(),false,true)
	assert(flight.rush < .01 and not flight.airflow.visible)
	assert(flight.airflow.thrust < .01)
	for tick in 25: flight.advance(DT,race.pilot(),true)
	race.pos.x += 170.
	flight.advance(DT,race.pilot(),true)
	assert(race.recoveries > 0 and flight.airflow.thrust == 0. and flight.airflow.impulse == 0.)
	flight.launch_run()
	assert(flight.airflow.thrust == 0. and flight.airflow.impulse == 0.)
	print("PASS pause, motion toggle, brake and wind intensity")
	check_boost_lap(flight)
	flight.music.stop()
	flight.music.stream = null
	flight.queue_free()
	await create_timer(.58).timeout
	print("PASS flight speed suite")
	quit()
