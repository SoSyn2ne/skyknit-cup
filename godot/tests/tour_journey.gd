extends SceneTree
# Execute two jobs with the same new run name to close the process at the
# halfway point and reload from disk. A separate flight covers the whole tour.
const Game := preload("res://main.tscn")
const Profile := preload("res://tour/profile.gd")
const Pace := preload("res://tour/pace.gd")
const Book := preload("res://tour/catalog.gd")
var game
var failed := false
var run_dir: String

func _initialize() -> void:
	run.call_deferred()

func key(code:Key) -> void:
	var event:=InputEventKey.new()
	event.keycode=code
	event.pressed=true
	game._unhandled_key_input(event)

func expect(ok:bool,reason:String) -> bool:
	if not ok:
		printerr("FAILED tour ",reason)
		failed=true
	return ok

func run() -> void:
	var args:=OS.get_cmdline_user_args()
	var stage:String = args[1]
	var tag:String = args[2]
	if tag.validate_filename()!=tag or not tag.is_valid_identifier() or stage not in ["first","resume","verify","continuous","midpoint"]:
		printerr("FAILED invalid check")
		quit(1)
		return
	run_dir=args[0].path_join("journey-"+tag)
	var courses := Book.ids().size()
	var midpoint := floori(courses*.5)
	var count := midpoint if stage in ["first","midpoint"] else courses
	var completed := midpoint if stage in ["resume","midpoint"] else (courses if stage=="verify" else 0)
	if not completed:
		expect(not DirAccess.dir_exists_absolute(run_dir),"use fresh profile directory")
		if not failed:expect(DirAccess.make_dir_recursive_absolute(run_dir)==OK,"create profile")
	if failed:
		quit(1)
		return
	expect(Book.ids()==Profile.IDS,"ordered catalog")
	game=Game.instantiate()
	game.initial_course="eldorado"
	game.profile=Profile.new(run_dir.path_join("profile.cfg"))
	expect(game.profile.load_profile()==(completed>0),"read campaign")
	game.records_directory=run_dir
	game.pace=Pace.new(run_dir)
	root.add_child(game)
	game.set_physics_process(false)
	expect(not game.race.save_enabled,"private saves only")
	game.race.save_enabled=true
	key(KEY_T)
	expect(game.profile.total()==3*completed and game.profile.opened()==mini(completed,courses-1),"resume stars")
	expect(game.race.touring and game.race.route.id==Profile.IDS[mini(completed,courses-1)],"next location")
	expect(game.body.gear==game.profile.unlocked_gear(),"worn cosmetics")
	key(KEY_J)
	if stage=="verify":
		expect(game.victory.visible and game.victory.photos.size()==courses,"replay full album after reopening")
		for photo in game.victory.photos:
			expect(photo.get_size()==Vector2(480,270),"postcard image")
		key(KEY_ESCAPE)
		expect(not game.victory.visible and game.body.visible and not game.race.running,"close album")
	else:
		expect(not game.victory.visible,"album gated on finishes")
	if stage in ["midpoint","verify"]:
		for i in count:
			var course:String=Profile.IDS[i]
			game.select_course(course)
			expect(game.profile.stars(course)==7 and game.pace.available(),"missing ghost "+course)
			expect(game.race.best>0. and game.race.best<=Book.BOOK[course].target,"best "+course)
			print("STATS reloaded ",course," ",game.race.best," gear ",game.body.gear)
			if failed: break
			await process_frame
	else:
		for i in range(completed,count):
			if failed:break
			var course:String=Profile.IDS[i]
			if not expect(game.race.route.id==course and not game.race.running and game.race.laps==1 and game.touring,"arrival "+course):break
			if i>completed:
				key(KEY_C)
				key(KEY_RIGHT)
				key(KEY_ENTER)
			key(KEY_ENTER)
			await race(i)
			if failed:break
			if i==courses-1:
				expect(game.victory.visible and game.victory.cast.size()==3,"all three in finale")
				expect(game.victory.photos.size()==courses,"every region in finale")
				expect(game.victory.cast[1].id==game.profile.guardian,"selected guardian in centre")
				var result_time:float=game.race.elapsed
				for step in 140:game.advance(1./60.,Vector2.ZERO,false)
				key(KEY_ENTER)
				expect(not game.victory.visible and game.race.finished and game.race.elapsed==result_time,"pass to results")
			else:
				expect(not game.victory.visible,"no early finale")
				expect(not game.victory.can_replay(game.profile),"no early replay")
			if game.new_gear:
				var flag:int=game.new_gear
				key(KEY_C)
				if flag==1:key(KEY_1)
				elif flag==2:key(KEY_2)
				elif flag==4:key(KEY_3)
				key(KEY_ENTER)
			expect(game.profile.gear==game.profile.unlocked_gear(),"gear after "+course)
			if i<count-1:key(KEY_ENTER)
			await process_frame
	var total:int=game.profile.total()
	expect(total==3*count,"final score")
	game.music.stop()
	game.music.stream=null
	game.queue_free()
	await create_timer(.37).timeout
	if not failed:print("PASS journey ",stage," ",total," stars using actual controls")
	quit(1 if failed else 0)

func race(i:int) -> void:
	var r=game.race
	var award_count:=0
	var old:int=game.profile.total()
	var before:int=game.profile.unlocked_gear()
	for tick in 9400:
		var was_paid:bool=r.goals.paid
		var boost:bool=r.pilot_boost()
		game.advance(1./60.,r.pilot(true),boost)
		if r.goals.paid and not was_paid:award_count+=1
		if r.finished:break
		if tick%480==0:
			expect(game.profile.total()==old,"no early stars")
			await process_frame
	var course:String=Profile.IDS[i]
	expect(r.route.id==course and r.finished and not r.recoveries and r.index==r.route.gates.size(),"valid lap "+course)
	expect(game.saved and game.awarded==7 and r.record and award_count==1,"awards "+course)
	expect(game.profile.total()==3*(i+1) and game.new_gear==(game.profile.unlocked_gear() & ~before),"star count "+course)
	expect(game.pace.current.splits.size()==r.route.sections.size(),"splits "+course)
	print("TOUR ",course," ",game.body.id," ",r.elapsed," s, ",r.index," gates, ",game.profile.total()," stars, new gear ",game.new_gear)
