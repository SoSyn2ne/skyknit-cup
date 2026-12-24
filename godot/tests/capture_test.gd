extends SceneTree

const Capture = preload("res://lap_probe.gd")
const Course = preload("res://course.gd")
const Catalog = preload("res://tour/catalog.gd")

func _initialize() -> void:
	for id in Catalog.ids():
		var c := Capture.new()
		var race := Course.new(id)
		var names: Dictionary = {}
		c.frame = 14
		names[c._shot(race)] = true
		c.frame = 30
		names[c._shot(race)] = true
		c.frame = 31
		race.laps = 1
		race.reset()
		race.start()
		for t in 10000:
			race.step(1./60.,race.pilot(),false)
			var key: String = c._shot(race)
			if key != "":
				if names.has(key):
					fail(id,"duplicate "+key)
					return
				names[key] = true
			if race.finished: break
		c.finished_frames = 12
		var last: String = c._shot(race)
		if not race.finished or race.recoveries or names.has(last) or last == "":
			fail(id,"finish")
			return
		if not names.has("00") or not names.has("countdown"):
			fail(id,"start")
			return
		for section in race.route.sections.size():
			if not names.has("%02d"%(section+1)):
				fail(id,"missing section "+str(section+1))
				return
		print("MEASURE ",id," sections=",race.route.sections.size()," photos=",names.size()+1)
	print("PASS every section has a distinct in-flight photo before the finish")
	quit()

func fail(id:String,error:String) -> void:
	push_error("FAILED "+id+" "+error)
	quit(1)
