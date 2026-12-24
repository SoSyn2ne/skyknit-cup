extends SceneTree

# Check the eye point as well as the rider over an uninterrupted lap.
# Clipping on exit is easy to miss when only 20-70 frames are captured.
func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var id := OS.get_cmdline_user_args()[1]
	var game = preload("res://main.tscn").instantiate()
	game.initial_course = id
	root.add_child(game)
	game.set_physics_process(false)
	var ok := true
	for trial in 2:
		game.touring = trial==1
		game.free_laps = 1
		game.select_course(id)
		game.launch_run()
		var r = game.race
		var last := -30
		var hits := 0
		for tick in 8100:
			var prev:Vector3 = r.pos
			var boost:bool = game.touring and r.pilot_boost()
			game.advance(1./60.,r.pilot(game.touring),boost)
			if r.recoveries:
				print("OBSTRUCTION flight ",id," ",trial," before ",prev," gate ",r.index+1)
				ok=false
				break
			var eye:Vector3 = game.camera.position
			if game.world.blocked(eye):
				if tick-last>1: print("OBSTRUCTION camera ",id," ",trial," at ",eye," s=",r.distance)
				hits+=1
				last=tick
				ok=false
			if tick%550==0: await process_frame
			if r.finished: break
		print("STATS ",id," ",trial," camera inside solids ",hits," restores ",r.recoveries," elapsed ",r.elapsed)
		if not r.finished: ok=false
	game.free()
	if ok:print("PASS ",id," main and expert camera paths")
	else:printerr("FAILED camera or route ",id)
	quit(0 if ok else 1)
