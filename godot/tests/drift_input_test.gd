extends SceneTree

# Only Godot's local input queue and scene callbacks. Fly to the same real
# bend before each attempt so a lost control cannot look like a good release.
const DT:=1./60.
const DEVICE:=79
const HOLD:=24
var game
var failures:=0
var checks:=0
var side:=0

func _initialize() -> void:
	run.call_deferred()

func expect(ok:bool,why:String) -> void:
	if not ok:
		failures+=1
		printerr("FAIL ",why)

func tick(frames:int) -> void:
	for i in frames:game._physics_process(DT)

func key(code:Key,down:bool) -> void:
	var e:=InputEventKey.new()
	e.keycode=code
	e.physical_keycode=code
	e.pressed=down
	Input.parse_input_event(e)
	Input.flush_buffered_events()
	# The headless display can update polling without routing a viewport key.
	if down and game.pad.active:game._unhandled_key_input(e)

func axis(id:JoyAxis,value:float) -> void:
	var e:=InputEventJoypadMotion.new()
	e.device=DEVICE
	e.axis=id
	e.axis_value=value
	game._input(e)

func finger(id:int,point:Vector2,down:bool,cancelled:=false) -> void:
	var e:=InputEventScreenTouch.new()
	e.index=id
	e.position=game.touch.screen(point)
	e.pressed=down
	e.canceled=cancelled
	game._input(e)

func approach() -> bool:
	game.launch_run()
	var r=game.race
	for i in 2200:
		game.advance(DT,r.pilot(),false)
		if r.recoveries or not r.running:break
		if r.countdown==0. and r.drift.bend and r.speed>=42.:
			side=r.drift.bend
			expect(r.drift.count==0 and r.drift.burst==0.,"new attempt")
			return true
	expect(false,"pilot failed to reach forest bend")
	return false

func charge(label:String,frames:=HOLD) -> void:
	tick(frames)
	var r=game.race
	expect(r.braking and not r.recoveries,label+" brake delivery")
	if frames==HOLD and label!="wrong way":
		expect(r.drift.side==side and r.drift.held>=.35,label+" armed before release")

func release_check(label:String,success:bool) -> void:
	tick(2)
	var r=game.race
	var d=r.drift
	expect(r.running and not r.paused and not r.recoveries and not r.braking,label+" in flight")
	expect(d.side==0 and d.count==int(success),label+" release count")
	if success:
		expect(d.perfects==1 and d.burst>0. and r.boosting and is_equal_approx(r.charge,1.),label+" free boost")
	else:
		expect(d.perfects==0 and d.burst==0. and not r.boosting,label+" no reward")
	checks+=1

func keyboard(label:String,frames:=HOLD) -> void:
	if not approach():return
	var direction:= -side if label=="wrong way" else side
	var steer:=KEY_D if direction>0 else KEY_A
	key(steer,true)
	key(KEY_SHIFT,true)
	charge(label,frames)
	if label=="focus loss":
		game._notification(Node.NOTIFICATION_APPLICATION_FOCUS_OUT)
		expect(game.race.paused,"focus loss pauses")
	key(KEY_SHIFT,false)
	if label=="focus loss":game.command(KEY_ESCAPE)
	release_check(label,label=="keyboard")
	key(steer,false)

func controller(label:String) -> void:
	if not approach():return
	axis(JOY_AXIS_LEFT_X,side)
	axis(JOY_AXIS_TRIGGER_LEFT,.9)
	charge(label)
	var steer:=KEY_D if side>0 else KEY_A
	match label:
		"pad":axis(JOY_AXIS_TRIGGER_LEFT,0.)
		"disconnect":
			game.pad_changed(DEVICE,false)
			expect(game.race.paused and not game.pad.active,"disconnect pauses")
			game.command(KEY_ESCAPE)
		"keyboard switch":
			key(steer,true)
			expect(not game.pad.active,"hand off steering")
	release_check(label,label=="pad")
	if label=="keyboard switch":key(steer,false)
	if game.pad.active:axis(JOY_AXIS_LEFT_X,0.)

func mobile(mode:String) -> void:
	if not approach():return
	var cancelled := mode == "cancel"
	var label:="touch "+mode
	var t=game.touch
	t.fit(game,Vector2(844,390),Vector2(844,390),Rect2(47,0,750,369))
	var brake_box:Rect2=t.boxes[KEY_SHIFT]
	var pedal:Vector2=brake_box.get_center()
	var gas:Vector2=t.boxes[KEY_SPACE].get_center()
	finger(1,t.center,true)
	var drag:=InputEventScreenDrag.new()
	drag.index=1
	drag.position=t.screen(t.center+Vector2(side*t.REACH,0.))
	game._input(drag)
	if mode in ["overlap","cancel boost"]:
		finger(3,gas,true)
	finger(2,pedal,true)
	if mode == "wobble":
		tick(8)
		var wobble:=InputEventScreenDrag.new()
		wobble.index=2
		wobble.position=t.screen(Vector2(brake_box.position.x-10.,pedal.y))
		game._input(wobble)
		charge(label,HOLD-8)
	else:
		charge(label)
	if mode == "cancel boost":
		finger(3,gas,false,true)
		expect(t.brake and not t.boost,"boost cancellation leaves the brake held")
	finger(2,pedal,false,cancelled)
	release_check(label,not cancelled)
	if mode == "overlap":
		finger(3,gas,false)
	finger(1,t.center,false)

func run() -> void:
	if DisplayServer.get_name()!="headless" or AudioServer.get_driver_name()!="Dummy":
		printerr("FAIL muted headless process required")
		quit(1)
		return
	for phone in [false,true]:
		game=preload("res://main.tscn").instantiate()
		game.initial_course="forest"
		game.phone=phone
		game.free_laps=1
		root.add_child(game)
		game.set_physics_process(false)
		game.set_process(false)
		if game.race.save_enabled or "drift" not in game.race:
			printerr("FAIL expected isolated race with air drift")
			game.free()
			quit(1)
			return
		if phone:
			mobile("clean")
			mobile("cancel")
			mobile("wobble")
			mobile("overlap")
			mobile("cancel boost")
		else:
			keyboard("keyboard")
			keyboard("tap",3)
			keyboard("late",45)
			keyboard("wrong way")
			keyboard("focus loss")
			controller("pad")
			controller("disconnect")
			controller("keyboard switch")
		game.free()
	expect(checks==13,"all attempts completed")
	if not failures:print("PASS forest air drift, 3 controls, timing misses, touch wobble/overlap and input cancellation")
	quit(int(failures>0))
