extends SceneTree

const Profile = preload("res://tour/profile.gd")
const Victory = "res://tour/victory.gd"

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	if not ResourceLoader.exists(Victory):
		printerr("FAILED there is no tour finale")
		quit(1)
		return
	var scene=load(Victory).new()
	root.add_child(scene)
	var p:=Profile.new()
	# Eligibility is based on finishing all ten courses, regardless of time stars.
	for i in 9:p.settle(Profile.IDS[i],7)
	assert(not scene.begin(p,false))
	assert(not scene.visible and scene.get_child_count()==0)
	p.settle(Profile.IDS[9],1)
	p.gear=3
	assert("azure-dragon" in Profile.GUARDIANS)
	for id:String in Profile.GUARDIANS:
		p.guardian=id
		assert(scene.begin(p,false))
		assert(scene.visible and scene.get_child_count()==3 and scene.cast[1].id==id)
		var names:={}
		for avatar in scene.cast:
			names[avatar.id]=true
			assert(avatar.gear==p.gear)
		assert(names.size()==3)
		scene.step(1.8,false)
		assert(scene.cast[0].position.x < -6. and scene.cast[2].position.x>6.)
		assert(scene.cast[1].position.z>scene.cast[0].position.z)
		assert(scene.cast[1].position.z>scene.cast[2].position.z)
		assert(scene.visible and scene.step(6.,false))
		assert(not scene.step(3.,false))
		assert(not scene.visible and scene.get_child_count()==0 and scene.photos.is_empty())
		await process_frame
	p.settle("whale",7)
	p.gear=7
	assert(scene.begin(p,true))
	var landing:Vector3=scene.cast[0].position
	scene.step(2.,true)
	assert(landing==scene.cast[0].position)
	assert(scene.cast[1].gear==7)
	scene.close()
	scene.close()
	assert(not scene.visible and scene.get_child_count()==0 and p.total()==30)
	scene.free()
	await process_frame
	print("PASS ten finish marks, 3 flight leaders, reduced motion, rewards, skip and auto-dismissal")
	quit()
