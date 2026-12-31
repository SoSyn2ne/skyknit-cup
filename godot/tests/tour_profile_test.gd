extends SceneTree

const Profile = preload("res://tour/profile.gd")
const Catalog = preload("res://tour/catalog.gd")
const ORIGINAL := ["eldorado","lava","frost","fjord","forest","falls","dunes","meadow","lantern","whale"]

func _initialize() -> void:
	var root_dir := OS.get_cmdline_user_args()[0]
	var path := root_dir.path_join("tour-profile-%d.cfg" % OS.get_process_id())
	var count := Catalog.ids().size()
	assert(Profile.IDS == Catalog.ids() and Profile.IDS.slice(0,ORIGINAL.size()) == ORIGINAL)
	assert(Profile.IDS[ORIGINAL.size()] == "coral")
	assert(Profile.IDS.is_read_only())
	var maximum := count*3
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

	var rewards := {10:1,20:3,30:7}
	var unlocked := 0
	for i in range(1,count):
		var id: String = Profile.IDS[i]
		for mask in [1,3,7]:
			var previous := book.total()
			assert(book.settle(id,mask) != 0)
			assert(book.total() == previous+1)
			unlocked = rewards.get(book.total(),unlocked)
			assert(book.unlocked_gear() == unlocked)
		assert(book.opened() == mini(i+1,count-1))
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
	book.guardian = "azure-dragon"
	assert(book.save_profile())
	var loaded := Profile.new(path)
	assert(loaded.load_profile() and loaded.total() == maximum and loaded.opened() == count-1)
	assert(loaded.guardian == "azure-dragon" and loaded.gear == 7)
	# Future courses at 40+ stars must never overflow the 3-item gear bitmask.
	for k in 4: loaded._stars["bonus-future-%d"%k] = Profile.ALL
	assert(loaded.total() == maximum+12 and loaded.unlocked_gear() == Profile.ALL)
	for k in 4: loaded._stars.erase("bonus-future-%d"%k)
	print("PASS ",maximum," stars, gear thresholds, overflow cap, resume, replay and combined gear")

	var broken := ConfigFile.new()
	assert(broken.load(path) == OK)
	broken.set_value("tour","frost","bad")
	broken.set_value("tour","lantern",8)
	broken.set_value("tour","guardian","obsolete")
	broken.set_value("tour","ghost_enabled",12)
	assert(broken.save(path) == OK)
	assert(loaded.load_profile())
	assert(loaded.stars("frost") == 0 and loaded.stars("lantern") == 0)
	assert(loaded.opened() == 2 and loaded.total() == maximum-6 and loaded.stars("whale") == 7)
	assert(loaded.guardian == "sunrise-dragon" and loaded.gear == (7 if maximum-6>=30 else 3) and loaded.ghost_enabled)
	assert(loaded.settle("frost",1) == 1 and loaded.opened() == 8)
	print("PASS corruption isolated by field")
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
	var old := ConfigFile.new()
	for id in ORIGINAL:old.set_value("tour",id,7)
	old.set_value("tour","guardian","azure-dragon")
	old.set_value("tour","gear",7)
	old.set_value("tour","ghost_enabled",false)
	assert(old.save(path) == OK)
	var migrated := Profile.new(path)
	assert(migrated.load_profile() and migrated.total() == 30 and migrated.opened() == ORIGINAL.size())
	assert(migrated.guardian == "azure-dragon" and migrated.gear == 7 and not migrated.ghost_enabled)
	assert(migrated.stars("coral") == 0 and migrated.stars("clockwork") == 0)
	assert(migrated.settle("clockwork",7) == 0)
	for i in range(ORIGINAL.size(),count):
		assert(migrated.opened() == i and migrated.settle(Profile.IDS[i],7) == 7)
		assert(migrated.save_profile())
		migrated = Profile.new(path)
		assert(migrated.load_profile() and migrated.total() == (i+1)*3 and migrated.gear == 7)
		assert(migrated.guardian == "azure-dragon" and not migrated.ghost_enabled)
		for id in ORIGINAL:assert(migrated.stars(id) == 7)
	old.set_value("tour","whale",0)
	assert(old.save(path) == OK and migrated.load_profile())
	assert(migrated.opened() == 9 and migrated.total() == 27 and migrated.gear == 3)
	assert(not migrated.legacy_ending and migrated.settle("coral",7) == 0)
	print("PASS original 30 stars, cosmetics and ghost preference survive the expanded tour")
	quit()
