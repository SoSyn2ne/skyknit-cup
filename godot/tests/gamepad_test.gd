extends SceneTree

# Godot events stay inside this headless scene tree. No OS keys, real
# controller or desktop injection. Replay the entire campaign.
const DT:=1./60.
const Device:=79
var game
var failures:=0

func _initialize() -> void:
	run.call_deferred()

func expect(test:bool,why:String) -> void:
	if not test:
		printerr("FAIL ",why)
		failures+=1

func button(id:JoyButton,down:bool,device:=Device) -> void:
	var e:=InputEventJoypadButton.new()
	e.device=device
	e.button_index=id
	e.pressed=down
	e.pressure=float(down)
	game._input(e)

func tap(id:JoyButton) -> void:
	button(id,true)
	button(id,false)

func axis(id:JoyAxis,value:float,device:=Device) -> void:
	var e:=InputEventJoypadMotion.new()
	e.device=device
	e.axis=id
	e.axis_value=value
	game._input(e)

func fly(i:int) -> void:
	var r=game.race
	var id:String=game.Profile.IDS[i]
	expect(game.touring and r.route.id==id and r.laps==1 and not r.running,"arrival "+id)
	tap(JOY_BUTTON_A)
	var prior:=false
	var dead:float=game.pad.DEAD_ZONE
	for tick in 8600:
		var v:Vector2=r.pilot(true)
		if not v.is_zero_approx():v=v.normalized()*dead+v*(1.-dead)
		axis(JOY_AXIS_LEFT_X,v.x)
		axis(JOY_AXIS_LEFT_Y,-v.y)
		var down:bool=r.pilot_boost()
		if down!=prior:axis(JOY_AXIS_TRIGGER_RIGHT,float(down))
		prior=down
		game._physics_process(DT)
		if tick%500==0:await process_frame
		if r.finished or r.recoveries:break
	axis(JOY_AXIS_LEFT_X,0.)
	axis(JOY_AXIS_LEFT_Y,0.)
	axis(JOY_AXIS_TRIGGER_RIGHT,0.)
	expect(r.finished and not r.recoveries and r.goals.mask(r)==7 and game.profile.total()==3*(i+1),"flight "+id)
	print("PAD ",id," stars ",game.profile.total()," time ",r.elapsed," recoveries ",r.recoveries)

func run() -> void:
	game=preload("res://main.tscn").instantiate()
	game.initial_course="eldorado"
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	if not game.has_method("pad_changed"):
		printerr("FAIL controller missing")
		game.free()
		quit(1)
		return
	expect(not game.race.save_enabled,"isolated")
	axis(JOY_AXIS_LEFT_X,.059)
	expect(not game.pad.active,"stick drift")
	axis(JOY_AXIS_LEFT_X,.76)
	axis(JOY_AXIS_LEFT_X,.91)
	expect(game.race.route.id=="lava" and game.pad.active,"one flick")
	axis(JOY_AXIS_LEFT_X,0.)
	tap(JOY_BUTTON_DPAD_LEFT)
	tap(JOY_BUTTON_RIGHT_SHOULDER)
	expect(game.race.route.id=="eldorado" and game.race.laps==1,"course and laps")
	tap(JOY_BUTTON_X)
	tap(JOY_BUTTON_DPAD_RIGHT)
	tap(JOY_BUTTON_RIGHT_SHOULDER)
	expect(game.dressing and game.body.id=="ember-phoenix" and game.rear_view,"choose and turn")
	tap(JOY_BUTTON_B)
	expect(game.body.id=="sunrise-dragon" and not game.dressing,"cancel")
	tap(JOY_BUTTON_LEFT_SHOULDER)
	expect(not game.profile.ghost_enabled,"ghost switch")
	tap(JOY_BUTTON_START)
	axis(JOY_AXIS_TRIGGER_LEFT,.61)
	button(JOY_BUTTON_DPAD_UP,true)
	button(JOY_BUTTON_DPAD_RIGHT,true)
	expect(game.pad.stick().is_equal_approx(Vector2(1,1).normalized()) and game.pad.brake,"D-pad diagonal")
	button(JOY_BUTTON_DPAD_UP,false)
	button(JOY_BUTTON_DPAD_RIGHT,false)
	game.pad_changed(Device+1,false)
	expect(not game.race.paused,"ignore other disconnection")
	game.pad_changed(Device,false)
	expect(game.race.paused and not game.pad.brake and not game.pad.active,"pause on controller loss")
	tap(JOY_BUTTON_A)
	expect(game.race.running and not game.race.paused,"resume")
	tap(JOY_BUTTON_START)
	tap(JOY_BUTTON_RIGHT_SHOULDER)
	tap(JOY_BUTTON_LEFT_SHOULDER)
	expect(game.race.paused and game.hud.reduced_motion and game.music.volume_db< -60.,"pause options")
	tap(JOY_BUTTON_Y)
	expect(game.race.countdown>0. and not game.race.paused,"retry")
	tap(JOY_BUTTON_START)
	tap(JOY_BUTTON_B)
	expect(not game.race.running,"leave pause")
	tap(JOY_BUTTON_Y)
	var count:int=game.Profile.IDS.size()
	for i in count:
		tap(JOY_BUTTON_X)
		tap(JOY_BUTTON_DPAD_RIGHT)
		tap(JOY_BUTTON_A)
		await fly(i)
		if failures>0:break
		if i==count-1:
			expect(game.victory.visible and game.victory.photos.size()==count,"album")
			tap(JOY_BUTTON_A)
			tap(JOY_BUTTON_BACK)
			expect(game.victory.visible,"reopen")
			tap(JOY_BUTTON_B)
		else:expect(not game.victory.visible,"no early ending")
		if game.new_gear:
			tap(JOY_BUTTON_X)
			tap({1:JOY_BUTTON_X,2:JOY_BUTTON_Y,4:JOY_BUTTON_LEFT_SHOULDER}[game.new_gear])
			tap(JOY_BUTTON_A)
		expect(game.profile.gear==game.profile.unlocked_gear(),"gear at "+str(i))
		if i<count-1:tap(JOY_BUTTON_A)
	if not failures:
		tap(JOY_BUTTON_B)
		expect(not game.race.running and not game.race.finished and not game.victory.visible,"exit to select")
		var key:=InputEventKey.new()
		key.pressed=true
		key.keycode=KEY_G
		game._unhandled_key_input(key)
		expect(not game.pad.active and game.profile.ghost_enabled,"keyboard handoff")
		expect(game.profile.total()==count*3 and game.profile.gear==7,"rewards")
	game.music.stop()
	game.music.stream=null
	game.free()
	await create_timer(.37).timeout
	if not failures:print("PASS simulated pad, disconnect, ",count," courses, ",count*3," stars and 3 rewards")
	quit(int(failures>0))
