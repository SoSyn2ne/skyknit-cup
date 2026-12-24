extends SceneTree
const Circuit = preload("res://course.gd")
func _initialize() -> void:
	var r := Circuit.new()
	assert(r.laps == 3)
	assert(r.valid_time("invalid") == 0 and r.valid_time(-5.) == 0 and r.valid_time(NAN) == 0)
	r.laps = 1
	var path := r.route
	assert(path.curve.closed and path.length >= 3000 and path.length <= 4000)
	assert(path.point(0).distance_to(path.point(path.length)) < .01)
	assert(path.gates.size() == 18 and path.sections.size() == 9)
	assert(path.tangent(0).dot(path.tangent(path.length-1.)) > .995)
	for s in path.gates:
		var c := path.point(s)
		var v := path.tangent(s)
		assert(r.crosses(c-v*40,c+v*40,c,v,15))
		assert(not r.crosses(c+v,c-v,c,v,15))
		assert(not r.crosses(c-v+Vector3.UP*35,c+v+Vector3.UP*35,c,v,15))
	r.start()
	for tick in 180:
		r.step(1./60.,Vector2.ZERO,tick>171)
	assert(r.launch > 0 and r.elapsed == 0)
	r.step(.01,Vector2.RIGHT,true)
	assert(r.pos.x > 0 and r.boosting and r.charge == 1)
	r.launch = 0
	r.step(.01,Vector2.ZERO,true)
	assert(r.boosting and r.charge < 1)
	r.pause()
	var t := r.elapsed
	r.step(.5,Vector2.ZERO,false)
	assert(r.elapsed == t)
	r.reset()
	r.start()
	var peak := 0.
	var lift := false
	for i in 7500:
		r.step(1./60.,r.pilot(),false)
		if r.distance > 1930 and r.distance < 2160: peak = maxf(peak,r.speed)
		if r.distance > 1180 and r.distance < 1260 and r.speed > Circuit.CRUISE+4.: lift = true
		if r.finished: break
	assert(r.finished and r.recoveries == 0)
	assert(peak > 55. and lift)
	assert(r.elapsed >= 80 and r.elapsed <= 110)
	var regular := r.elapsed
	r.reset()
	r.start()
	for i in 7500:
		r.step(1./60.,r.pilot(true),false)
		if r.finished: break
	assert(r.finished and r.recoveries == 0 and r.cuts == 2 and r.elapsed < regular)
	print("PASS shortcuts ",r.elapsed," s, main ",regular)
	print("PASS circuit ",path.length," m, ",r.elapsed," s, sectors ",path.sections)
	r.laps = 3
	r.reset()
	r.start()
	for i in 21500:
		r.step(1./60.,r.pilot(),i < 181)
		if i == 181: assert(r.launch == 0)
		if r.finished: break
	assert(r.finished and r.lap_times.size() == 3 and r.lap == 3 and r.recoveries == 0)
	assert(absf(r.lap_times[0]+r.lap_times[1]+r.lap_times[2]-r.elapsed)<.001)
	print("PASS full race ",r.elapsed," ",r.lap_times)
	r.reset()
	r.start()
	r.countdown = 0
	r.direction = Vector3.BACK
	r.step(.016,Vector2.ZERO,false)
	assert(r.wrong_way)
	r.reset()
	r.start()
	r.countdown = 0
	r.charge = .15
	for i in 25: r.step(1./60.,Vector2.RIGHT,false,true)
	assert(r.braking and r.speed < r.CRUISE and r.charge > .20)
	print("PASS wrong-way, air brake, charge")
	quit()
