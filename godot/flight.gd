extends Node3D

const Course = preload("res://course.gd")
const Catalog = preload("res://tour/catalog.gd")
const Hud = preload("res://hud.gd")
const Guardian = preload("res://tour/guardian.gd")
const Profile = preload("res://tour/profile.gd")
var profile := Profile.new()
var pad := preload("res://tour/gamepad.gd").new()
var phone := OS.has_feature("mobile") or "--phone" in OS.get_cmdline_user_args()
var snap_on_start := false
var touch := preload("res://tour/touch.gd").new()
var pace := preload("res://tour/pace.gd").new()
var ghost := preload("res://tour/ghost.gd").new()
var stream := preload("res://tour/stream.gd").new()
var records_directory := "user://"
var awarded := 0
var new_gear := 0
var free_laps := 3
var touring := false
var profile_saved:=true
var saved:bool:
	get:return profile_saved and race.record_saved and pace.ghost_saved
var dressing := false
var rear_view := false
var race: Course
var world: Node3D
var fx := preload("res://race_fx.gd").new()
var sound := preload("res://tour/flight_audio.gd").new()
var after_bank := 0.
var lead := 0.
var fold := 0.
var body := Guardian.new()
var camera := Camera3D.new()
var victory := preload("res://tour/victory.gd").new()
var hud:Hud
var airflow := preload("res://airflow.gd").new()
var music := AudioStreamPlayer.new()
var greeting := 1.0
var ribbons: Array[MeshInstance3D] = []
var wing_paths: Array[PackedVector3Array] = [PackedVector3Array(), PackedVector3Array()]
var rush := 0.
var motion_scale := 1.
var phase := 0.0
var bank := 0.0
var clock := 0.0
var benchmark := "--benchmark" in OS.get_cmdline_user_args()
var recording := "--tour" in OS.get_cmdline_user_args()
var qa := "--capture" in OS.get_cmdline_user_args() or benchmark or recording
var initial_course := Catalog.requested(OS.get_cmdline_user_args())
const WebTour = preload("res://tour/web_tour.gd")
var web: WebTour
var probe := preload("res://lap_probe.gd").new()
var sight := Vector3.FORWARD

func _ready() -> void:
	if OS.has_feature("web") and JavaScriptBridge.get_interface("DragonTour"):
		web = WebTour.new()
		add_child(web)
	add_child(fx)
	add_child(sound)
	sound.output=not qa and DisplayServer.get_name()!="headless"
	add_child(ghost)
	add_child(stream)
	add_child(body)
	if not qa and DisplayServer.get_name() != "headless":
		Input.joy_connection_changed.connect(pad_changed)
		var connected:=Input.get_connected_joypads()
		if not connected.is_empty():pad.claim(connected[0])
		profile_saved=profile.load_profile() or not FileAccess.file_exists(profile._path)
	var id := Catalog.option(OS.get_cmdline_user_args(),"--guardian",profile.guardian)
	if not body.equip(id,profile.gear): body.equip(Profile.GUARDIANS[0],0)
	hud=preload("res://tour/touch_hud.gd").new() if phone else Hud.new()
	hud.host = self
	if web: hud.reduced_motion = web.shell.reducedMotion
	camera.fov = 58
	camera.far = 1650
	camera.near = .25
	add_child(camera)
	camera.add_child(victory)
	var layer := CanvasLayer.new()
	add_child(layer)
	layer.add_child(airflow)
	layer.add_child(hud)
	music.volume_db = -16.0
	add_child(music)
	# A single falloff across both ribbons. In normal flight both edges
	# sample the opaque centre so ordinary wind threads keep their width.
	var feather := GradientTexture1D.new()
	feather.gradient = Gradient.new()
	feather.gradient.offsets = PackedFloat32Array([0.,.34,.46,.54,.66,1.])
	feather.gradient.colors = PackedColorArray([Color.TRANSPARENT,Color(Color.WHITE,.33),
		Color.WHITE,Color.WHITE,Color(Color.WHITE,.33),Color.TRANSPARENT])
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_texture = feather
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	for side in [-1,1]:
		var ribbon := MeshInstance3D.new()
		ribbon.mesh = ImmediateMesh.new()
		ribbon.material_override = mat
		ribbon.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		ribbon.layers = 2
		add_child(ribbon)
		ribbons.append(ribbon)
	select_course(initial_course)
	if phone:
		get_tree().quit_on_go_back=false
		get_viewport().size_changed.connect(resize_phone)
		resize_phone()

