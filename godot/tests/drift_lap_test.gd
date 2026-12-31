extends SceneTree

const Course:=preload("res://course.gd")
const Catalog:=preload("res://tour/catalog.gd")
const Replay:=preload("res://tour/replay.gd")
const DT:=1./60.
const HOLD:=60

# Stay clear of the precision routes. The ordinary pilot handles these and
# all altitude changes. Start the drift with a short sideways input.
func clear_turn(r:Course) -> bool:
	if not r.touring:return true
	var marks:Array=r.route.spec.wind
	return not r.goals.in_zone and (r.distance<marks.front().x-300. or r.distance>marks.back().x+180.)

func ghost_matches(r:Course, track:Replay, stamp:float, pose:Transform3D) -> bool:
	var path := OS.get_cmdline_user_args()[0].path_join("drift_lap_test.rpl")
	var replay := Replay.new()
	if stamp<=0. or not track.save_track(path,r.record_key(),r.elapsed):return false
	if not replay.load_track(path,r.record_key(),r.elapsed,r.route.sections.size()):return false
	var sample := replay.at(stamp)
	return pose.origin.distance_to(sample.origin)<.01 and pose.basis.z.dot(sample.basis.z)>.999

func fly(game,id:String,tour:bool) -> int:
	game.touring=tour
	game.select_course(id)
	game.launch_run()
	var r:Course=game.race
	if r.save_enabled or r.route.id!=id or r.touring!=tour:return 0
	var side:=0
	var remaining:=0
	var next_drift:=80.
	var stamp:=0.
	var pose:=Transform3D.IDENTITY
	for tick in 9000:
		var stick:=r.pilot(tour)
		if not side and r.distance>=next_drift and r.distance<r.route.length-180. and clear_turn(r):
			side=-1 if stick.x<0 else 1
			remaining=HOLD
			next_drift=r.distance+960.
		if remaining>HOLD-4:stick.x=.42*side
		var boost:=tour and not side and r.pilot_boost()
		game.advance(DT,stick.limit_length(),boost,remaining>0)
		if stamp==0. and r.drift.burst>.2 and roundi(r.elapsed/DT)%3==0:
			stamp=r.elapsed
			pose=game.body.transform
		if remaining>0:remaining-=1
		else:side=0
		if r.finished or r.recoveries:break
	var mask:=r.goals.mask(r)
	if not r.finished or r.index!=r.route.gates.size() or r.recoveries or r.drift.max_charges<1 or mask!=(7 if tour else 0):
		printerr("FAIL ",id," tour=",tour," gates=",r.index,"/",r.route.gates.size()," rec=",r.recoveries,
			" max=",r.drift.max_charges," mask=",mask," seconds=",r.elapsed)
		return 0
	if not ghost_matches(r,game.pace.current,stamp,pose):
		printerr("FAIL drift exit ghost ",id," tour=",tour)
		return 0
	return r.drift.max_charges

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	if DisplayServer.get_name()!="headless" or AudioServer.get_driver_name()!="Dummy":
		printerr("FAIL muted headless process required")
		quit(1)
		return
	var ids:=Catalog.ids()
	var game=preload("res://main.tscn").instantiate()
	game.free_laps=1
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	var passed:=0
	var total:=0
	for id in ids:
		game.body.equip(game.body.MODELS.keys()[ids.find(id)%game.body.MODELS.size()],0)
		var free_count:=fly(game,id,false)
		var tour_count:=fly(game,id,true)
		print(id," max charge free/tour ",free_count,"/",tour_count)
		total+=free_count+tour_count
		if free_count and tour_count:passed+=1
	var stars:int=game.profile.total()
	game.free()
	if passed!=ids.size() or passed<12 or stars!=3*ids.size():
		quit(1)
		return
	print("PASS ",passed," free + ",passed," tour laps, ",total," max charge drifts, ghost round trips, all gates, 0 recoveries, ",stars," stars")
	quit()
