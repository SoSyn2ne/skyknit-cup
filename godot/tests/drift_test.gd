extends SceneTree

const Course = preload("res://course.gd")
const DT := 1. / 60.
var failures := 0

func expect(ok:bool, why:String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ",why)

func at(metres := 85., id := "forest", tour := false):
	var r := Course.new(id)
	r.touring = tour
	r.laps = 1
	r.start()
	r.countdown = 0.
	r.distance = metres
	r.pos = r.route.point(metres)
	r.index = r.route.gates.bsearch(metres)
	r.direction = r.route.tangent(metres)
	return r

func hold(r, frames:int, x:=.45) -> void:
	for i in frames: r.step(DT,Vector2(x,0),false,true)

func stages() -> void:
	for pair in [[1,0],[11,0],[12,1],[29,1],[30,2],[53,2],[54,3],[90,3]]:
		var r = at()
		hold(r,1)
		hold(r,pair[0]-1,0.)
		expect(r.drift.side==1 and r.drift.level()==pair[1],"held at tick "+str(pair[0]))
		r.step(DT,Vector2.LEFT,false)
		expect(r.drift.released==pair[1] and r.boosting==(pair[1]>0) and not r.recoveries,"exit tick "+str(pair[0]))
		expect(r.drift.count==int(pair[1]>0) and r.drift.max_charges==int(pair[1]==3),"grade and count")
		var total:int = r.drift.count
		r.step(DT,Vector2.ZERO,false)
		expect(r.drift.count==total,"single payout")
	var long_hold = at()
	for i in 900: long_hold.drift.advance(long_hold,DT,-1.,true)
	expect(long_hold.drift.level()==3 and not long_hold.drift.count,"15 seconds held")
	long_hold.drift.advance(long_hold,DT,1.,false)
	expect(long_hold.drift.released==3,"long hold still pays")

func anywhere() -> void:
	for location in [85.,560.]:
		for side in [-1,1]:
			var r = at(location)
			hold(r,40,0.)
			expect(not r.drift.side and r.speed<32.,"brake only")
			hold(r,13,side)
			expect(r.drift.side==side and r.drift.level()==1,"low speed and late steering")
			hold(r,10,0.)
			hold(r,8,-side)
			expect(r.drift.side==-side and r.drift.level()==2,"neutral then countersteer")
			r.step(DT,Vector2.ZERO,false)
			hold(r,12,side)
			r.step(DT,Vector2.ZERO,false)
			expect(r.drift.count==2 and r.drift.released==1,"no distance lockout or same-corner limit")
	for action in ["launch","reward","shortcut"]:
		var r = at()
		r.set(action,true if action=="shortcut" else 1.)
		for i in 14:r.drift.advance(r,DT,.5,true)
		r.drift.advance(r,DT,0.,false)
		expect(r.drift.count==1,action+" permits steering and charging")
	var full = at()
	hold(full,96,1.)
	expect(not full.wrong_way and not full.recoveries and full.drift.level()==3,"sustained turn stays forward")

func performance() -> void:
	var speeds := []
	var times := []
	for frames in [12,30,54]:
		var r = at()
		hold(r,frames,.32)
		r.charge=0.
		r.step(DT,Vector2.ZERO,false)
		times.append(r.drift.burst)
		for i in 25: r.step(DT,r.pilot(),false)
		speeds.append(r.speed)
		expect(r.boosting and r.speed>r.CRUISE+10.,"empty gauge exit")
		var before: float = r.charge
		for i in 6: r.step(DT,r.pilot(),true)
		expect(is_equal_approx(before,r.charge),"no manual fuel use")
		r.pause()
		var left: float = r.drift.burst
		for i in 90: r.step(DT,Vector2.ZERO,false)
		expect(left==r.drift.burst,"pause freezes earned boost")
		r.pause()
		for i in 120:r.step(DT,r.pilot(),false)
		expect(not r.boosting and not r.drift.burst and r.drift.count==1,"expires once")
	expect(speeds[0]<speeds[1] and speeds[1]<speeds[2],"increasing speeds")
	expect(times[0]<times[1] and times[1]<times[2],"increasing durations")
	print("Exit speeds ",speeds," durations ",times)

func interruptions() -> void:
	for action in ["pause","recover","cancel","wrong_way","soar"]:
		var r = at(1660.,"meadow",true) if action=="soar" else at()
		if action=="soar": r.goals.in_zone=true
		hold(r,25)
		match action:
			"pause":
				r.pause()
				r.pause()
			"recover": r.recover()
			"cancel": r.drift.cancel()
			"wrong_way": r.wrong_way=true
		hold(r,15)
		r.step(DT,Vector2.ZERO,false)
		expect(not r.drift.count and not r.drift.burst,action+" must not pay")
		if action=="soar":
			expect(not r.goals.failed and not r.boosting and r.drift.result=="protected","protect tour star")
		else:
			hold(r,15)
			r.step(DT,Vector2.ZERO,false)
			expect(r.drift.count==1,"rearm after "+action)
	var r = at()
	hold(r,24)
	r.step(DT,Vector2.ZERO,false)
	r.recover()
	expect(r.drift.count==1 and not r.boosting and not r.drift.burst,"recovery drops burst")
	r.reset()
	expect(not r.drift.count and not r.drift.max_charges and not r.drift.side,"retry resets drift")

func _initialize() -> void:
	var r = at()
	hold(r,20)
	if r.drift.side!=1 or not r.drift.has_method("level"):
		printerr("FAIL expected three-stage drift on a straight")
		quit(1)
		return
	stages()
	anywhere()
	performance()
	interruptions()
	if not failures: print("PASS free drift, 3 charge levels, neutral hold, release and interruption safety")
	quit(int(failures>0))
