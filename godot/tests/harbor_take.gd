extends SceneTree

# Film the same 15 seconds at 30 fps. The game simulation always runs at 60 Hz.
const Game = preload("res://main.tscn")
const Flight = preload("res://flight.gd")
var flight: Flight
var frame := 0

func _initialize() -> void:
	start.call_deferred()

func start() -> void:
	flight = Game.instantiate()
	flight.initial_course = "eldorado"
	flight.qa = true
	root.add_child(flight)
	flight.set_process(false)
	flight.set_physics_process(false)
	flight.race.save_enabled = false
	flight.race.start()
	flight.music.play()
	RenderingServer.frame_post_draw.connect(advance)

func advance() -> void:
	var race := flight.race
	# Only enable gameplay audio inside a scripted tick, with live input disabled.
	flight.qa = false
	for i in 2:
		var gas := (race.elapsed > .83 and race.elapsed < 2.68) or (race.elapsed > 8.2 and race.elapsed < 9.5)
		flight.advance(1./60.,race.pilot(),gas)
		assert(absf(flight.camera.rotation.z) < .0001 and flight.camera.fov == 58.)
	flight.qa = true
	frame += 1
	if frame > 413:
		flight.music.volume_db -= 1.
	if frame == 440:
		flight.music.stop()
		flight.music.stream = null
	if frame == 450:
		print("HARBOR frames=",frame," gates=",race.index," distance=",race.distance," recoveries=",race.recoveries)
		quit(0 if race.index >= 2 and race.recoveries == 0 else 1)