func resize_phone() -> void:
	var pixels:=Vector2(get_window().size)
	var usable:=Rect2(Vector2.ZERO,pixels)
	if OS.has_feature("mobile") and not OS.has_feature("web"):
		usable=Rect2(DisplayServer.get_display_safe_area())
		usable.position-=Vector2(DisplayServer.window_get_position())
	var view:=get_viewport()
	view.msaa_3d=Viewport.MSAA_DISABLED
	view.scaling_3d_scale=clampf(1344./maxf(1.,maxf(pixels.x,pixels.y)),.4,1.)
	view.mesh_lod_threshold=2.75
	if touch.brake: race.drift.cancel()
	touch.fit(self,view.get_visible_rect().size,pixels,usable)
	if touch.portrait:pause_for_focus()
	hud.queue_redraw()

func back_phone() -> void:
	touch.clear()
	if victory.visible or dressing or race.running or race.finished:
		command(KEY_ESCAPE)
	elif touring:
		command(KEY_T)
	elif DisplayServer.get_name()!="headless":
		get_tree().quit()


func select_course(id: String, as_tour := touring, requested_laps:=0) -> void:
	if (race and race.running) or not Catalog.BOOK.has(id): return
	if web and not await web.open(id): return
	# Commit the picker's choices only after any required pack is mounted.
	if not as_tour and requested_laps in [1,3]:free_laps=requested_laps
	# Course previews and shader warm-up move the camera discontinuously.
	if phone: get_tree().physics_interpolation = false
	touring = as_tour
	get_window().title = "드래곤 레이스 · " + Catalog.BOOK[id].title
	var laps := 1 if touring else free_laps
	var save := race.save_enabled if race else not qa and DisplayServer.get_name() != "headless"
	music.stop()
	camera.far = float(Catalog.BOOK[id].get("horizon",1650.))
	if not world or race.route.id != id:
		if world:
			remove_child(world)
			world.free()
		race = Course.new(id)
		music.stream = load(race.route.music_path)
		music.stream.loop = true
		world = load(race.route.world_path).new()
		world.route = race.route
		add_child(world)
		if web: web.light_course(id,world)
		if phone:budget_lights()
	race.records_path = records_directory.path_join("el-dorado.cfg")
	race.touring = touring
	race.laps = laps
	race.save_enabled = save
	race.reset()
	prepare_run()
	hud.race = race
	hud.map_line.clear()
	hud.remaining = 0.
	hud.fade = 0.
	greeting = 1.
	sight = Vector3.FORWARD
	lead = 0.
	bank = 0.
	after_bank = 0.
	rush = 0.
	airflow.hide()
	update_view()
	if web: web.entered(id)

func budget_lights() -> void:
	# Keep the main camera horizon and gameplay geometry. Reduce the area
	# casting shadows and the distance drawn only in the reflection.
	for child in world.get_children():
		if child is DirectionalLight3D and child.shadow_enabled:
			child.directional_shadow_max_distance=132.
			child.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
			child.directional_shadow_blend_splits=false
			child.light_angular_distance=0.
		elif child is SubViewport:
			child.mesh_lod_threshold=4.
			for node in child.get_children():
				if node is Camera3D:node.far=minf(node.far,640.)

func prepare_run() -> void:
	airflow.reset_boost()
	fold = 0.
	touch.clear()
	if victory.visible: close_victory()
	awarded = 0
	new_gear = 0
	pace.begin(race)
	stream.arrange(race)
	ghost.hide()
	hud.delta_time = 0.
	hud.remaining = 0.
	hud.fade = 0.
	for trail in wing_paths: trail.clear()
	fx.reset_course(race.pos)
	sound.reset(race.route.id)

