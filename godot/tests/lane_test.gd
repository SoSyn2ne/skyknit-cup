extends SceneTree
const Course = preload("res://course.gd")
func _initialize() -> void:
	var all_good := true
	for attempt in 4:
		var r := Course.new("fjord")
		r.touring = true
		r.laps = 1
		r.reset()
		r.start()
		var minimum := 60.
		var maximum := -1.
		var side := 0.
		var samples := 0
		for tick in 7700:
			var stick := r.pilot(attempt!=0)
			if r.distance>275. and r.distance<300.:
				if attempt==2: stick=Vector2.UP
				if attempt==3: stick=Vector2.RIGHT
			r.step(1./60.,stick,attempt==1 and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9))
			if r.distance>=256. and r.distance<=364.:
				samples += 1
				minimum=minf(minimum,r.pos.y)
				maximum=maxf(maximum,r.pos.y)
				side=maxf(side,absf(r.pos.x))
			if r.finished: break
		print("STATS trial ",attempt," lane y ",minimum,"..",maximum," side ",side," skill ",r.goals.skill," hit ",r.goals.passed," time ",r.elapsed)
		var valid := minimum>=4. and maximum<=14. and side<=8.
		all_good = all_good and valid==(attempt==1) and r.goals.skill==valid and samples>80 and r.finished and r.recoveries==0
	if all_good: print("PASS sustained paired-ship channel across entire segment")
	else: printerr("FAILED lane")
	quit(0 if all_good else 1)
