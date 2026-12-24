extends SceneTree

const Course = preload("res://course.gd")
const DT := 1./60.

func _initialize() -> void:
	if not FileAccess.file_exists("res://tour/objectives.gd"):
		printerr("FAILED no tour objectives")
		quit(1)
		return
	for id in ["eldorado","lava","frost"]:
		trial(id,false,false)
		trial(id,true,false)
		trial(id,true,true)
	recovery()
	print("PASS free vs world tour, missed marks, cut, recovery and bonus")
	quit()

func trial(id:String, skilled:bool, tour:bool) -> void:
	var r = Course.new(id)
	r.touring = tour
	r.laps = 1
	r.reset()
	r.start()
	var peak := 0
	var changed := 0
	var previous := false
	for tick in 9700:
		if tick == 205:
			r.pause()
			var where: Vector3 = r.pos
			r.step(DT, Vector2.DOWN,true)
			assert(r.pos == where)
			r.pause()
		assert(r.goals.mask(r)==0)
		r.step(DT, r.pilot(skilled),skilled and (r.countdown < .13 and (r.elapsed < 4.5 or fmod(r.elapsed,6.) < 2.9)))
		peak = maxi(peak,r.goals.chain)
		if previous != r.goals.paid: changed += 1
		previous = r.goals.paid
		if r.finished: break
	print("TRIAL ",id," tour=",tour," skill=",skilled," time=",r.elapsed," peak=",peak," rec=",r.recoveries," stars=",r.goals.mask(r))
	assert(r.finished and r.recoveries==0)
	if tour: assert(r.goals.mask(r)==7 and peak==3 and changed==1)
	else: assert(r.goals.mask(r)==0 and peak==0 and changed==0)
	r.reset()
	assert(not r.goals.skill and not r.goals.paid and r.goals.chain==0)

func recovery() -> void:
	for id in ["lava","frost"]:
		var r = Course.new(id)
		r.touring = true
		r.laps = 1
		r.reset()
		r.start()
		var interrupted := false
		var times := 0
		for tick in 10000:
			var previous: bool = r.goals.paid
			r.step(DT,r.pilot(id!="frost"),false)
			if r.goals.paid != previous: times += 1
			if not interrupted and id=="lava" and r.distance>2110.:
				interrupted = true
				r.recover()
			if r.finished: break
		assert(r.finished and r.goals.mask(r)==1)
		assert(times == (1 if id=="lava" else 0))
	var r = Course.new("frost")
	r.touring = true
	r.laps = 1
	r.reset()
	r.start()
	var paid_count := 0
	var missed := false
	var used := false
	for tick in 12000:
		var before: bool = r.goals.paid
		if not before: r.charge = .1
		r.step(DT,r.pilot(true),false)
		if not missed and r.goals.chain==2:
			r.recover()
			assert(r.goals.chain==0)
			missed = true
		if not before and r.goals.paid:
			paid_count += 1
			assert(r.charge>=.45)
		if r.goals.paid and not used:
			used = true
			r.recover()
			assert(r.goals.paid)
		if r.finished: break
	assert(r.finished and missed and used and paid_count==1 and r.goals.mask(r)==3)