func toggle_tour() -> void:
	if race.running: return
	var index := mini(profile.opened(),Catalog.ids().size()-1)
	select_course(Catalog.ids()[index] if not touring else race.route.id, not touring)

func cycle(direction: int) -> void:
	if race.running: return
	var ids := Catalog.ids()
	var count := mini(ids.size(),profile.opened()+1) if touring else ids.size()
	select_course(ids[posmod(ids.find(race.route.id)+direction,count)])

func can_advance() -> bool:
	return touring and race.finished and Catalog.ids().find(race.route.id)+1 < Catalog.ids().size()

func launch_run() -> void:
	if web and phone: web.shell.requestFullscreen()
	if race.finished or race.running: race.reset()
	prepare_run()
	sight = Vector3.FORWARD
	race.start()
	if phone:
		# Render between 60 Hz ticks without changing the race clock or ghost samples.
		get_tree().physics_interpolation = true
		snap_on_start = true

func settle() -> void:
	if phone: get_tree().physics_interpolation = false
	if not touring: return
	var previous := profile.unlocked_gear()
	awarded = profile.settle(race.route.id,race.goals.mask(race))
	new_gear = profile.unlocked_gear() & ~previous
	if race.save_enabled: profile_saved = profile.save_profile()
	if race.route.id==Profile.IDS[-1] or (new_gear & 4):show_victory()

func show_victory(replay := false) -> void:
	if race.running or not victory.begin(profile,hud.reduced_motion,replay):return
	body.hide()
	stream.hide()
	ghost.hide()
	airflow.hide()
	for ribbon in ribbons:ribbon.hide()
	hud.queue_redraw()

func close_victory() -> void:
	if victory.visible:victory.close()
	body.show()
	for ribbon in ribbons:ribbon.show()
	hud.queue_redraw()

func dress_input(key: Key) -> void:
	match key:
		KEY_LEFT, KEY_RIGHT:
			var idx := Profile.GUARDIANS.find(body.id)
			var offset := 1 if key == KEY_RIGHT else -1
			body.equip(Profile.GUARDIANS[posmod(idx+offset,Profile.GUARDIANS.size())],body.gear)
			sound.preview(body.id)
		KEY_TAB:
			rear_view = not rear_view
		KEY_1, KEY_2, KEY_3:
			var flag := 1 << (int(key)-int(KEY_1))
			if profile.unlocked_gear() & flag:
				body.equip(body.id,body.gear ^ flag)
				sound.play("latch",-13.)
		KEY_ENTER, KEY_KP_ENTER:
			profile.guardian = body.id
			profile.gear = body.gear
			if race.save_enabled: profile_saved=profile.save_profile()
			dressing = false
		KEY_ESCAPE, KEY_C:
			body.equip(profile.guardian,profile.gear)
			dressing = false
	if not dressing:
		rear_view = false
		sound.stop_preview()
	update_view()

func pad_changed(id:int,connected:bool) -> void:
	if connected:
		if not race.running and not pad.active:pad.claim(id)
	elif id==pad.device:
		pad.release()
		pause_for_focus()
	hud.queue_redraw()

func _input(event:InputEvent) -> void:
	if qa or not race or (web and web.blocks_input()):return
	if phone and (event is InputEventScreenTouch or event is InputEventScreenDrag):
		if web and web.menu=="courses":return
		if pad.active:
			if race.drift.side: race.drift.cancel()
			pad.release()
		var tap:=touch.read(event,self,web != null and web.shell.rotated)
		if tap!=KEY_NONE:command(tap)
		if event is InputEventScreenTouch:hud.queue_redraw()
		return
	if not (event is InputEventJoypadButton or event is InputEventJoypadMotion):return
	var device:=pad.device
	var key:=pad.read(event,self)
	if device!=pad.device:
		if race.drift.side: race.drift.cancel()
		touch.clear()
		hud.queue_redraw()
	if key!=KEY_NONE:command(key)

func _unhandled_key_input(event: InputEvent) -> void:
	if qa or not race or (web and web.blocks_input()) or not event.is_pressed() or event.is_echo(): return
	if pad.active and race.drift.side: race.drift.cancel()
	pad.release()
	command(event.keycode)

