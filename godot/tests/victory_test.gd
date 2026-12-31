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
	var count := Profile.IDS.size()
	var finishes:=Profile.new()
	for id in Profile.IDS:assert(finishes.settle(id,Profile.FINISH)==Profile.FINISH)
	assert(finishes.total()==count and scene.complete(finishes))
	# Gear at thirty stars must not trigger the new ending.
	for i in count-1:
		assert(p.settle(Profile.IDS[i],7)==7)
		assert(not scene.complete(p) and not scene.can_replay(p))
		assert(not scene.begin(p,false))
		assert(not scene.visible and scene.get_child_count()==0)
	assert(p.settle(Profile.IDS[-1],1)==1)
	assert(scene.complete(p) and scene.can_replay(p))
	p.gear=3
	assert("azure-dragon" in Profile.GUARDIANS)
	for id:String in Profile.GUARDIANS:
		p.guardian=id
		assert(scene.begin(p,false))
		assert(scene.course_count==count and scene.collected(p)==count*3-2)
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
		var stop:float=scene.duration()
		assert(stop>=.83+float(count)/1.34)
		assert(scene.step(stop-scene.seconds-.01,false))
		assert(not scene.step(.02,false))
		assert(not scene.visible and scene.get_child_count()==0 and scene.photos.is_empty())
		await process_frame
	assert(p.settle(Profile.IDS[-1],7)==6)
	p.gear=7
	assert(scene.begin(p,true))
	var landing:Vector3=scene.cast[0].position
	scene.step(2.,true)
	assert(landing==scene.cast[0].position)
	assert(scene.cast[1].gear==7)
	scene.close()
	scene.close()
	assert(not scene.visible and scene.get_child_count()==0 and p.total()==count*3)
	# Old saves keep their earned ten-card replay without skipping the expansion.
	var path := OS.get_cmdline_user_args()[0].path_join("victory-%d.cfg"%OS.get_process_id())
	var old := ConfigFile.new()
	for i in 10:old.set_value("tour",Profile.IDS[i],1)
	assert(old.save(path)==OK)
	var legacy:=Profile.new(path)
	assert(legacy.load_profile() and scene.can_replay(legacy) and not scene.complete(legacy))
	assert(not scene.begin(legacy,false))
	assert(legacy.save_profile())
	legacy=Profile.new(path)
	assert(legacy.load_profile() and scene.begin(legacy,false,true))
	assert(scene.course_count==10 and scene.photos.size()==10 and scene.collected(legacy)==10)
	assert(is_equal_approx(scene.duration(),9.6))
	scene.close()
	for i in range(10,count):
		assert(legacy.settle(Profile.IDS[i],7)==7)
		assert(scene.begin(legacy,false,true))
		assert(scene.course_count==(count if i==count-1 else 10))
		assert(scene.collected(legacy)==(legacy.total() if i==count-1 else 10))
		scene.close()
	# A truncated new save may lose the final course lines. Its explicit
	# eligibility flag still distinguishes it from an original clear.
	old.set_value("tour","legacy_ending",false)
	assert(old.save(path)==OK and legacy.load_profile() and not scene.can_replay(legacy))
	old.erase_section_key("tour","legacy_ending")
	old.set_value("tour","whale",0)
	assert(old.save(path)==OK)
	assert(legacy.load_profile() and not scene.can_replay(legacy))
	assert(legacy.settle("whale",1)==1 and not scene.begin(legacy,false,true))
	assert(legacy.save_profile() and legacy.load_profile() and not scene.can_replay(legacy))
	scene.free()
	await process_frame
	print("PASS ",count," finish marks, legacy replay, 3 flight leaders, reduced motion, rewards, skip and auto-dismissal")
	quit()
