extends SceneTree

func _initialize() -> void:
	var all_good:=true
	var times:=[]
	for i in 5:
		var r:=preload("res://course.gd").new("falls")
		r.laps=1
		r.touring=i!=2
		r.reset()
		r.start()
		var ticks:=0
		var paid:=0
		var peak:=-INF
		var low:=INF
		var across:=0.
		var hall:AABB=r.route.spec.hall
		var previous:=r.pos
		var cut:=false
		var path_length:=0.
		var path_duration:=0.
		for tick in 9400:
			var was_paid:=r.goals.paid
			var throttle:=i!=4 and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9)
			var stick:=r.pilot(i!=0)
			if i==3 and r.distance>673. and r.distance<730.: stick=r.pilot(false)
			r.step(1./60.,stick,throttle)
			if r.distance>406. and r.distance<1017.:
				path_length+=r.pos.distance_to(previous)
				path_duration+=1./60.
			if r.pos.z<=hall.end.z and r.pos.z>=hall.position.z and r.distance<1100.:
				peak=maxf(r.pos.x,peak)
				low=minf(r.pos.x,low)
				if hall.has_point(r.pos):
					ticks+=1
					across+=absf(r.pos.z-previous.z)
				if i==4 and not cut and r.pos.z< -645.:
					r.recover()
					cut=true
			if not was_paid and r.goals.paid:paid+=1
			previous=r.pos
			if r.finished:break
		print("STATS branch ",i," x=",snappedf(low,.1),"..",snappedf(peak,.1)," inside ",ticks," frames ",snappedf(across,.1)," m, path ",snappedf(path_length,.1)," m ",snappedf(path_duration,.01)," s; rec ",r.recoveries," finish ",r.elapsed," paid ",paid," stars ",r.goals.mask(r))
		var complete:bool=r.finished and r.index==r.route.gates.size()
		if not complete or r.recoveries!=int(i==4) or paid>1:all_good=false
		if i==0 and (ticks or r.goals.skill or r.goals.mask(r)!=5):all_good=false
		if i==1 and (not r.goals.skill or ticks<130 or paid!=1 or r.goals.mask(r)!=7):all_good=false
		if i==2 and (r.goals.paid or r.goals.mask(r)!=0 or ticks<130):all_good=false
		if i==3 and (r.goals.skill or r.goals.paid or ticks==0):all_good=false
		if i==4 and not (cut and r.goals.skill and r.goals.mask(r)==3):all_good=false
		times.append([path_length,path_duration])
	if times[0][0]<=times[2][0] or times[0][1]<=times[2][1]:all_good=false
	if all_good:print("PASS both branches, a shorter passage, re-entry and independent reward")
	else:printerr("FAILED curtain")
	quit(0 if all_good else 1)