func command(key:Key) -> void:
	if victory.visible:
		if key in [KEY_ENTER,KEY_KP_ENTER,KEY_ESCAPE,KEY_J]:
			close_victory()
			return
		if key in [KEY_R,KEY_C,KEY_BACKSPACE]:close_victory()
		elif not key in [KEY_V,KEY_M,KEY_F11]:return
	if dressing and key!=KEY_M:
		dress_input(key)
		return
	match key:
		KEY_J:
			show_victory(true)
		KEY_C:
			if not race.running:
				dressing = true
				update_view()
		KEY_LEFT, KEY_RIGHT:
			cycle(1 if key == KEY_RIGHT else -1)
		KEY_BACKSPACE:
			if race.paused or race.finished:
				race.reset()
				select_course(race.route.id)
		KEY_ENTER, KEY_KP_ENTER:
			if can_advance(): cycle(1)
			elif not race.running: launch_run()
		KEY_T:
			toggle_tour()
		KEY_G:
			profile.ghost_enabled = not profile.ghost_enabled
			if web:web.needs_refresh=true
			if not profile.ghost_enabled: ghost.hide()
			if race.save_enabled: profile_saved = profile.save_profile()
			if race.running: hud.flash("고스트 끔" if not profile.ghost_enabled else ("고스트 켬" if pace.available() else "첫 최고 기록부터 고스트 저장"))
			hud.queue_redraw()
		KEY_TAB:
			if not race.running and not touring:
				free_laps = 1 if race.laps==3 else 3
				select_course(race.route.id)
		KEY_R:
			launch_run()
		KEY_ESCAPE:
			if race.finished: select_course(race.route.id)
			else: race.pause()
			hud.queue_redraw()
		KEY_V:
			hud.reduced_motion = not hud.reduced_motion
			if hud.reduced_motion: airflow.hide()
			if race.running and not race.paused:
				hud.flash("속도 효과 줄임" if hud.reduced_motion else "속도 효과 기본")
			hud.queue_redraw()
		KEY_M:
			music.volume_db = -16 if music.volume_db < -60 else -80
		KEY_F11:
			var full := DisplayServer.window_get_mode() == DisplayServer.WINDOW_MODE_FULLSCREEN
			DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED if full else DisplayServer.WINDOW_MODE_FULLSCREEN)
	if race.running and not music.playing: music.play()
	music.stream_paused = race.paused or music.volume_db < -60.
	sound.pause(race.paused,music.volume_db < -60.)
	if race.paused or race.countdown > 0.: airflow.hide()

func _notification(what: int) -> void:
	if phone and what==NOTIFICATION_WM_GO_BACK_REQUEST and race and not qa:
		back_phone()
	if what in [NOTIFICATION_APPLICATION_FOCUS_OUT,NOTIFICATION_APPLICATION_PAUSED] and not qa:
		touch.clear()
		pad.clear()
		pause_for_focus()
		if race and not race.running:
			music.stream_paused=true
			sound.pause(true,music.volume_db < -60.)
	elif what in [NOTIFICATION_APPLICATION_FOCUS_IN,NOTIFICATION_APPLICATION_RESUMED] and race and not race.running and not qa:
		music.stream_paused=music.volume_db < -60.
		sound.pause(false,music.volume_db < -60.)

func pause_for_focus() -> void:
	if race and race.running:
		race.paused = true
		music.stream_paused = true
		sound.pause(true,music.volume_db < -60.)
		airflow.hide()
		hud.queue_redraw()

func axis(positive: Key, alt: Key, negative: Key, other: Key) -> float:
	return float(Input.is_physical_key_pressed(positive) or Input.is_key_pressed(alt)) - float(Input.is_physical_key_pressed(negative) or Input.is_key_pressed(other))

func _physics_process(dt: float) -> void:
	if qa or not race or (web and web.busy): return
	if pad.active:
		advance(dt,pad.stick(),pad.boost,pad.brake)
		return
	if phone and (not web or touch.stick != Vector2.ZERO or touch.boost or touch.brake):
		advance(dt,touch.stick,touch.boost,touch.brake)
		return
	var stick := Vector2(axis(KEY_D,KEY_RIGHT,KEY_A,KEY_LEFT), axis(KEY_W,KEY_UP,KEY_S,KEY_DOWN))
	advance(dt,stick,Input.is_key_pressed(KEY_SPACE),Input.is_key_pressed(KEY_SHIFT))

