extends SceneTree

const Profile = preload("res://tour/profile.gd")
const Pace = preload("res://tour/pace.gd")
const Course = preload("res://course.gd")

var bad:=0

func expect(result:bool, reason:String) -> void:
	if not result:
		printerr("FAIL ",reason)
		bad+=1

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var folder:=OS.get_cmdline_user_args()[0].path_join("repair-%s"%Time.get_ticks_usec()+"-%s"%OS.get_process_id())
	assert(DirAccess.make_dir_recursive_absolute(folder)==OK)
	var path:=folder.path_join("tour.cfg")
	var f:=FileAccess.open(path,FileAccess.WRITE)
	assert(f.store_string("[to\neldorado=7\nlava=3\nfrost=broken\nfjord=5\nguardian=\"storm-white-tiger\"\nghost_enabled=false\n"))
	f.close()
	var book:=Profile.new(path)
	expect(book.load_profile() and book.opened()==2 and book.total()==7,"damaged heading must not hide the fields")
	expect(book.guardian=="storm-white-tiger" and not book.ghost_enabled,"recover controls and hero")
	expect(book.save_profile(),"could not heal damaged header")
	var other:=Profile.new(path)
	expect(other.load_profile() and other.stars("fjord")==5,"resaving lost later stars")
	book.settle("frost",3)
	expect(book.save_profile(),"first writer")
	other.settle("frost",5)
	expect(other.save_profile(),"second writer")
	var fresh:=Profile.new(path)
	expect(fresh.load_profile() and fresh.stars("frost")==7 and fresh.total()==10,"two open sessions lost one award")
	var pb:=Course.new("whale")
	pb.save_enabled=true
	pb.records_path=folder.path_join("laps.cfg")
	pb.laps=1
	pb.elapsed=80.+46./60.
	pb.records(true)
	expect(pb.record,"first score")
	pb.reset()
	pb.elapsed=80.+46./60.
	pb.records(true)
	expect(not pb.record,"tie after decimal round trip")
	pb.elapsed-=1./60.
	pb.records(true)
	expect(pb.record,"one tick improvement")
	# A missing directory reliably rejects writes, even as administrator.
	var missing:=folder.path_join("missing")
	var game=preload("res://main.tscn").instantiate()
	game.initial_course="whale"
	game.profile=Profile.new(missing.path_join("tour.cfg"))
	root.add_child(game)
	game.set_physics_process(false)
	game.race.save_enabled=true
	game.dressing=true
	game.dress_input(KEY_ENTER)
	expect(not game.saved,"dressing I/O failure hidden")
	game.profile=Profile.new(folder.path_join("working.cfg"))
	game.dressing=true
	game.dress_input(KEY_ENTER)
	expect(game.saved,"profile retry")
	for test in 2:
		var r=game.race
		r.laps=1
		r.records_path=(missing if test==0 else folder).path_join("free.cfg")
		game.pace=Pace.new(missing)
		r.reset()
		game.launch_run()
		for tick in 6200:
			game.advance(1./60.,r.pilot(),false)
			if tick%500==0:await process_frame
			if r.finished:break
		expect(r.finished and not r.recoveries,"test flight")
		expect(not game.saved,"I/O warning missing for "+("best time" if test==0 else "ghost"))
		expect(r.record==(test==1),"preserve successful time independently")
		game.dressing=true
		game.dress_input(KEY_ENTER)
		expect(not game.saved,"successful unrelated write hid a race failure")
	game.free()
	if not bad:print("PASS salvage, concurrent progress, ties, gear, best-time and ghost failures")
	quit(1 if bad else 0)
