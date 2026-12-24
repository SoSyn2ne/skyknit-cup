extends SceneTree

const Course = preload("res://course.gd")

func _initialize() -> void:
	var valid := true
	for run in 5:
		var r := Course.new("forest")
		r.laps = 1
		r.touring = true
		r.reset()
		r.start()
		var sides := PackedFloat32Array()
		var hit := 0
		var events := 0
		var effort := 0.
		for step in 7800:
			var d := r.distance
			var aim := r.pilot(run!=0)
			if run>=2 and absf(d+18.-r.route.spec.wind[run-2].x)<45.:
				aim = r.pilot(false)
			var paid := r.goals.paid
			r.step(1./60.,aim,run>0 and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9))
			if r.goals.paid and not paid: events += 1
			if sides.size()<3 and r.distance>=r.route.spec.wind[sides.size()].x:
				var sign_x := 1. if sides.size()==1 else -1.
				if r.pos.x*sign_x>5.: hit |= 1<<sides.size()
				sides.append(r.pos.x)
			effort += absf(aim.x)
			if r.finished: break
		var mask := r.goals.mask(r)
		print("STATS ",run," at roots ",sides," mask ",mask," marks ",r.goals.passed," boost ",events," time ",r.elapsed)
		if not r.finished or r.recoveries or sides.size()!=3 or effort<8.: valid = false
		if r.goals.passed!=hit or r.goals.skill!=(run==1) or events!=int(run==1): valid = false
		if run>=2 and (hit!=(7 ^ (1<<(run-2))) or mask!=5): valid = false
		if run==0 and (hit!=0 or mask!=1):valid=false
		if run==1 and (hit!=7 or mask!=7):valid=false
	if valid: print("PASS woodland alternate slalom, bare lane and three individual misses")
	else: printerr("FAILED woodland skill")
	quit(0 if valid else 1)