func advance(dt: float, stick: Vector2, boost: bool, brake := false) -> void:
	if race.paused: return
	var active := race.running
	var paid := race.goals.paid
	var count := race.recoveries
	var cuts := race.cuts
	var lap := race.lap
	race.step(dt,stick,boost,brake)
	if race.route.id == "eldorado":
		world.update_regions(race.distance)
		world.hall.approach(race.pos,world.get_world_3d().environment)
	if race.running and world.blocked(race.pos):
		race.recover()
	if active and race.finished:
		touch.clear()
		settle()
	if not paid and race.goals.paid:
		var gain:=roundi(race.goals.replenished*100.)
		hud.flash("바람길 완성    +%d%% 부스트"%gain if gain else "바람길 완성    충전 완료")
	elif race.goals.chain and not race.goals.paid and race.touring:
		hud.flash("바람길   %d / 3" % race.goals.chain)
	if race.recoveries != count:
		hud.flash("마지막 지점으로 복귀")
		hud.fade = 1.
		for trail in wing_paths: trail.clear()
	if lap != race.lap: hud.flash("%d랩   %s" % [lap,Hud.stamp(race.lap_times[-1])])
	hud.fade = maxf(0.,hud.fade-dt*2.45)
	if cuts < race.cuts: hud.flash("지름길 가속")
	hud.remaining -= dt
	clock += dt
	if victory.visible and not victory.step(dt,hud.reduced_motion):close_victory()
	world.animate(clock)
	phase += dt * (6.6 if race.boosting else 4.35)
	lead = lerpf(lead,clampf(-race.turn*.82-stick.x*.32,-1.,1.) if race.running else 0.,1.-exp(-dt*13.))
	bank = lerpf(bank,lead,1.-exp(-dt*6.))
	after_bank = lerpf(after_bank,bank,1.-exp(-dt*3.7))
	greeting = move_toward(greeting,0. if race.running else 1.,dt*1.4)
	var flying := race.running and race.countdown == 0. and count == race.recoveries
	fold = move_toward(fold,race.drift.side,dt*8.) if flying else 0.
	var air := .32*smoothstep(Course.BRAKE_SPEED,Course.CRUISE,race.speed)
	air += .68*smoothstep(Course.CRUISE,Course.BOOST_SPEED,race.speed)
	if race.braking: air = 0.
	rush = lerpf(rush,air,1.-exp(-dt*8.)) if flying else 0.
	motion_scale = move_toward(motion_scale,0. if hud.reduced_motion else 1.,dt*3.5)
	if flying and not hud.reduced_motion:
		airflow.boost_feedback(dt, race.boosting and not race.braking, rush)
	else:
		airflow.reset_boost()
	fx.tick(race,dt,rush)
	var ahead := race.route.point(race.distance+39.)-race.route.point(race.distance-6.)
	if race.route.id == "lava":
		var lip := smoothstep(995.,1088.,race.distance)*(1.-smoothstep(1120.,1180.,race.distance))
		lip += smoothstep(1430.,1545.,race.distance)*(1.-smoothstep(1615.,1690.,race.distance))
		ahead = ahead.normalized().slerp(race.route.tangent(race.distance+86.),lip*.46)
	if race.route.id=="frost":
		var arc := smoothstep(1250.,1560.,race.distance)*(1.-smoothstep(2140.,2360.,race.distance))
		ahead = ahead.rotated(Vector3.UP,.53*arc)
	if race.shortcut or race.reward > .5: ahead = race.direction
	sight = sight.slerp(ahead.normalized().slerp(race.direction,.28),1.-exp(-dt*6.)) if count == race.recoveries else race.direction
	update_view()
	sound.tick(self,dt)
	if active and race.countdown == 0.:
		var last := pace.current.splits.size()
		pace.tick(race,body.transform)
		if pace.sector >= 0 and pace.current.splits.size()!=last: hud.delta_time = 2.2
	hud.delta_time = maxf(0.,hud.delta_time-dt)
	ghost.show_track(race,pace.prior,body.id,profile.ghost_enabled)
	stream.advance(race)
	if phone and (snap_on_start or count != race.recoveries):
		reset_physics_interpolation()
		snap_on_start = false
	var flow := rush*motion_scale*(1.-hud.fade) if not hud.reduced_motion else 0.
	var focus := Vector2(.5,.5)
	var aim := camera.position+race.direction*80.
	if flow > 0. and not camera.is_position_behind(aim):
		focus = camera.unproject_position(aim)/get_viewport().get_visible_rect().size
	airflow.advance(race.speed*dt,flow,focus)

