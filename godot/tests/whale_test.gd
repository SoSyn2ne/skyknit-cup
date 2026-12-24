extends SceneTree

const Course=preload("res://course.gd")

# All trials steer the full loop. The expert follows each aperture by eye
# through the same guidance and boost budget used for timed measurements.
func _initialize() -> void:
	var valid:=true
	var measured:=[]
	for trial in 11:
		var r:=Course.new("whale")
		r.laps=1
		r.touring=trial!=10
		r.reset()
		r.start()
		var paid:=0
		var reset_once:=false
		var hits:=[]
		var highest:=0.
		var low:=999.
		for tick in 7700:
			var s:=r.distance
			var stick:=r.pilot(trial!=0)
			if trial in [2,3,4]:
				var at:float=r.route.spec.wind[trial-2].x
				var away:=smoothstep(at-79.,at-38.,s)*(1.-smoothstep(at-8.,at+5.,s))
				stick.x-=.62*away
			var before:=r.goals.paid
			var pattern:=r.goals.passed
			r.step(1./60.,stick,trial!=9 and r.pilot_boost())
			if r.goals.passed!=pattern:hits.append([r.goals.chain,snappedf(s,.1),snappedf(r.pos.y,.1)])
			if not before and r.goals.paid:paid+=1
			highest=maxf(highest,r.pos.y)
			if s>2750.:low=minf(low,r.pos.y)
			if trial>=5 and trial<=8 and not reset_once and s>[2162.,2220.,2451.,2675.][trial-5]:
				reset_once=true
				var mark_count:=r.index
				var time:=r.elapsed
				r.recover()
				if r.goals.chain!=0 or r.index!=mark_count or r.elapsed!=time:valid=false
			if r.finished:break
		var result:=r.goals.mask(r)
		var success:=trial in [1,5,8,9]
		var expect:=0 if trial==10 else (3 if trial==9 else 7 if success else 5)
		print("TRIAL ",trial," t=",snappedf(r.elapsed,.01)," mask=",result," hits=",r.goals.passed," awards=",paid,
			" high=",snappedf(highest,.1)," low=",snappedf(low,.1)," resets=",r.recoveries," wind=",hits)
		if not r.finished or r.index!=18 or r.recoveries!=int(reset_once):valid=false
		if success!=r.goals.skill or paid!=int(success) or result!=expect:valid=false
		if trial in [2,3,4] and r.goals.passed!=(7-(1<<(trial-2))):valid=false
		if highest<464. or low>123.:valid=false
		measured.append(r.elapsed)
	if measured[0]-measured[1]<1. or measured[9]-measured[1]<7.:valid=false
	if Course.new("whale").route.spec.target!=73.:valid=false
	if valid:print("PASS linked ascent, bank and dive, three misses, gate-specific recovery, one refill and scenic return")
	else:printerr("FAILED storm circuit")
	quit(0 if valid else 1)
