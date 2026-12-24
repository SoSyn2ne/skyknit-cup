extends SceneTree
const Game = preload("res://main.tscn")
var flight
var output := ""
var shots := {}

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	output = OS.get_cmdline_user_args()[0]
	DirAccess.make_dir_recursive_absolute(output)
	flight = Game.instantiate()
	flight.initial_course = "eldorado"
	flight.qa = true
	flight.set_physics_process(false)
	flight.set_process(false)
	root.add_child(flight)
	flight.set_physics_process(false)
	flight.set_process(false)
	var r = flight.race
	r.start()
	var last := 0
	for i in 25000:
		var control: Vector2 = r.pilot(r.lap == 2)
		if r.lap == 3:
			if r.distance > 25 and r.distance < 99:
				control.y = clampf((3.7-r.pos.y)*.15,-.56,.56)
			if r.index == 16 and r.pos.x < 335. and r.pos.x > 223.:
				control.y = clampf((48.-r.pos.y)*.093,-.7,.84)
		var before: Vector3 = r.pos
		flight.advance(1./60.,control,false)
		if r.recoveries:
			print("FAILED ",r.lap," gate ",r.index," at ",before)
			quit(1)
			return
		if r.lap == 2 and r.shortcut and r.pos.distance_to(r.CUTS[r.index])<38:
			await snap("cut-%d" % r.index)
		if r.index == 16 and absf(r.pos.x-275)<1.: await snap("bridge-%d" % r.lap)
		if r.lap == 3 and r.distance > 82 and r.distance < 86: await snap("wake")
		if r.lap > last:
			last = r.lap
			await snap("lap-%d" % last)
		if r.finished: break
		if i%9 == 0: await process_frame
	for i in 60:
		flight.advance(1./60.,Vector2.ZERO,false)
		if i%2==0: await process_frame
	await snap("result")
	var ok: bool = r.finished and r.cuts == 2 and r.lap_times.size() == 3 and shots.size() == 10
	print("GRAND PRIX ",ok," laps=",r.lap_times," total=",r.elapsed," cuts=",r.cuts," recoveries=",r.recoveries," shots=",shots.size())
	quit(0 if ok else 1)

func snap(key: String) -> void:
	if shots.has(key): return
	shots[key] = true
	if DisplayServer.get_name() == "headless": return
	await RenderingServer.frame_post_draw
	var result := root.get_texture().get_image().save_png(output.path_join(key+".png"))
	assert(result == OK)
