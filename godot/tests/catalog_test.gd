extends SceneTree
const Course = preload("res://course.gd")
const Catalog = preload("res://tour/catalog.gd")

func _initialize() -> void:
	assert(Catalog.requested(["--course","eldorado"]) == "eldorado")
	assert(Catalog.requested(["--lava"]) == "lava")
	assert(Catalog.requested(["--eldorado"]) == "eldorado")
	assert(Catalog.requested(["--course","bad-path"]) == "lava")
	assert(Catalog.next("eldorado",1) == "lava")
	assert(Catalog.next(Catalog.ids()[-1],1) == "eldorado")
	var titles := {}
	for id in Catalog.ids():
		var r := Course.new(id)
		assert(r.route.id == id)
		assert(not titles.has(r.route.title) and r.route.title != "")
		titles[r.route.title] = true
		assert(ResourceLoader.exists(r.route.world_path) and ResourceLoader.exists(r.route.music_path))
		assert(r.route.gates.size() >= 12 and r.route.gates.size() <= 18)
		assert(r.route.sections.size() == r.route.names.size())
		assert(r.route.sections[0] == 0. and absf(r.route.length-r.route.gates[-1]) < .01)
		assert(r.route.length > 2950. and r.route.length < 4080.)
		for k in range(1,r.route.gates.size()):
			assert(r.route.gates[k] > r.route.gates[k-1]+45.)
		for k in range(1,r.route.sections.size()): assert(r.route.sections[k] > r.route.sections[k-1])
		for i in 500:
			var s := r.route.length*i/500.
			assert(absf(s-r.route.progress(r.route.point(s),s, r.route.gates.bsearch(s))) < 1.)
		print("PASS ", id, " length ",r.route.length, " gates ",r.route.gates.size())
	for id in ["eldorado","lava"]:
		for laps in [1,3]:
			var r := Course.new(id)
			r.laps = laps
			r.start()
			for i in 8000*laps:
				r.step(1./60.,r.pilot(),false)
				if r.finished: break
			assert(r.finished and r.recoveries == 0)
			if laps == 1: assert(absf(r.elapsed - (87.85 if id == "lava" else 89.4833333)) < .001)
			print("PASS baseline ",id," ",laps," ",r.elapsed)
	quit()