func update_view() -> void:
	var yaw := atan2(-sight.x,-sight.z)
	var pose := smoothstep(0.,1.,greeting)
	var facing := atan2(-race.direction.x,-race.direction.z)
	var climb := asin(clampf(race.direction.y,-1.,1.))
	var pitch := asin(clampf(sight.y,-1.,1.))-.145
	var approach := -race.pos.z
	if race.route.id == "lava":
		pitch += .094*pose
		pitch += .062*smoothstep(230.,321.,race.distance)*(1.-smoothstep(553.,670.,race.distance))
	elif race.route.spec.has("pitch"):
		pitch += float(race.route.spec.pitch)*pose
		if race.route.id=="clockwork" and not hud.reduced_motion:
			# Follow the crown out of the starting pose, then settle on the arch.
			var approach_clock:=minf(race.distance,(race.route.length-race.distance)*1.45)
			pitch += (1.-pose)*.215*(1.-smoothstep(8.,144.,approach_clock))
	elif race.route.id == "eldorado" and (race.distance < 620. or race.distance > race.route.length-100.):
		var palace := atan2(world.CROWN.y-24.,-world.CROWN.z-approach+22.)-.435
		var blend := smoothstep(410.,570.,race.distance)*smoothstep(0.,100.,race.route.length-race.distance)
		pitch = lerpf(palace,pitch,blend)
	var view := Basis.from_euler(Vector3(pitch,yaw,0))
	var skim := (1.-pose)*(1.-smoothstep(15.,44.,race.pos.y))
	var pull := rush*motion_scale
	var height := 5.15 - 1.05*skim - .34*pull - .68*airflow.thrust
	var follow := 21.6 + skim*1.45 + pull*2.45 + 1.85*airflow.impulse
	var offset := view*Vector3(0,height,follow)
	camera.position = race.pos + offset
	camera.basis = view
	body.position = race.pos + view*Vector3(3.55,2.25,8.45)*pose + Vector3.UP * (.16*sin(phase-.65))
	var trim := .028*sin(phase-.9) + climb - (.14 if race.boosting else .07)
	body.rotation = Vector3(trim+pose*.19, facing+2.49*pose, bank+.055*pose*sin(clock*2.))
	if dressing:
		body.position = camera.position + view*Vector3(3.55,.15+.17*sin(phase),-12.6 if rear_view else -12.0)
		body.basis = view*Basis.from_euler(Vector3(.46 if rear_view else -.1,.29 if rear_view else PI-.18,.04*sin(phase)))
		pose = 0. if rear_view else 1.
	var spread := 0.
	if race.drift.burst > 0.:
		var age := race.drift.duration()-race.drift.burst
		spread = smoothstep(0.,.13,age)*(1.-smoothstep(.14,.44,age))
	body.animate(phase,clock,pose,lead,bank,after_bank,angle_difference(yaw,facing),climb,race.speed,
		race.braking,pull,race.finished,fold,spread)
	for i in ribbons.size(): draw_trail(i)
	if world.has_method("frame_view"):
		world.frame_view(camera,race)
	elif race.route.id == "lava":
		world.wings.set_shader_parameter("target",race.index)
	elif race.route.id == "eldorado":
		world.reflect_lake(camera)
	if not race.finished:
		var goal:=race.waypoint()
		hud.target = camera.unproject_position(goal + Vector3.UP*6.)
	hud.queue_redraw()

