extends SceneTree

func _initialize() -> void:
	var race := preload("res://course.gd").new()
	race.laps = 1
	race.start()
	for i in 8000:
		race.step(1./60.,Vector2.ZERO,false)
		if race.finished or race.recoveries: break
	print("NEUTRAL ",race.finished," progress ",race.index," respawns ",race.recoveries)
	assert(not race.finished and race.recoveries > 0)
	# Use a unique isolated path for persistence checks.
	var path := OS.get_cmdline_user_args()[0].path_join("test-record-%d.cfg" % OS.get_process_id())
	race.save_enabled = true
	race.elapsed = 97.25
	race.records(true,path)
	assert(race.best == 97.25)
	race.laps = 3
	race.records(false,path)
	assert(race.best == 0.)
	race.elapsed = 295.4
	race.records(true,path)
	race.elapsed = 305.7
	race.records(true,path)
	assert(race.best == 295.4)
	race.laps = 1
	race.records(false,path)
	assert(race.best == 97.25)
	print("PASS record load and independent best times")
	quit()
