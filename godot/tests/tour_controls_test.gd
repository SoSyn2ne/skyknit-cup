extends SceneTree

const Game = preload("res://main.tscn")
const Profile = preload("res://tour/profile.gd")
const Pace = preload("res://tour/pace.gd")
var game
var test_root: String

func _initialize() -> void:
	run.call_deferred()

func key(code:Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	game._unhandled_key_input(e)

func mount() -> void:
	game = Game.instantiate()
	game.initial_course = "lava"
	game.profile = Profile.new(test_root.path_join("campaign.cfg"))
	game.profile.load_profile()
	game.pace = Pace.new(test_root)
	game.records_directory = test_root
	root.add_child(game)
	game.set_physics_process(false)
	assert(not game.race.save_enabled)
	game.race.save_enabled = true
	key(KEY_T)

func lap(skilled: bool) -> void:
	var r = game.race
	var visible := false
	for tick in 9000:
		var throttle: bool = skilled and r.countdown<.12 and (r.elapsed<4.5 or fmod(r.elapsed,6.)<2.9)
		game.advance(1./60.,r.pilot(skilled),throttle)
		if tick<186: assert(not game.ghost.visible,"tick=%d delta=%s" % [tick,game.ghost.position-r.pos])
		if game.ghost.visible: visible=true
		if tick==500 and game.pace.available():
			key(KEY_G)
			assert(not game.profile.ghost_enabled and not game.ghost.visible)
			key(KEY_G)
		if tick%500==0: await process_frame
		if r.finished: break
	assert(r.finished and not r.recoveries and not game.ghost.visible)
	assert(game.pace.available()==visible)
	print("PASS ",r.record_key()," ",r.elapsed," gained ",game.awarded," PB ",r.best," visible ",visible)

func run() -> void:
	var probe = Game.instantiate()
	if not probe.has_method("toggle_tour"):
		probe.free()
		printerr("FAILED no world tour controls")
		quit(1)
		return
	probe.free()
	test_root = OS.get_cmdline_user_args()[0].path_join("campaign-%d"%OS.get_process_id())
	DirAccess.make_dir_recursive_absolute(test_root)
	mount()
	assert(game.race.touring and game.race.laps==1 and game.race.route.id=="eldorado")
	key(KEY_RIGHT)
	key(KEY_TAB)
	assert(game.race.touring and game.race.laps==1 and game.race.route.id=="eldorado")
	key(KEY_ENTER)
	key(KEY_T)
	key(KEY_RIGHT)
	assert(game.race.touring and game.race.running and game.race.route.id=="eldorado")
	await lap(true)
	assert(game.profile.total()==3 and game.awarded==7 and not game.pace.available() and game.pace.sector==-1)
	for i in 10: game.advance(1./60.,Vector2.ZERO,false)
	assert(game.awarded==7)
	key(KEY_R)
	assert(game.race.running and game.pace.available())
	await lap(false)
	assert(game.profile.total()==3 and game.awarded==0 and game.pace.worst_sector >= 0)
	key(KEY_ENTER)
	assert(game.race.route.id=="lava" and game.race.touring and not game.race.running)
	key(KEY_ENTER)
	await lap(true)
	assert(game.profile.total()==6 and game.awarded==7)
	game.music.stop()
	game.queue_free()
	await create_timer(.38).timeout
	mount()
	assert(game.race.route.id=="frost" and game.profile.total()==6)
	key(KEY_LEFT)
	assert(game.race.route.id=="lava" and game.pace.available())
	key(KEY_T)
	assert(not game.race.touring and not game.pace.available() and game.race.laps==3)
	key(KEY_ENTER)
	key(KEY_ESCAPE)
	key(KEY_BACKSPACE)
	assert(not game.race.paused and not game.race.running)
	key(KEY_T)
	assert(game.race.route.id=="frost")
	game.queue_free()
	await create_timer(.48).timeout
	print("PASS campaign continue, previous best, ghost, stars and controls")
	quit()
