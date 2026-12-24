extends SceneTree

# The signed crossing plane and the closest point on a banked turn can be
# metres apart. Render the rider's next wind mark through the crossing frame.
const Course=preload("res://course.gd")
const Catalog=preload("res://tour/catalog.gd")
const Stream=preload("res://tour/stream.gd")

func _initialize() -> void:
	var cue:=Stream.new()
	var ok:=true
	for id in Catalog.ids():
		var r:=Course.new(id)
		r.touring=true
		r.laps=1
		r.start()
		cue.arrange(r)
		var crossings:=0
		for tick in 8800:
			var seen:=0
			for i in 3:
				if cue.pennants[i].visible:seen|=1<<i
			var mask:=r.goals.passed
			r.step(1./60.,r.pilot(true),r.pilot_boost())
			var hits:=r.goals.passed & ~mask
			crossings|=hits
			if hits & ~seen:
				printerr("FAILED ",id," invisible bonus at ",r.distance," hit ",hits," visible ",seen)
				ok=false
			cue.advance(r)
			if r.finished:break
		if not r.finished or not r.goals.paid or crossings!=7 or r.recoveries:ok=false
		for p in cue.pennants:
			if p.visible:ok=false
		r.touring=false
		cue.arrange(r)
		if cue.visible:ok=false
	cue.free()
	if ok:print("PASS wind cues visible until actual plane on ",Catalog.ids().size()," courses")
	else:printerr("FAILED wind cues")
	quit(0 if ok else 1)
