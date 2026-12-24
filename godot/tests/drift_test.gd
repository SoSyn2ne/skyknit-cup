extends SceneTree

const Course = preload("res://course.gd")
const DT := 1. / 60.
var failures := 0

func expect(ok: bool, why: String) -> void:
	if not ok:
		failures += 1
		printerr("FAIL ",why)

func at(metres: float, id := "forest", tour := false):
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

func hold(r, frames: int, x := .65) -> void:
	for i in frames: r.step(DT,Vector2(x,0),false,true)

func timings() -> void:
	for pair in [[3,0],[12,0],[14,1],[20,1],[21,2],[24,2],[28,2],[30,1],[39,1],[40,0],[70,0]]:
		var r = at(560.)
		hold(r,pair[0])
		r.step(DT,Vector2.ZERO,false)
		var rank := int(r.drift.count)+int(r.drift.perfects)
		expect(rank==pair[1] and r.boosting==(rank>0) and not r.recoveries,"release frame "+str(pair[0]))
		expect(r.launch==0. and r.reward==0. and not r.shortcut,"independent rewards")
	for side in [-1,1]:
		var r = at(560. if side>0 else 970.)
		hold(r,24,side)
		expect(r.braking and not r.boosting and r.drift.side==side and r.speed<r.CRUISE,"fold into bend")
		for i in 3: r.step(DT,Vector2.ZERO,false,true)
		r.step(DT,Vector2.ZERO,false)
		expect(r.drift.perfects==1,"simultaneous thumb release")
		hold(r,24,side)
		r.step(DT,Vector2.ZERO,false)
		expect(not r.boosting and r.drift.count==1,"no second reward on the same bend")

func exit_steering() -> void:
	var r = at(560.)
	hold(r,24)
	# Countersteering starts the exit. Input ordering on this tick must
	# not invalidate the turn the player just completed.
	r.step(DT,Vector2.LEFT,false)
	expect(r.drift.perfects==1 and r.boosting,"can aim at exit on release")

func rearm_on_release() -> void:
	for protection in [false,true]:
		var r = at(560.)
		if protection: r.reward = DT
		else: hold(r,3)
		r.step(DT,Vector2.ZERO,false)
		hold(r,24)
		r.step(DT,Vector2.ZERO,false)
		expect(r.drift.perfects==1,"one clean brake-up is enough to try again")

func same_bend_after_recovery() -> void:
	var r = at(501.)
	# The first payout is before the gate at the beginning of a long bend.
	r.safe_position = r.route.point(r.route.gates[r.index-1])
	hold(r,24)
	r.step(DT,Vector2.ZERO,false)
	expect(r.drift.count==1,"first reward before checkpoint")
	r.recover()
	expect(r.distance<500.,"recovery before turn")
	for i in 1000:
		r.step(DT,r.pilot(),false)
		if r.distance>=680.:break
	hold(r,24)
	r.step(DT,Vector2.ZERO,false)
	expect(r.distance>=680. and r.recoveries==1,"same bend reached a second time")
	expect(r.drift.count==1 and not r.boosting,"no repeated payout after recovery")

func performance() -> void:
	var r = at(560.)
	var ordinary = at(560.)
	# A live shortcut reward disables drift, but braking suppresses its thrust.
	ordinary.reward=1.
	hold(r,10)
	hold(ordinary,10)
	var heading: Vector3 = r.route.tangent(560.)
	var sharp := rad_to_deg(heading.angle_to(r.direction))
	var standard := rad_to_deg(heading.angle_to(ordinary.direction))
	print("turn after 10 ticks %.2f vs ordinary %.2f degrees" % [sharp,standard])
	expect(sharp>standard+4. and r.direction.dot(ordinary.direction)>0.,"quicker turn during fold")
	var speeds := []
	for frames in [17,24]:
		r = at(560.)
		hold(r,frames)
		r.charge=0.
		for i in 27: r.step(DT,r.pilot(),false)
		speeds.append(r.speed)
		expect(r.boosting and r.speed>r.CRUISE+10. and r.charge>0.,"burst with empty gauge")
		var before: float = r.charge
		for i in 6: r.step(DT,r.pilot(),true)
		expect(is_equal_approx(before,r.charge),"no manual fuel cost during burst")
		r.pause()
		var left: float = r.drift.burst
		for i in 90: r.step(DT,Vector2.ZERO,false)
		expect(left==r.drift.burst,"pause freezes earned boost")
		r.pause()
		for i in 90: r.step(DT,r.pilot(),false)
		expect(not r.boosting and r.drift.burst==0. and r.drift.count==1,"reward expires once")
	expect(speeds[1]>speeds[0]+3.,"perfect faster than good")
	print("exit speed after 0.45 s ",speeds)

func rejected() -> void:
	for action in ["straight","wrong","reverse","neutral","pause","recover","shortcut","launch","soar","slow","long brake"]:
		var r = at(560.)
		match action:
			"straight": r = at(85.)
			"launch": r.launch=1.
			"shortcut": r.reward=1.
			"slow": r.speed=25.
			"soar":
				r=at(1660.,"meadow",true)
				r.goals.in_zone=true
			"long brake": hold(r,15,0.)
		hold(r,24,-.7 if action=="wrong" else .7)
		match action:
			"reverse": hold(r,1,-.7)
			"neutral": hold(r,10,0.)
			"pause":
				r.pause()
				r.pause()
			"recover": r.recover()
		r.step(DT,Vector2.ZERO,false)
		expect(r.drift.count==0 and r.drift.burst==0.,action+" must not pay")
		if action=="soar": expect(not r.goals.failed and not r.boosting,"no forced boost")
	var r = at(560.)
	hold(r,24)
	r.step(DT,Vector2.ZERO,false)
	r.recover()
	expect(r.drift.count==1 and not r.boosting and r.drift.burst==0.,"recovery drops burst, keeps score")
	r.reset()
	expect(r.drift.count==0 and r.drift.perfects==0 and r.drift.bend==0,"retry resets drift")

func _initialize() -> void:
	if "drift" not in Course.new():
		printerr("FAIL course has no air drift")
		quit(1)
		return
	timings()
	exit_steering()
	rearm_on_release()
	same_bend_after_recovery()
	performance()
	rejected()
	if not failures: print("PASS drift windows, steering, free boost, directional and lifecycle guards")
	quit(int(failures>0))
