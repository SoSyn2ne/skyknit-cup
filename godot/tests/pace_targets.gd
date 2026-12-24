extends SceneTree

# Same throttle in both fast runs isolates the value of the alternate route
# and of the single refill. No changes to actor position, time or gate state.
const Course = preload("res://course.gd")
const Catalog = preload("res://tour/catalog.gd")

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	var ids := [args[1]] if args.size()>1 else Catalog.ids()
	var pass_all := true
	for id in ids:
		var runs := []
		for attempt in 4:
			var r := Course.new(id)
			r.laps = 1
			r.touring = attempt!=2
			r.reset()
			r.start()
			for tick in 10000:
				var throttle := attempt>0 and r.pilot_boost()
				r.step(1./60.,r.pilot(attempt>=2),throttle)
				if r.finished: break
			var required := attempt==3
			if not r.finished or r.recoveries or (required and r.goals.mask(r)!=7):
				push_error("FAILED %s trial %d, rec %d stars %d"%[id,attempt,r.recoveries,r.goals.mask(r)])
				pass_all = false
			runs.append(r.elapsed)
		var target: float = Catalog.BOOK[id].target
		if runs[0] <= target or runs[3] >= target:
			printerr("FAILED time star calibration ",id)
			pass_all = false
		print("MEASURE ",id," safe=",runs[0]," boost=",runs[1]," alternate_free=",runs[2]," tour=",runs[3]," target=",target)
	if pass_all: print("PASS measured targets")
	quit(0 if pass_all else 1)
