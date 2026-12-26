extends SceneTree

const Profile = preload("res://tour/profile.gd")

func _initialize() -> void:
	var root_dir := OS.get_cmdline_user_args()[0]
	var path := root_dir.path_join("tour-profile-%d.cfg" % OS.get_process_id())
	var book := Profile.new(path)
	assert(not book.load_profile() and not FileAccess.file_exists(path))
	assert(book.guardian == "sunrise-dragon" and book.ghost_enabled)
	assert(book.opened() == 0 and book.total() == 0 and not book.unlocked_gear())
	for bad in [-1, 0, 2, 4, 6, 8, 9]:
		assert(book.settle("eldorado",bad) == 0)
	assert(book.settle("unknown",7) == 0 and book.stars("unknown") == 0)
	assert(book.settle("lava",7) == 0 and book.total() == 0)
	assert(book.settle("eldorado",3) == 3 and book.opened() == 1)
	assert(book.settle("eldorado",5) == 4 and book.stars("eldorado") == 7)
	assert(book.settle("eldorado",7) == 0 and book.total() == 3)
	assert(not FileAccess.file_exists(path))
	print("PASS only completed, unlocked courses award distinct stars")

	for i in range(1,10):
		var id: String = Profile.IDS[i]
		for mask in [1,3,7]:
			var previous := book.total()
			assert(book.settle(id,mask) != 0)
			assert(book.total() == previous+1)
			assert(book.unlocked_gear() == (1 << floori(book.total()/10.))-1)
		assert(book.opened() == mini(i+1,9))
		if i == 4:
			book.guardian = "ember-phoenix"
			book.gear = 1
			book.ghost_enabled = false
			assert(book.save_profile())
			book = Profile.new(path)
			assert(book.load_profile() and book.opened() == 5 and book.total() == 15)
			assert(book.guardian == "ember-phoenix" and book.gear == 1 and not book.ghost_enabled)
			assert(book.settle("lava",1) == 0 and book.opened() == 5)
	book.gear = 7
	book.guardian = "storm-white-tiger"
	assert(book.save_profile())
	var loaded := Profile.new(path)
	assert(loaded.load_profile() and loaded.total() == 30 and loaded.opened() == 9)
	assert(loaded.guardian == "storm-white-tiger" and loaded.gear == 7)
	# Future courses beyond 10 (40+ stars) must never overflow the 3-item gear bitmask.
	for k in 4: loaded._stars["bonus-future-%d"%k] = Profile.ALL
	assert(loaded.total() == 42 and loaded.unlocked_gear() == Profile.ALL)
	for k in 4: loaded._stars.erase("bonus-future-%d"%k)
	print("PASS 30 stars, gear thresholds, overflow cap, resume, replay and combined gear")

	var broken := ConfigFile.new()
	assert(broken.load(path) == OK)
	broken.set_value("tour","frost","bad")
	broken.set_value("tour","lantern",8)
	broken.set_value("tour","guardian","obsolete")
	broken.set_value("tour","ghost_enabled",12)
	assert(broken.save(path) == OK)
	assert(loaded.load_profile())
	assert(loaded.stars("frost") == 0 and loaded.stars("lantern") == 0)
	assert(loaded.opened() == 2 and loaded.total() == 24 and loaded.stars("whale") == 7)
	assert(loaded.guardian == "sunrise-dragon" and loaded.gear == 3 and loaded.ghost_enabled)
	assert(loaded.settle("frost",1) == 1 and loaded.opened() == 8)
	print("PASS corruption isolated by field, locked gear masked")
	assert(loaded.save_profile())
	var damaged := FileAccess.get_file_as_string(path).replace("frost=1","frost=[broken")
	var file := FileAccess.open(path,FileAccess.WRITE)
	assert(file.store_string(damaged))
	file.close()
	file = FileAccess.open(path+".tmp",FileAccess.WRITE)
	assert(file.store_string("[tour]\neldorado=0\n"))
	file.close()
	assert(loaded.load_profile())
	assert(loaded.stars("eldorado") == 7 and loaded.stars("frost") == 0)
	assert(loaded.stars("fjord") == 7 and loaded.stars("whale") == 7)
	assert(loaded.save_profile() and not FileAccess.file_exists(path+".tmp"))
	print("PASS malformed line and interrupted save preserve healthy entries")
	quit()
