extends SceneTree

const Course := preload("res://course.gd")
const Catalog := preload("res://tour/catalog.gd")
var failed := false

func check(ok:bool,what:String) -> void:
	if ok:return
	failed=true
	printerr("FAILED clockwork ",what)

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	if not Catalog.BOOK.has("clockwork"):
		printerr("FAILED missing clockwork course")
		quit(1)
		return
	var r:=Course.new("clockwork")
	r.laps=1
	r.touring=true
	for mode in ["centre","late","on_time","interrupted"]:
		r.reset()
		r.start()
		var awards:=0
		var first:=-1.
		var span:=-1.
		for tick in 8500:
			var paid:=r.goals.paid
			r.step(1./60.,r.pilot(mode!="centre"),mode!="late" and r.pilot_boost())
			if r.goals.chain==1 and first<0.:
				first=r.elapsed
				if mode=="interrupted":r.goals.interrupt()
			if not paid and r.goals.paid:
				span=r.elapsed-first
				awards+=1
			if r.finished or r.recoveries:break
		print(mode,"  ",span,"s between chimes, ",r.elapsed,"s lap, stars ", r.goals.mask(r))
		check(r.finished and r.recoveries==0,"finish "+mode)
		check(r.goals.skill==(mode=="on_time"),"timed star "+mode)
		check(awards==int(mode in ["late","on_time"]),"single recharge "+mode)
		if mode=="on_time":check(r.goals.mask(r)==7,"three stars")
		if mode=="late":check(r.goals.failed,"timeout")
		if mode=="interrupted":check(r.goals.failed,"interruption")
	await skyline()
	if not failed:print("PASS clockwork chimes, recharge, timing and moving clearances")
	quit(int(failed))

func skyline() -> void:
	var game=preload("res://main.tscn").instantiate()
	game.initial_course="clockwork"
	root.add_child(game)
	game.set_physics_process(false)
	game.free_laps=1
	game.touring=true
	game.select_course("clockwork")
	game.launch_run()
	var world=game.world
	var r=game.race
	# Cover the full idle sway, including the gondola below the balloon. The
	# static mesh check sees a moving asset only at its final transform.
	var volumes:Array[AABB]=[]
	for i in world.ships.size():
		var ship:Node3D=world.ships[i]
		var transform:=Transform3D(Basis(Vector3.UP,ship.rotation.y).scaled(ship.scale),world.berths[i])
		var local:=AABB(Vector3(-12.,-22.,-33.1),Vector3(24.,33.,66.2))
		volumes.append((transform*local).grow(5.))
	for stone in [Vector3(79,161,-268),Vector3(0,272,-268),Vector3(478,269,-28),Vector3(-223,137,-615)]:
		check(world.blocked(stone),"solid landmark %s"%stone)
	var samples:=0
	for tick in 7900:
		game.advance(1./60.,r.pilot(true),r.pilot_boost())
		var eye:Vector3=game.camera.position
		var body:Vector3=game.body.position
		for i in volumes.size():
			if volumes[i].grow(3.).intersects_segment(eye,body)!=null:
				check(false,"airship %d crosses the view at %dm"%[i,r.distance])
				break
		if failed:break
		if tick%60==0:
			for i in range(1,world.train.size()):
				var before:Node3D=world.train[i-1]
				var car:Node3D=world.train[i]
				var joint:=before.transform*Vector3(-13.2,2.45,0.)
				check(joint.distance_to(car.transform*Vector3(13.2,2.45,0.))<.05,"couplers")
			await process_frame
		samples+=1
		if r.finished:break
	check(r.finished and not r.recoveries,"moving course finish")
	print("CHECK camera and train ",samples," samples")
	game.free()
	await process_frame
