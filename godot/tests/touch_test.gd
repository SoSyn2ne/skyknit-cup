extends SceneTree

# Only local engine events. The flight controller receives the same touch
# indexes and canvas coordinates as it would on a phone.
const DT:=1./60.
var failures:=0
var game
var touch

func _initialize() -> void:
	run.call_deferred()

func expect(ok:bool,reason:String) -> void:
	if not ok:
		failures+=1
		printerr("FAIL ",reason)

func finger(id:int,p:Vector2,down:bool,cancelled:=false) -> void:
	var e:=InputEventScreenTouch.new()
	e.index=id
	e.position=touch.screen(p)
	e.pressed=down
	e.canceled=cancelled
	game._input(e)

func slide(id:int,p:Vector2) -> void:
	var e:=InputEventScreenDrag.new()
	e.index=id
	e.position=touch.screen(p)
	game._input(e)

func point(k:Key) -> Vector2:
	touch.refresh(game)
	if not touch.boxes.has(k):
		expect(false,"missing action "+str(k))
		return Vector2.ZERO
	return touch.boxes[k].get_center()

func tap(k:Key) -> void:
	var p:=point(k)
	finger(2,p,true)
	finger(2,p,false)

func measure(screen_size:Vector2,rect:Rect2,portrait:=false) -> void:
	touch.fit(game,screen_size*2.5,screen_size,rect)
	expect(touch.portrait==portrait and (touch.boxes.is_empty()==portrait),"orientation "+str(screen_size))
	for k in touch.boxes:
		var box:Rect2=touch.boxes[k]
		var physical:=Rect2(touch.screen(box.position)/2.5,box.size*touch.unit/2.5)
		expect(physical.size.x>=43.99 and physical.size.y>=43.99,"44px "+str(k)+" "+str(physical))
		expect(rect.grow(.1).encloses(physical),"inset "+str(k)+" "+str(physical))
		for m in touch.boxes:
			if m!=k:expect(not box.intersects(touch.boxes[m]),"collision "+str(k)+" and "+str(m))

func layouts() -> void:
	for d in [Vector2(1440,900),Vector2(1280,720),Vector2(568,320),Vector2(1024,768)]:
		measure(d,Rect2(Vector2.ZERO,d))
	measure(Vector2(844,390),Rect2(47,0,750,369))

func fly(index:int) -> void:
	var r=game.race
	var id:String=game.Profile.IDS[index]
	expect(id==r.route.id and r.touring and r.laps==1,"course order "+id)
	tap(KEY_ENTER)
	layouts()
	var throttle:=point(KEY_SPACE)
	var origin:Vector2=touch.center
	finger(7,origin,true)
	var held:=false
	for tick in 8800:
		var v:Vector2=r.pilot(true)
		if not v.is_zero_approx():v=v.normalized()*touch.DEAD_ZONE+v*(1.-touch.DEAD_ZONE)
		slide(7,origin+v*Vector2(1,-1)*touch.REACH)
		var down:bool=r.pilot_boost()
		if held!=down:finger(5,throttle,down)
		held=down
		game._physics_process(DT)
		if tick%510==0:await process_frame
		if r.finished or r.recoveries:break
	expect(touch.stick.is_zero_approx() and not touch.boost and not touch.brake,"fingers reset at finish")
	finger(7,origin,false)
	finger(5,throttle,false)
	expect(r.finished and r.goals.mask(r)==7 and r.recoveries==0 and game.profile.total()==(index+1)*3,"tour "+id)
	print("TOUCH ",id," stars ",game.profile.total()," time ",r.elapsed," recoveries ",r.recoveries)

func run() -> void:
	game=preload("res://main.tscn").instantiate()
	if not game.has_method("resize_phone"):
		printerr("FAIL mobile path missing")
		game.free()
		quit(1)
		return
	game.phone=true
	game.initial_course="eldorado"
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	touch=game.touch
	expect(not game.race.save_enabled,"private files only")
	measure(Vector2(390,844),Rect2(0,47,390,763),true)
	measure(Vector2(320,568),Rect2(0,0,320,568),true)
	layouts()
	var start:=point(KEY_ENTER)
	finger(1,start,true)
	finger(1,start,false,true)
	finger(1,start,true)
	finger(1,point(KEY_G),false)
	expect(not game.race.running and game.profile.ghost_enabled,"cancelled tap or drag off start")
	tap(KEY_RIGHT)
	tap(KEY_TAB)
	tap(KEY_G)
	expect(game.race.route.id=="lava" and game.race.laps==1 and not game.profile.ghost_enabled,"select, laps, ghost")
	tap(KEY_C)
	layouts()
	tap(KEY_RIGHT)
	tap(KEY_TAB)
	expect(game.dressing and game.rear_view and game.body.id=="ember-phoenix","pose")
	game._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	expect(not game.dressing and game.body.id=="sunrise-dragon","back cancels wardrobe")
	tap(KEY_ENTER)
	layouts()
	var origin:Vector2=touch.center
	var gas:=point(KEY_SPACE)
	var brake:=point(KEY_SHIFT)
	finger(1,origin,true)
	slide(1,origin+Vector2(60,-60))
	finger(7,gas,true)
	expect(touch.stick.is_equal_approx(Vector2(1,-1).normalized()*Vector2(1,-1)) and touch.boost,"steer plus throttle")
	finger(9,gas,false)
	expect(touch.boost,"unrelated release")
	slide(7,brake)
	expect(touch.brake and not touch.boost,"slide to brake")
	finger(7,brake,false,true)
	expect(not touch.brake and not touch.stick.is_zero_approx(),"cancel throttle only")
	finger(6,gas,true)
	game._notification(Node.NOTIFICATION_APPLICATION_PAUSED)
	expect(game.race.paused and not touch.boost and touch.stick.is_zero_approx(),"background pause")
	layouts()
	tap(KEY_M)
	tap(KEY_V)
	expect(game.music.volume_db< -60. and game.hud.reduced_motion,"pause settings")
	tap(KEY_ESCAPE)
	expect(not game.race.paused,"resume")
	game._notification(Node.NOTIFICATION_WM_GO_BACK_REQUEST)
	expect(game.race.paused,"Android back")
	tap(KEY_R)
	expect(game.race.countdown>0. and not game.race.paused,"retry")
	tap(KEY_ESCAPE)
	tap(KEY_BACKSPACE)
	expect(not game.race.running and game.race.route.id=="lava","leave run")
	tap(KEY_T)
	for i in 10:
		layouts()
		tap(KEY_C)
		tap(KEY_RIGHT)
		tap(KEY_ENTER)
		await fly(i)
		if failures>0:break
		if i==9:
			expect(game.victory.visible,"ending")
			layouts()
			tap(KEY_ENTER)
			tap(KEY_J)
			expect(game.victory.visible,"replay ending")
			tap(KEY_ENTER)
		layouts()
		if game.new_gear:
			tap(KEY_C)
			tap({1:KEY_1,2:KEY_2,4:KEY_3}[game.new_gear])
			tap(KEY_ENTER)
		expect(game.profile.gear==game.profile.unlocked_gear(),"rewards "+str(i))
		if i<9:tap(KEY_ENTER)
	if not failures:
		tap(KEY_ESCAPE)
		layouts()
		tap(KEY_T)
		tap(KEY_LEFT)
		expect(not game.touring and game.profile.total()==30 and game.profile.gear==7,"leave tour without loss")
	game.free()
	if failures==0:print("PASS simulated two-finger flight, safe area, interruptions, 30 stars and 3 rewards")
	quit(int(failures>0))
