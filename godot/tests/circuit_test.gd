extends SceneTree

const Catalog = preload("res://tour/catalog.gd")
const Course = preload("res://course.gd")

func _initialize() -> void:
	var id: String = OS.get_cmdline_user_args()[1]
	if not Catalog.BOOK.has(id):
		printerr("FAILED missing route ", id)
		quit(1)
		return
	var r := Course.new(id)
	assert(r.route.length >= 3000. and r.route.length <= 4050.)
	assert(r.route.gates.size() >= 12 and r.route.gates.size() <= 18)
	assert(r.route.names.size() == r.route.sections.size())
	for array in [r.route.gates,r.route.sections]:
		for i in range(1,array.size()): assert(array[i]-array[i-1] > 25.)
	print("STATS ",id," length=",r.route.length," gates=",r.route.gates," sections=",r.route.sections)
	for laps in [1,3]:
		r.laps = laps
		r.reset()
		r.start()
		var max_error := 0.
		var visited := 0
		for tick in 23000:
			var prev := r.index
			r.step(1./60.,r.pilot(),false)
			max_error = maxf(max_error, r.pos.distance_to(r.route.point(r.distance)))
			if prev != r.index: visited += 1
			if r.finished: break
		assert(r.finished and r.recoveries == 0 and r.index == r.route.gates.size() and visited == r.index*laps)
		assert(r.elapsed/laps >= 80. and r.elapsed/laps <= 110.)
		print("PASS ",id," ",laps," laps ",r.elapsed," edge ",max_error," gates=",visited)
	quit()
