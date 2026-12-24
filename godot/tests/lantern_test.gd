extends SceneTree

const Course = preload("res://course.gd")
const X := [-67.,-169.,-270.]
const Z := [-602.,-595.,-602.]

func _initialize() -> void:
	var ok:=true
	var roof_time:=0.
	for run in 9:
		var r:=Course.new("lantern")
		r.touring=run!=2
		r.laps=1
		r.reset()
		r.start()
		var outside:=false
		var paid:=0
		var stopped:=false
		var positions:=[]
		for tick in 8500:
			var was_paid:=r.goals.paid
			var old:=r.pos
			var s:=r.distance
			var stick:=r.pilot(run!=0)
			if run in [3,4,5]:
				var station:float=r.route.spec.wind[run-3].x
				var bias:=smoothstep(station-75.,station-37.,s)*(1.-smoothstep(station-6.,station+12.,s))
				stick.x+=.43*bias
			r.step(1./60.,stick,r.pilot_boost() and run!=8)
			if r.goals.paid and not was_paid:paid+=1
			for i in 3:
				if absf(s-r.route.spec.wind[i].x)>53.:continue
				if absf(r.pos.x-X[i])<23.:
					if run==0:
						if r.pos.y<47.: outside=true
					elif absf(r.pos.z-Z[i])>17.3 or r.pos.y<3. or r.pos.y>24.8:outside=true
				if old.x>X[i] and r.pos.x<=X[i]:
					positions.append(Vector2(r.pos.y,r.pos.z-Z[i]).snapped(Vector2.ONE*.1))
			if not stopped and ((run==6 and s>946.) or (run==7 and s>1051.)):
				r.recover()
				stopped=true
				if r.goals.chain:ok=false
			if r.finished:break
		print("TRIAL ",run," lap ",snappedf(r.elapsed,.01)," stars ",r.goals.mask(r)," paid ",paid," gates ",r.index," marks ",r.goals.passed," resets ",r.recoveries," obstructed ",outside," (y,dz) ",positions)
		if not r.finished or r.recoveries!=int(stopped) or outside:ok=false
		if run==0:
			roof_time=r.elapsed
			if r.goals.skill or paid or r.goals.mask(r)!=5:ok=false
		if run==1 and (r.goals.mask(r)!=7 or paid!=1 or not r.goals.paid):ok=false
		if run==2 and (paid or r.goals.mask(r)):ok=false
		if run in [3,4,5] and (r.goals.skill or paid or r.goals.passed!=7-(1<<(run-3))):ok=false
		if run in [6,7] and (not stopped or not r.goals.skill or paid!=1):ok=false
		if run==8 and (r.goals.mask(r)!=3 or paid!=1):ok=false
		if run==1 and roof_time-r.elapsed<1.:
			print("FAILED inner canal saves less than one second ",roof_time-r.elapsed)
			ok=false
	if ok:print("PASS three covered halls or rooftops, misses at each lantern, reentry and single wind charge")
	else:printerr("FAILED lantern passes")
	quit(0 if ok else 1)
