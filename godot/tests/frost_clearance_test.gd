extends SceneTree

const Game = preload("res://main.tscn")
func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var game := Game.instantiate()
	game.initial_course = "frost"
	root.add_child(game)
	game.set_physics_process(false)
	var r = game.race
	r.laps = 1
	r.touring = true
	var ok := true
	for throttle in [false,true]:
		r.reset()
		r.start()
		game.sight = Vector3.FORWARD
		var low := 100.
		var high := 0.
		var seen := 0
		for tick in 1270:
			game.advance(1./60.,r.pilot(true),throttle and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9))
			var p: Vector3 = game.camera.position
			for i in game.world.LOW.size():
				if absf(game.world.LOW[i]+p.z) < 7.:
					seen |= (1<<i)
					low = minf(low,p.y)
					high = maxf(high,p.y)
			if r.distance>425.: break
		print("STATS camera y=",low,"..",high," all=",seen," boost=",throttle)
		ok = ok and seen==7 and high<13.5 and low>2. and r.recoveries==0 and r.goals.paid
	if ok: print("PASS low ice arch camera, manual boost and cruise")
	else: printerr("FAILED camera intersects arch roof")
	game.free()
	quit(0 if ok else 1)