func draw_trail(i: int) -> void:
	var mesh := ribbons[i].mesh as ImmediateMesh
	var trail := wing_paths[i]
	mesh.clear_surfaces()
	if not race.running or race.countdown > 0. or greeting > .15:
		trail.clear()
		return
	var tip := body.tip(i)
	trail.insert(0,tip)
	if trail.size() > 26: trail.resize(26)
	if trail.size() < 2: return
	var flow := rush*lerpf(.18,1.,motion_scale)
	var tint := Color(.69,.94,1.).lerp(Color(1.9,1.31,.48),smoothstep(.28,1.,flow))
	var d := race.drift
	var tier := d.released if d.burst>0. else d.level()
	var glow := smoothstep(0.,.24,d.burst) if d.burst>0. else 1.
	var kick := smoothstep(0.,.34,d.burst)*motion_scale
	if tier:
		flow = maxf(flow,(.48+.16*tier)*motion_scale*glow)
		tint = tint.lerp(Hud.DRIFT_COLORS[tier-1].srgb_to_linear(),glow)
	var feather := maxf(kick,smoothstep(.1,.29,race.drift.held)*motion_scale)
	var thrust := airflow.thrust if not tier else 0.
	tint = tint.lerp(Color(2.35,1.48,.47),thrust*.9)
	feather = maxf(feather,.23*thrust+.14*airflow.impulse)
	var radius := (.049+.072*flow+.045*kick+.029*thrust)*(1.+feather*2.2)
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
	for j in trail.size():
		var fade := 1.-smoothstep(0.,14.+flow*11.,j)
		var along := trail[mini(j+1,trail.size()-1)]-trail[maxi(j-1,0)]
		var width := along.cross(camera.position-trail[j]).normalized()*radius*fade
		mesh.surface_set_color(Color(tint,fade*(.56+.37*flow)))
		mesh.surface_set_uv(Vector2(.5-.5*feather,.5))
		mesh.surface_add_vertex(trail[j]-width)
		mesh.surface_set_uv(Vector2(.5+.5*feather,.5))
		mesh.surface_add_vertex(trail[j]+width)
	mesh.surface_end()
	if tier: wing_flame(mesh,tip,i,tier,glow)

# Three tapered tongues share the wind thread's soft edge and its material.
# Use the wing's current position and flight direction, including during banks.
func wing_flame(mesh:ImmediateMesh, tip:Vector3, wing:int, tier:int, glow:float) -> void:
	var back := -race.direction
	var across := back.cross(camera.position-tip).normalized()
	var colour:Color = Hud.DRIFT_COLORS[tier-1].srgb_to_linear()
	var length := (1.85+.92*tier)*(.6+.4*motion_scale)*(1.+.28*float(race.drift.burst>0.))
	mesh.surface_begin(Mesh.PRIMITIVE_TRIANGLES)
	const QUAD := [0,1,2,2,1,3]
	for strand in range(-1,2):
		var wave := clock*12.+wing*2.3+strand*4.
		var reach := length*((1. if strand==0 else .64)+.13*sin(wave)*motion_scale)
		var previous := tip
		var spread := across*.09
		for j in range(1,6):
			var t := j*.2
			var sway := .12*sin(wave-t*6.)*motion_scale
			var point := tip+back*(t*reach)+across*t*(sway+strand*.78)+Vector3.UP*t*t*.43
			var edge := across*(.42+.10*tier)*(1.-t)*minf(t*7.,1.)
			var heat := colour.lerp(Color.WHITE,.48*(1.-t)*(1.-t) if strand==0 else 0.)
			mesh.surface_set_color(Color(heat,glow*(1.-.32*t)))
			for k in QUAD:
				var sign_x := -1. if k%2==0 else 1.
				mesh.surface_set_uv(Vector2(.5+.28*sign_x,.5))
				mesh.surface_add_vertex(previous+spread*sign_x if k<2 else point+edge*sign_x)
			previous = point
			spread = edge
	mesh.surface_end()

func _process(_dt: float) -> void:
	if qa: probe.tick(self)
