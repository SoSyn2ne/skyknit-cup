extends SceneTree

# Run real controls, collisions, animation, gate acceptance and timing. The
# discrete controller holds simulated directions for six physics ticks.
const Game = preload("res://main.tscn")
const DT := 1./60.
var game
var reference := PackedVector3Array()
var reference_time := 0.
var failed := false
var rows := []
var id:String

func _initialize() -> void:
	run.call_deferred()

func key(code:Key) -> void:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	game._unhandled_key_input(e)

func check(ok:bool, message:String) -> void:
	if not ok:
		printerr("FAILED ",id," ",message)
		failed = true

# Headless engine queue only. This never sends a system key, moves focus or
# activates a desktop. Exact transitions are repeated through the input polling
# used by normal play, including diagonal holds and neutral intervals.
var held := Vector2.ZERO
func arrows(direction:Vector2) -> void:
	if direction==held:return
	for pair in [[KEY_UP,Vector2(0,1)],[KEY_DOWN,Vector2(0,-1)],[KEY_LEFT,Vector2.LEFT],[KEY_RIGHT,Vector2.RIGHT]]:
		var axis:Vector2=pair[1]
		var down:=direction.dot(axis)>0.
		if down==(held.dot(axis)>0.):continue
		var event:=InputEventKey.new()
		event.keycode=pair[0]
		event.physical_keycode=event.keycode
		event.pressed=down
		Input.parse_input_event(event)
	Input.flush_buffered_events()
	held=direction
	var readback:=Vector2(game.axis(KEY_D,KEY_RIGHT,KEY_A,KEY_LEFT),game.axis(KEY_W,KEY_UP,KEY_S,KEY_DOWN))
	check(readback==direction,"direction events")

func run() -> void:
	if DisplayServer.get_name()!="headless" or AudioServer.get_driver_name()!="Dummy":
		printerr("FAILED a headless, muted process is required")
		quit(1)
		return
	var args := OS.get_cmdline_user_args()
	id = args[1]
	game = Game.instantiate()
	game.initial_course = id
	root.add_child(game)
	game.set_physics_process(false)
	var r = game.race
	check(not r.save_enabled and r.route.id==id,"isolated load")
	check(game.music.stream!=null and game.music.stream.loop,"course audio")
	for k in game.Profile.GUARDIANS.size():
		if k>0:
			key(KEY_C)
			key(KEY_RIGHT)
			key(KEY_ENTER)
			key(KEY_V)
		if k==0: key(KEY_TAB)
		check(game.body.id == game.Profile.GUARDIANS[k],"guardian selection")
		await trial("same",false,k)
		if failed: break
	if not failed:
		key(KEY_TAB)
		await trial("three",false)
	if not failed:
		key(KEY_TAB)
		await trial("keyboard",false)
	if not failed:
		for previous in game.Profile.IDS:
			if previous==id: break
			game.profile.settle(previous,1)
		key(KEY_T)
		check(game.race.route.id==id and game.race.touring,"open station")
		await trial("tour",true)
		check(game.awarded==7,"three stars")
	if not failed:
		key(KEY_R)
		var free = game.race
		for frame in 8000:
			free.step(DT,Vector2.ZERO,false)
			if free.recoveries or free.finished: break
		check(not free.finished and free.recoveries>0,"must require steering")
		print("PASS steering required ",id," neutral fails at ",free.index)
	var f := FileAccess.open(args[0].path_join("flight-"+id+".json"),FileAccess.WRITE)
	f.store_string(JSON.stringify(rows,"  "))
	f.close()
	game.music.stop()
	game.music.stream = null
	game.queue_free()
	await create_timer(.48).timeout
	if not failed: print("PASS ",id," ",rows.size()," full gameplay runs")
	quit(1 if failed else 0)

func trial(mode:String, expert:bool, avatar:=0) -> void:
	key(KEY_ENTER)
	var r = game.race
	var digital := mode=="keyboard"
	var carry := Vector2.ZERO
	var stick := Vector2.ZERO
	var pulses := 0
	var peak := 0.
	var max_error := 0.
	var points := 0
	var earned := 0
	var expected_laps := 3 if mode=="three" else 1
	check(r.laps==expected_laps,"laps %d"%r.laps)
	for tick in 23000:
		var aim:Vector2 = r.pilot(expert)
		if digital:
			if tick%6==0:
				carry += aim
				stick = carry.round().clamp(-Vector2.ONE,Vector2.ONE)
				carry -= stick
				if stick != Vector2.ZERO: pulses+=1
		else:
			stick = aim
		var prev:Vector3 = r.pos
		var last:int = r.index
		var paid:bool = r.goals.paid
		var throttle:bool = expert and r.pilot_boost()
		if digital:
			arrows(stick)
			game._physics_process(DT)
		else:
			game.advance(DT,stick,throttle)
		if not paid and r.goals.paid: earned+=1
		if last!=r.index: points+=1
		peak = maxf(peak,r.speed)
		max_error = maxf(max_error,r.pos.distance_to(r.route.point(r.distance)))
		if r.recoveries:
			check(false,"%s recovery before gate %d, %s  t %.3f"%[mode,last+1,prev,r.elapsed])
			break
		if absf(game.camera.rotation.z)>.0001 or game.camera.fov!=58.:
			check(false,"camera at %d"%tick)
			break
		if mode=="same":
			if avatar == 0: reference.append(r.pos)
			elif tick>=reference.size() or reference[tick]!=r.pos:
				check(false,"different guardian flight %d"%tick)
				break
		if tick%520==0: await process_frame
		if r.finished: break
	if digital:arrows(Vector2.ZERO)
	check(r.finished and points==r.route.gates.size()*expected_laps,"accepted gates "+mode)
	check(game.pace.current.splits.size()==r.route.sections.size()*expected_laps,"all splits "+mode)
	if mode=="same":
		if not avatar: reference_time = r.elapsed
		else: check(r.elapsed==reference_time,"guardian time")
	if digital: check(pulses>20,"discrete steering")
	if expert: check(r.goals.mask(r)==7 and earned==1 and r.goals.paid,"skill, target and wind")
	else: check(r.goals.mask(r)==0 and not earned,"no tour reward in free mode")
	var row := {"id":id,"mode":mode,"avatar":game.body.id,"seconds":r.elapsed,"length":r.route.length,
		"laps":r.lap,"gates":points,"recoveries":r.recoveries,"pulses":pulses,"bits":r.goals.mask(r),
		"cuts":r.cuts,"wind":earned,"top":peak,"line_error":max_error,"splits":Array(game.pace.current.splits)}
	rows.append(row)
	print("MEASURE ",id," ",mode," ",game.body.id," ",r.elapsed," s, gates ",points," stars ",row.bits," pulses ",pulses)
