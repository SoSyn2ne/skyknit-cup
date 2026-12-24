extends SceneTree

# The clock star, the two astronomical planes and the optional wind sequence
# are independent. Miss each plane using ordinary steering, no position edits.
const Course = preload("res://course.gd")

func _initialize() -> void:
	var ok := true
	var laps := []
	for trial in 7:
		var r := Course.new("dunes")
		r.laps=1
		r.touring=trial!=2
		r.reset()
		r.start()
		var paid := 0
		var crossings := [0,0]
		var expected := [0,0]
		var missed := false
		var stopped := false
		var path := 0.
		var elapsed := 0.
		var last := r.pos
		for tick in 9200:
			var prior := r.goals.paid
			var s := r.distance
			var use_markers := trial!=0
			if trial in [3,4,5]:
				var mark:Vector4 = r.route.spec.wind[trial-3]
				if s>=mark.x-75. and s<=mark.x:use_markers=false
			var stick := r.pilot(use_markers)
			var throttle := trial!=6 and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9)
			r.step(1./60.,stick,throttle)
			if s>175. and s<599.:
				path+=last.distance_to(r.pos)
				elapsed+=1./60.
				for i in 2:
					var axis:Vector3 = Basis.from_euler(r.route.spec.tilt[i]*PI/180.) * Vector3.FORWARD
					var center:Vector3=r.goals.centers[i+1]
					if absf(axis.dot(r.goals.normals[i+1])-1.)>.0001:missed=true
					if r.crosses(last,r.pos,center,axis,10.):
						expected[i]+=1
					if r.crosses(last,r.pos,center,axis,52.):
						crossings[i]+=1
			if r.goals.paid and not prior: paid+=1
			if trial==6 and not stopped and r.distance>423.:
				r.recover()
				stopped=true
			last=r.pos
			if r.finished:break
		laps.append(r.elapsed)
		print("STATS ",trial," lap=",snappedf(r.elapsed,.01)," m=",snappedf(path,.1)," s=",snappedf(elapsed,.01)," outer=",crossings," center=",expected," stars=",r.goals.mask(r)," marks=",r.goals.passed," paid=",paid," wrong_plane=",missed," resets=",r.recoveries)
		if not r.finished or r.recoveries!=int(stopped) or paid>1 or missed:ok=false
		if trial!=6 and crossings!=[1,1]:ok=false
		if trial==0 and (expected!=[0,0] or paid or r.goals.mask(r)!=5):ok=false
		if trial==1 and (expected!=[1,1] or paid!=1 or r.goals.mask(r)!=7):ok=false
		if trial==2 and (expected!=[1,1] or paid or r.goals.mask(r)):ok=false
		if trial==3 and (r.goals.mask(r)!=7 or paid or r.goals.passed!=6):ok=false
		if trial==4 and (expected!=[0,1] or paid or r.goals.mask(r)!=5):ok=false
		if trial==5 and (expected!=[1,0] or paid or r.goals.mask(r)!=5):ok=false
		if trial==6 and (not stopped or paid>1 or not r.goals.skill):ok=false
	if laps[1]>=laps[0] or laps[2]>=laps[0]:ok=false
	if ok:print("PASS tilted astronomical apertures, misses, interrupted approach and one wind charge")
	else:printerr("FAILED astronomical crossing")
	quit(0 if ok else 1)
