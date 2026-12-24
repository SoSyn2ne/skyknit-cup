extends SceneTree

const Course=preload("res://course.gd")
const DT:=1./60.
var errors:=0

func expect(ok:bool,context:String) -> void:
	if not ok:
		printerr("FAIL ",context)
		errors+=1

func _initialize() -> void:
	for miss in [true,false]:lava(miss)
	choices()
	rewards()
	if errors==0:print("PASS clean gate acceptance, alternate guidance, lane height and bounded boost")
	quit(int(errors>0))

func lava(miss:bool) -> void:
	var r:=Course.new("lava")
	r.touring=true
	r.laps=1
	r.start()
	var moved:=false
	var early:=false
	for i in 7300:
		if miss and not moved and r.index==12 and r.distance>=r.route.gates[12]-3.:
			# Pass the longitudinal plane outside its allowed aperture.
			r.pos.y+=36.
			moved=true
		elif not miss and not moved and r.index==13:
			moved=true
			r.recover()
		r.step(DT,Vector2.ZERO if miss and moved and not r.recoveries else r.pilot(),false)
		if r.index<13 and r.goals.skill:early=true
		if r.finished:break
	expect(r.finished and moved and r.recoveries==1,"complete lava after one recovery")
	expect(not early,"credit before the valid rib exit")
	expect(bool(r.goals.mask(r)&2)!=miss,"clean exit depends on accepted gate, miss="+str(miss))

func choices() -> void:
	var r:=Course.new("falls")
	if not r.has_method("waypoint"):
		expect(false,"missing alternate flight cue")
		return
	r.distance=610.
	r.index=3
	for tour in [true,false]:
		r.touring=tour
		r.pos=r.route.point(610.)
		expect(r.call("waypoint")==r.route.point(710.),"preserve the outer river")
		r.pos+=r.goals.offset(r.route,610.)
		var arrow:Vector3=r.call("waypoint")
		expect(r.route.spec.hall.has_point(arrow),"cue must stay inside chosen hall")
	r.distance=958.
	r.pos=r.route.point(r.distance)
	expect(r.call("waypoint")==r.route.point(r.route.gates[3]),"aim at the required exit plane")

func rewards() -> void:
	var r:=Course.new("fjord")
	r.touring=true
	r.laps=1
	if r.goals.has_method("lane_cue"):
		r.distance=310.
		r.pos=r.goals.centers[1]
		for h in [3.5,7.25,14.8]:
			r.pos.y=h
			var message:String=r.goals.call("lane_cue",r)
			expect(message.contains("%.1f"%h) and message.contains("상승" if h<4. else ("하강" if h>14. else "유지")),"altitude cue "+message)
		r.pos=r.goals.centers[1]+r.route.tangent(r.distance).cross(Vector3.UP).normalized()*10.
		expect("왼쪽" in r.goals.call("lane_cue",r),"cue toward channel centre")
		r.distance=600.
		expect(r.goals.call("lane_cue",r)=="","clear notice after lane")
	else:expect(false,"no current altitude during the fjord challenge")
	for amount:float in [.15,.9,1.]:
		r.reset()
		r.charge=amount
		for i in 3:
			r.distance=r.route.spec.wind[i].x
			r.pos=r.goals.centers[i]+r.goals.normals[i]
			r.goals.advance(r,r.pos-2.*r.goals.normals[i])
		expect(r.goals.paid and is_equal_approx(r.charge,minf(1.,amount+.45)),"bounded refill")
		var credit=r.goals.get("replenished")
		expect(credit is float and is_equal_approx(credit,r.charge-amount),"boost message must match amount "+str(amount))
