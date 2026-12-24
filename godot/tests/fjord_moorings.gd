extends SceneTree
func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var c = preload("res://course.gd").new("fjord")
	var coast = load(c.route.world_path).new()
	coast.route=c.route
	root.add_child(coast)
	var ok := true
	for boat:Vector4 in coast.hulls:
		var worst := -300.
		for i in range(-45,46,2):
			for j in [-1.,0.,1.]:
				var p := Vector3(boat.x,0,boat.y)+Vector3(j*8.*sqrt(1.-pow(i/46.,2.)),0,i).rotated(Vector3.UP,boat.z)*boat.w
				worst=maxf(worst,coast.ground.at(p.x,p.z))
		if worst>0.:
			ok=false
			print("OBSTRUCTION ",boat," shore height ",worst)
	for dock:Vector4 in coast.cliffs.slice(coast.quay_start):
		var y:float=coast.ground.at(dock.x,dock.y)
		if y>5.:
			print("OBSTRUCTION ",dock," deck height ",y)
			ok = false
	var base:Vector3 = c.route.point(2260.)
	for spot:Vector3 in [Vector3(0,132,0),Vector3(85,66,0),Vector3(-85,66,0)]:
		if not coast.blocked(coast.crossing*spot):
			print("NO BRIDGE ",spot)
			ok = false
	if coast.blocked(base) or (coast.crossing.origin*Vector3(1,0,1)).distance_to(base*Vector3(1,0,1))>1.:
		print("OBSTRUCTION at bridge")
		ok=false
	if ok:print("PASS fjord vessels ",coast.hulls.size()," floating and dock centers clear")
	else:printerr("FAILED stranded ships")
	coast.free()
	quit(0 if ok else 1)
