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

func rotated_controls() -> void:
	# A clockwise canvas is reported in physical screen axes by the Web export.
	var button:=point(KEY_ENTER)
	var p:Vector2=button/touch.area
	var e:=InputEventScreenTouch.new()
	e.position=touch.screen(Vector2(1.-p.y,p.x)*touch.area)
	e.pressed=true
	touch.read(e,game,true)
	expect(touch.pressed==KEY_ENTER,"portrait browser maps the start button")
	e.pressed=false
	expect(touch.read(e,game,true)==KEY_ENTER,"portrait browser releases the same button")

func rotated_flight() -> void:
	var origin:Vector2=touch.center
	var stick:=InputEventScreenTouch.new()
	stick.index=3
	stick.pressed=true
	stick.position=touch.screen(Vector2(1.-origin.y/touch.area.y,origin.x/touch.area.x)*touch.area)
	touch.read(stick,game,true)
	var drag:=InputEventScreenDrag.new()
	drag.index=stick.index
	drag.position=stick.position+Vector2(0,touch.REACH*touch.area.y/touch.area.x)*touch.unit
	touch.read(drag,game,true)
	var boost:=InputEventScreenTouch.new()
	boost.index=4
	boost.pressed=true
	var gas:Vector2=point(KEY_SPACE)/touch.area
	boost.position=touch.screen(Vector2(1.-gas.y,gas.x)*touch.area)
	touch.read(boost,game,true)
	expect(touch.boost and touch.stick.is_equal_approx(Vector2.RIGHT),"rotated steering and boost together")
	stick.pressed=false
	boost.pressed=false
	touch.read(stick,game,true)
	touch.read(boost,game,true)
	expect(not touch.boost and touch.stick.is_zero_approx(),"rotated touches released")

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
	if index==0:rotated_flight()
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
	measure(Vector2(844,390),Rect2(0,0,844,390))
	rotated_controls()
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
	tap(KEY_LEFT)
	expect(game.dressing and game.body.id=="azure-dragon","touch wrap left to azure dragon")
	tap(KEY_RIGHT)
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
	# Overlapping second finger on brake while holding boost must not be dropped.
	finger(8,brake,true)
	expect(touch.boost and touch.brake,"overlapping boost and brake")
	finger(8,brake,false)
	expect(touch.boost and not touch.brake,"release brake keeps boost")
	slide(7,brake)
	expect(touch.brake and not touch.boost,"slide to brake")
	# Minor thumb wobble outside brake box keeps brake held; dragging far off releases it.
	var brake_box:Rect2=touch.boxes[KEY_SHIFT]
	var gas_box:Rect2=touch.boxes[KEY_SPACE]
	expect(brake_box.size.x>=66. and gas_box.position.x-brake_box.end.x>=12.,"drift button size and gap")
	slide(7,Vector2(brake_box.position.x-10.,brake_box.get_center().y))
	expect(touch.brake,"sticky brake grace on small wobble")
	slide(7,Vector2(brake_box.position.x-40.,brake_box.get_center().y))
	expect(not touch.brake,"far drag off releases brake")
	finger(7,brake,false,true)
	expect(not touch.brake and not touch.stick.is_zero_approx(),"cancel throttle only")
	# Forgiving outer touch halo catches slight misses without cross-triggering the gap midpoint.
	finger(1,origin,false)
	finger(4,Vector2(brake_box.position.x-4.,brake_box.get_center().y),true)
	expect(touch.brake and not touch.boost,"brake outer halo press")
	finger(4,brake,false)
	var gap_mid:=Vector2((brake_box.end.x+gas_box.position.x)*.5,brake_box.get_center().y)
	finger(4,gap_mid,true)
	expect(not touch.brake and not touch.boost,"gap midpoint triggers neither pedal")
	finger(4,gap_mid,false)
	# Upper left-stick reach works below top HUD without stealing HUD band touches.
	var hud_band:=Vector2(74.,30.)
	finger(1,hud_band,true)
	slide(1,hud_band+Vector2(36.,0.))
	expect(touch.stick.is_zero_approx(),"top HUD band stays clear of stick")
	finger(1,hud_band,false)
	var upper_stick:=Vector2(74.,touch.area.y*.28+1.)
	finger(1,upper_stick,true)
	expect(touch.stick.is_zero_approx(),"touching the upper edge starts neutral")
	slide(1,upper_stick+Vector2(touch.REACH,0.))
	expect(touch.stick.x>.9 and is_zero_approx(touch.stick.y),"horizontal drag at upper edge does not climb")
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
	var count:int=game.Profile.IDS.size()
	for i in count:
		layouts()
		tap(KEY_C)
		tap(KEY_RIGHT)
		tap(KEY_ENTER)
		await fly(i)
		if failures>0:break
		if i==count-1:
			expect(game.victory.visible and game.victory.photos.size()==count,"ending")
			layouts()
			tap(KEY_ENTER)
			tap(KEY_J)
			expect(game.victory.visible,"replay ending")
			tap(KEY_ENTER)
		else:expect(not game.victory.visible,"no early ending")
		layouts()
		if game.new_gear:
			tap(KEY_C)
			tap({1:KEY_1,2:KEY_2,4:KEY_3}[game.new_gear])
			tap(KEY_ENTER)
		expect(game.profile.gear==game.profile.unlocked_gear(),"rewards "+str(i))
		if i<count-1:tap(KEY_ENTER)
	if not failures:
		tap(KEY_ESCAPE)
		layouts()
		tap(KEY_T)
		tap(KEY_LEFT)
		expect(not game.touring and game.profile.total()==count*3 and game.profile.gear==7,"leave tour without loss")
	game.music.stop()
	game.music.stream=null
	game.free()
	await create_timer(.37).timeout
	if failures==0:print("PASS simulated two-finger flight, safe area, interruptions, ",count*3," stars and 3 rewards")
	quit(int(failures>0))
