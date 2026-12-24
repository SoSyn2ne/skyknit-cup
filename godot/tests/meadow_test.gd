extends SceneTree

# Passes use the actual steering, descent and thermal field. Three wind marks
# buy a refill, while only the climb and crest decide the course challenge.
const Course = preload("res://course.gd")

func _initialize() -> void:
	var ok := true
	var cruise_line := 0.
	for trial in 11:
		var r := Course.new("meadow")
		if trial==10:
			r.route.spec = r.route.spec.duplicate(true)
			r.route.spec.thermals = []
		r.laps=1
		r.touring=trial!=2
		r.reset()
		r.start()
		var paid := 0
		var boost_ticks := 0
		var stopped := false
		var before := false
		for tick in 9500:
			var s := r.distance
			var flying := trial!=0
			if trial in [3,4,5]:
				var mark:Vector4 = r.route.spec.wind[trial-3]
				if s>=mark.x-79. and s<=mark.x:flying=false
			var quiet := s>=1647. and s<=2083.
			var boost := not quiet and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9)
			if trial==6 and s>1870. and s<2050. and not boost_ticks:
				boost=true
			if trial==9: boost=false
			r.step(1./60.,r.pilot(flying),boost)
			if quiet and r.boosting: boost_ticks+=1
			if not before and r.goals.paid: paid+=1
			before=r.goals.paid
			if not stopped and ((trial==7 and s>1939.) or (trial==8 and s>1680.)):
				r.recover()
				stopped=true
			if r.finished:break
		print("STATS trial=",trial," lap=",snappedf(r.elapsed,.01)," stars=",r.goals.mask(r)," marks=",r.goals.passed," paid=",paid," resets=",r.recoveries," boost_ticks=",boost_ticks)
		if not r.finished or r.recoveries!=int(stopped) or paid>1:ok=false
		if trial==0:cruise_line=r.elapsed
		if trial==1 and cruise_line-r.elapsed<.75:
			print("FAILED wind core advantage ",cruise_line-r.elapsed)
			ok=false
		if trial==0 and (r.goals.skill or paid):ok=false
		if trial==1 and (paid!=1 or r.goals.mask(r)!=7):ok=false
		if trial==2 and (paid or r.goals.mask(r)):ok=false
		if trial in [3,4] and (paid or r.goals.mask(r)!=7):ok=false
		if trial==5 and (paid or r.goals.mask(r)!=5):ok=false
		if trial==6 and (boost_ticks!=1 or r.goals.mask(r)!=5 or paid!=1):ok=false
		if trial==7 and (not stopped or r.goals.skill or paid):ok=false
		if trial==8 and (not stopped or not r.goals.skill or paid!=1):ok=false
		if trial==9 and (r.goals.mask(r)!=3 or paid!=1):ok=false
		if trial==10 and (r.goals.skill or paid!=1 or r.goals.lift_metres>0.):ok=false
	if ok:print("PASS thermal ascent, summit, boost, recovery and independent wind sequence")
	else:printerr("FAILED thermal ascent")
	quit(0 if ok else 1)
