extends SceneTree

const Course = preload("res://course.gd")

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var id: String = OS.get_cmdline_user_args()[1]
	var r := Course.new(id)
	var world = load(r.route.world_path).new()
	world.route = r.route
	root.add_child(world)
	r.laps = 1
	r.start()
	var hits := 0
	for tick in 7500:
		r.step(1./60.,r.pilot(),false)
		if world.blocked(r.pos):
			if hits==0: print("OBSTRUCTION at ",r.pos," s=",r.distance)
			hits += 1
		if r.finished: break
	print("STATS ",id," time ",r.elapsed," hits ",hits," restores ",r.recoveries)
	var ok: bool = r.finished and r.recoveries==0 and hits==0
	if ok: print("PASS complete lap through ",id," geometry")
	world.free()
	quit(0 if ok else 1)
