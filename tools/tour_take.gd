extends SceneTree

# This runner records only the game viewport, on an isolated desktop.
const Game = preload("res://main.tscn")
const Catalog = preload("res://tour/catalog.gd")
const Route = preload("res://route.gd")
const DT := 1. / 60.
var flight
var args := OS.get_cmdline_user_args()
var output := args[0]
var mode := args[1]
var course := Catalog.requested(args)
var scenario := Catalog.option(args,"--scenario","main")
var shots := 0
var mix:FileAccess
var cues:FileAccess
var active:Dictionary={}
var previous_gain:Dictionary={}
const BLOCK:=800 # 48 kHz / 60 physics steps

func start_mix() -> void:
	# Read the same imported stereo streams at the physics clock. Recording
	# a frame may take longer than a wall-clock frame on a private desktop.
	assert(AudioServer.get_driver_name()=="Dummy" and AudioServer.get_mix_rate()==48000)
	mix=FileAccess.open(output.path_join("fx-stereo.f32"),FileAccess.WRITE)
	cues=FileAccess.open(output.path_join("fx-events.txt"),FileAccess.WRITE)

func copy_voice(player:AudioStreamPlayer,block:PackedVector2Array,pan:=0.,restart:=false) -> void:
	if restart or not active.has(player):
		var stream:=player.stream.instantiate_playback()
		stream.start()
		active[player]=stream
	var playback:AudioStreamPlayback=active[player]
	var part:=playback.mix_audio(player.pitch_scale,BLOCK)
	var gain:=Vector2(minf(1.,1.-pan),minf(1.,1.+pan))*player.volume_linear
	var prior:Vector2=previous_gain.get(player,gain)
	for i in part.size():
		block[i]+=part[i]*prior.lerp(gain,float(i+1)/BLOCK)
	previous_gain[player]=gain
	if not playback.is_playing():
		active.erase(player)
		previous_gain.erase(player)

func sound_tick(stick:Vector2,throttle:bool,selection:Key=KEY_NONE,brake:=false) -> void:
	flight.advance(DT,stick,throttle,brake)
	if selection!=KEY_NONE:press(selection)
	var sound=flight.sound
	var block:=PackedVector2Array()
	block.resize(BLOCK)
	for layer:AudioStreamPlayer in sound.loops.values():
		if layer.volume_linear<=.0004:
			active.erase(layer)
			previous_gain.erase(layer)
			continue
		var pan:=0.
		if layer.bus==&"Scenery":pan=sound.scene_pan.pan
		if layer.bus==&"Slipstream":pan=sound.bank_pan.pan
		copy_voice(layer,block,pan)
	for key in sound.clips:
		var shot:AudioStreamPlayer=sound.clips[key]
		var onset:bool=key in sound.events
		if onset or active.has(shot):copy_voice(shot,block,0.,onset)
	mix.store_buffer(block.to_byte_array())
	cues.store_line(",".join(sound.events))

func _initialize() -> void:
	run.call_deferred()

func waiting(n: int) -> void:
	if mode=="audio":return
	for i in n: await RenderingServer.frame_post_draw

func capture(key: String) -> void:
	if mode=="audio":
		shots+=1
		if shots%80==0:await process_frame
		return
	await RenderingServer.frame_post_draw
	var img := root.get_texture().get_image()
	if not img or img.save_jpg(output.path_join(key+".jpg"),.972) != OK:
		push_error("Failed to save "+key)
		quit(1)
		return
	shots += 1

func press(key: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = key
	event.pressed = true
	flight.qa = false
	flight._unhandled_key_input(event)
	flight.qa = true

func touch_tap(key:Key) -> void:
	flight.touch.refresh(flight)
	var event:=InputEventScreenTouch.new()
	event.position=flight.touch.screen(flight.touch.boxes[key].get_center())
	flight.qa=false
	for down in [true,false]:
		event.pressed=down
		flight._input(event)
	flight.qa=true

func touch_menu() -> void:
	if flight.touch.portrait:
		await capture("00-turn")
	else:
		if root.size==Vector2i(844,390):
			flight.touch.fit(flight,root.get_visible_rect().size,Vector2(root.size),Rect2(47,0,750,369))
		flight.hud.queue_redraw()
		await waiting(2)
		await capture("00-home")
		touch_tap(KEY_C)
		await capture("01-choose")
		touch_tap(KEY_TAB)
		await capture("02-rear")
		touch_tap(KEY_ENTER)
		for id in flight.Profile.IDS:
			if id==course:break
			flight.profile.settle(id,7)
		touch_tap(KEY_T)
		await capture("03-tour")
		touch_tap(KEY_ENTER)
		await capture("04-start")
		for i in 462:flight.advance(DT,flight.race.pilot(true),false)
		await capture("05-flight")
		touch_tap(KEY_ESCAPE)
		await capture("06-pause")
		touch_tap(KEY_ESCAPE)
		for i in 7300:
			flight.advance(DT,flight.race.pilot(true),flight.race.pilot_boost())
			if flight.race.finished:break
			if i%400==0:await waiting(1)
		if not flight.race.finished or flight.race.recoveries:
			push_error("touch capture did not finish")
			quit(1)
			return
		await capture("07-results")
	print("PASS touch shots=",shots)
	quit()

func pad_tap(button:JoyButton) -> void:
	var event:=InputEventJoypadButton.new()
	event.button_index=button
	event.device=79
	flight.qa=false
	for down in [true,false]:
		event.pressed=down
		flight._input(event)
	flight.qa=true

func pad_menu() -> void:
	pad_tap(JOY_BUTTON_RIGHT_SHOULDER)
	await capture("00-pad")
	pad_tap(JOY_BUTTON_X)
	await capture("01-dress")
	pad_tap(JOY_BUTTON_DPAD_RIGHT)
	pad_tap(JOY_BUTTON_RIGHT_SHOULDER)
	flight.pad.sony=true
	await capture("02-rear")
	pad_tap(JOY_BUTTON_A)
	pad_tap(JOY_BUTTON_A)
	await capture("03-start")
	for i in 462:flight.advance(DT,flight.race.pilot(),false)
	await capture("04-flight")
	pad_tap(JOY_BUTTON_START)
	await capture("05-pause")
	pad_tap(JOY_BUTTON_B)
	await capture("06-select")
	print("PASS pad shots=",shots)
	quit()

func run() -> void:
	if mode=="board":
		var media:=output.get_base_dir().get_base_dir().path_join("media")
		var sheet=load("res://tests/media.gd").new()
		var dimensions:=Catalog.option(args,"--board-size","%dx%d"%[root.size.x,root.size.y]).split("x")
		if dimensions.size()!=2:
			quit(1)
			return
		var pixels:=Vector2i(int(dimensions[0]),int(dimensions[1]))
		if mini(pixels.x,pixels.y)<100 or maxi(pixels.x,pixels.y)>4096:
			quit(1)
			return
		var surface:=SubViewport.new()
		surface.size=pixels
		surface.disable_3d=true
		surface.render_target_update_mode=SubViewport.UPDATE_ALWAYS
		root.add_child(surface)
		surface.add_child(sheet)
		if not sheet.prepare(scenario,media,Vector2(pixels)):
			quit(1)
			return
		await waiting(4)
		var frame:=surface.get_texture().get_image()
		if not frame or frame.get_size()!=pixels or frame.save_jpg(media.path_join(scenario+".jpg"),.984)!=OK:
			quit(1)
			return
		print("PASS contact sheet ",scenario," ",frame.get_size())
		quit()
		return
	if mode == "profile":
		var chart = load("res://tests/profile.gd").Chart.new()
		chart.route = Route.new(course)
		root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
		root.add_child(chart)
		await waiting(4)
		if root.get_texture().get_image().save_png(output.path_join("profile.png")) != OK:
			quit(1)
			return
		print("PASS map ",course)
		quit()
		return
	flight = Game.instantiate()
	flight.qa = true
	flight.initial_course = course
	root.add_child(flight)
	flight.set_physics_process(false)
	flight.set_process(false)
	if flight.race.route.id != course or flight.race.save_enabled:
		push_error("Bad replay route or save enabled")
		quit(1)
		return
	flight.advance(DT,Vector2.ZERO,false)
	await waiting(4)
	print("RENDER ",mode," ",root.size," ",RenderingServer.get_video_adapter_name()," ",AudioServer.get_driver_name())
	if course=="forest" and scenario.begins_with("drift"):
		await drift_lap()
		return
	if mode=="shots" and course=="forest" and scenario=="bank":
		await garden_views()
		return
	if mode == "postcard":
		await photograph()
		return
	if mode == "character" and scenario=="audition":
		await audition()
		return
	if mode == "character":
		press(KEY_C)
		if scenario == "gear":
			for id in flight.Profile.IDS: flight.profile.settle(id,7)
			for key in [KEY_1,KEY_2,KEY_3]: press(key)
		for i in flight.Profile.GUARDIANS.size():
			await capture("%02d-front"%i)
			press(KEY_TAB)
			await capture("%02d-rear"%i)
			press(KEY_TAB)
			press(KEY_RIGHT)
		press(KEY_ESCAPE)
		print("PASS characters shots=",shots)
		quit()
		return
	if mode == "menu":
		if scenario == "web":
			# Match the browser test's 400 ms of idle animation per selection.
			var ids := Catalog.ids()
			for i in ids.size():
				flight.select_course(ids[i])
				for tick in 24: flight.advance(DT, Vector2.ZERO, false)
				await waiting(3)
				await capture("m%d-%s" % [i, ids[i]])
			print("PASS menu shots=", shots)
			quit()
			return
		if scenario=="touch":
			await touch_menu()
			return
		if scenario=="pad":
			await pad_menu()
			return
		await capture("00-intro")
		press(KEY_RIGHT)
		await waiting(3)
		await capture("01-select")
		press(KEY_LEFT)
		press(KEY_TAB)
		await waiting(2)
		await capture("02-ready")
		press(KEY_ENTER)
		for i in 462: flight.advance(DT,flight.race.pilot(),false)
		press(KEY_ESCAPE)
		await capture("03-pause")
		press(KEY_BACKSPACE)
		await waiting(2)
		await capture("04-return")
		print("PASS menu shots=",shots)
		quit()
		return
	if scenario in ["tour","ghost","victory","tour-safe"]:
		# Isolated in-memory prior progress only. No user files are read or written.
		for id in flight.Profile.IDS:
			if id==course: break
			flight.profile.settle(id,7)
		press(KEY_T)
		assert(flight.race.touring and flight.race.route.id==course)
	if scenario=="ghost":
		await ghost_lap()
		return
	await race_lap()

# Fixed eyes and lenses for repeatable bank, arch and return comparisons.
# The route and its light rig stay intact. Only the player and HUD are hidden.
func garden_views() -> void:
	flight.prepare_run()
	flight.hud.hide()
	flight.body.hide()
	flight.airflow.hide()
	flight.ghost.hide()
	for trail in flight.ribbons:trail.hide()
	var camera:Camera3D=flight.camera
	var views:=[
		[0,11,12,0,21,-120,56],
		[2,10,-119,0,23,-219,51],
		[-9,8,-118,-29,7,-142,46],
		[10,9,-114,28,6,-139,46],
		[-15,8,-146,-33,7,-174,43],
		[12,9,-152,32,9,-171,44],
		[-14,6,-173,-32,6,-191,49],
		[13,8,-182,34,7,-210,47],
		[-12,6,-218,-26,7,-246,41],
		[11,7,-232,35,6,-261,43],
		[-14,6,-277,-29,7,-298,49],
		[12,8,-271,32,7,-302,40],
		[-15,7,-306,-36,10,-337,52],
		[15,8,-322,33,8,-356,42],
		[-16,8,-398,-39,9,-423,48],
		[12,8,-434,34,8,-466,45],
		[0,32,-136,-9,56,-217,43],
		[-17,42,-171,-39,45,-214,42],
		[20,42,-174,41,49,-213,41],
		[14,50,-288,-8,58,-340,40],
		[-277,9,-62,-252,7,-35,43],
		[-294,7,-50,-314,7,-21,44],
		[-273,8,20,-250,7,45,49],
		[-292,8,3,-314,8,34,50],
		[-278,13,18,-281,21,125,54],
		[4,8,-75,-20,9,-142,42],
		[-4,6,-226,18,8,-284,45],
		[-10,5,-257,-24,7,-307,44],
		[0,10,-278,0,22,-364,57],
		[-14,4,-192,-27,6,-214,40],
		[11,5,-319,25,7,-333,37],
		[-3,7,-344,10,14,-452,52],
	]
	for i in views.size():
		var v:Array=views[i]
		camera.fov=v[6]
		camera.look_at_from_position(Vector3(v[0],v[1],v[2]),Vector3(v[3],v[4],v[5]))
		await waiting(5)
		await capture("%02d-bank"%i)
		print("EYE ",i," ",camera.global_position," ",-camera.basis.z," ",camera.fov)
	print("PASS banks shots=",shots)
	quit()

# Make small end-credit photographs from the actual runtime environment.
# An ordinary steered lap reaches the composition before UI and actors hide.
func photograph() -> void:
	var r=flight.race
	var target:=scenario.to_float()
	if not scenario.is_valid_float() or target<0. or target>=r.route.length:
		push_error("Pass a valid position in course metres for --scenario")
		quit(1)
		return
	r.laps=1
	flight.prepare_run()
	r.start()
	for tick in 8000:
		flight.advance(DT,r.pilot(),false)
		if r.recoveries or r.distance>=target:break
		if tick%180==0:await process_frame
	if r.recoveries or r.distance<target:
		push_error("Could not reach desired location")
		quit(1)
		return
	flight.hud.hide()
	# Reflection layers also contain the water itself. Only hide the two
	# timing shaders when taking the travel album photographs.
	for unit:MeshInstance3D in flight.world.find_children("*","MeshInstance3D",true,false):
		var mat:=unit.material_override as ShaderMaterial
		if mat and mat.shader and mat.shader.resource_path in ["res://regions/gilding.gdshader","res://cinder/wings.gdshader"]:
			unit.hide()
	flight.body.hide()
	flight.airflow.hide()
	flight.ghost.hide()
	for trail in flight.ribbons:trail.hide()
	await waiting(6)
	var photo:=root.get_texture().get_image()
	if not photo or photo.get_width()<480 or photo.get_width()*9!=photo.get_height()*16:
		push_error("Expected a 16 by 9 source photograph")
		quit(1)
		return
	photo.resize(480,270,Image.INTERPOLATE_LANCZOS)
	if photo.save_jpg(output.path_join(course+".jpg"),.965)!=OK:
		quit(1)
		return
	print("PASS postcard ",course," at ",r.distance," m")
	quit()

func ghost_lap() -> void:
	var r = flight.race
	press(KEY_ENTER)
	for tick in 8000:
		flight.advance(DT,r.pilot(true),r.countdown<.12 and (r.elapsed<4. or fmod(r.elapsed,7.)<2.3))
		if tick % 160==0: await process_frame
		if r.finished: break
	assert(r.finished and not r.recoveries)
	var previous = flight.pace.current
	flight.pace.current = preload("res://tour/replay.gd").new()
	r.best = r.elapsed
	press(KEY_R)
	flight.pace.prior = previous
	var captured := false
	for tick in 9000:
		flight.advance(DT,r.pilot(),false)
		if tick == 239 or tick==308 or tick==400:
			await capture("%03d-ghost"%tick)
			if flight.ghost.visible: captured = true
		if flight.hud.delta_time>2.17 and shots<7: await capture("delta-%d"%tick)
		if tick%160==0: await process_frame
		if r.finished: break
	assert(captured and r.finished and not r.recoveries)
	await capture("result")
	print("PASS ghost shots=",shots," worst=",flight.pace.worst)
	quit()

func audition() -> void:
	# Visit each model via the same choice command as the game.
	press(KEY_C)
	start_mix()
	for frame in 60*flight.Profile.GUARDIANS.size():
		for subframe in 2:
			var next:bool=subframe==0 and frame%60==9
			sound_tick(Vector2.ZERO,false,KEY_RIGHT if next else KEY_NONE)
		await capture("flight-%04d"%frame)
	mix.close()
	cues.close()
	print("PASS audition shots=",shots)
	quit()

# The same physical inputs work with both the archived and current packages.
# No teleport, resource refill, altered collision or reward injection.
func drift_lap() -> void:
	var r = flight.race
	var movie := mode in ["movie","audio"]
	var turns := [[82,1,72],[544,1,20],[976,-1,40],[1660,1,60],[2015,-1,32],[3040,1,65]]
	var moments := {8:"fold",17:"sky",27:"skyline",36:"gold",48:"gold-flight",56:"purple",67:"full",77:"release",85:"exit",96:"coast"}
	var turn := 0
	var step := -1
	var frames := 0
	r.laps = 1
	if scenario=="drift-pad":flight.pad.claim(79)
	if scenario=="drift-quiet":flight.hud.reduced_motion=true
	flight.prepare_run()
	if movie:start_mix()
	else:await capture("00-ready")
	for tick in 9000:
		if tick==150:r.start()
		if not movie and tick%18==0 and r.distance>=959. and r.distance<976.:
			await capture("02-00-bend-%04d"%int(r.distance))
		if not movie and tick%24==0 and r.distance>=1280. and r.distance<1297.:
			await capture("02-90-long-%04d"%int(r.distance))
		if not movie and turn==1 and tick%30==0 and r.distance>=508. and r.distance<540.:
			await capture("01-00-approach-%04d"%int(r.distance))
		if turn<turns.size() and step<0 and r.distance>=turns[turn][0]:
			step=0
			print("TURN ",turn+1," frame=",frames," t=",r.elapsed," m=",r.distance," speed=",r.speed)
		var brake:bool=step>=0 and step<turns[turn][2]
		var stick:Vector2=r.pilot() if r.running else Vector2.ZERO
		if brake and step<5:stick.x=turns[turn][1]*.58
		elif step>=0 and step==turns[turn][2]:print("RELEASE ",turn+1," frame=",frames," stick=",stick)
		if flight.phone:
			if scenario=="drift-min":
				flight.touch.thumb=flight.touch.area*Vector2(.326,.83)
			if scenario=="drift-edge":
				flight.touch.thumb=flight.touch.area*Vector2(.43,.79)
			flight.touch.stick=stick
			flight.touch.brake=brake
		if movie:sound_tick(stick,false,KEY_NONE,brake)
		else:flight.advance(DT,stick,false,brake)
		if step>=0:
			step+=1
			if step in moments or (step==1 and not movie):
				if not movie and (turn==0 or step in [17,36,56,77]):
					await capture("%02d-%02d-%s"%[turn+1,step,moments.get(step,"entry")])
				print("SAMPLE ",turn+1," ",step," ",r.elapsed," ",r.speed," ",r.pos," ",r.direction," ",r.boosting)
			if step>=turns[turn][2]+32:
				turn+=1
				step= -1
		if r.recoveries:
			push_error("Recovery during drift at gate "+str(r.index))
			quit(1)
			return
		if tick%2==1:
			if movie:await capture("flight-%04d"%frames)
			elif tick%60==59:await process_frame
			frames+=1
			if r.finished:break
	if movie:
		for i in 90:
			for j in 2:sound_tick(Vector2.ZERO,false)
			await capture("flight-%04d"%(frames+i))
		mix.close()
		cues.close()
	else:
		await waiting(3)
		await capture("99-finish")
	print("DRIFT count=",r.drift.count," full=",r.drift.max_charges)
	if r.drift.count!=turns.size() or r.drift.max_charges!=3:
		push_error("Incorrect drift rewards")
		quit(1)
		return
	if not r.finished or r.index!=r.route.gates.size() or turn!=turns.size():
		quit(1)
		return
	print("PASS ",mode," shots=",shots," lap=",r.elapsed," recoveries=",r.recoveries," gates=",r.index)
	quit()

func race_lap() -> void:
	var r = flight.race
	var movie := mode in ["movie","audio"]
	var n := 72 if mode == "series" else 27
	var frames := 0
	var next := 0
	var tq := 2 if movie else 30
	r.laps = 1
	var skill := scenario in ["tour","victory","skill"]
	flight.prepare_run()
	if movie:
		start_mix()
		for i in 75:
			for j in 2: sound_tick(Vector2.ZERO,false)
			await capture("flight-%04d"%frames)
			frames += 1
	else: await capture("000-ready")
	r.start()
	while frames < 4300:
		for j in tq:
			var boost: bool = movie and r.countdown <= 0. and (fmod(r.elapsed+10.1,13.6)<2.2 or r.distance>r.route.length-173.)
			if skill:
				boost = r.pilot_boost()
			var stick: Vector2 = r.pilot(skill) if r.running else Vector2.ZERO
			if movie: sound_tick(stick,boost)
			else: flight.advance(DT,stick,boost)
			if not movie and next < n and r.countdown<=0. and r.distance>=r.route.length*next/n:
				await capture("%03d-%04d"%[next+1,r.distance])
				print("SHOT ",next+1," ",r.distance," ",r.index," ",r.pos)
				next += 1
			if r.recoveries:
				push_error("Recovery at gate "+str(r.index))
				quit(1)
				return
		if movie: await capture("flight-%04d"%frames)
		else: await process_frame
		frames += 1
		if r.finished: break
	var tail:=90 if movie else 39
	if movie and flight.victory.visible: tail+=ceili(flight.victory.duration()*30.)
	for i in tail:
		for j in 2:
			if movie: sound_tick(Vector2.ZERO,false)
			else: flight.advance(DT,Vector2.ZERO,false)
		if movie: await capture("flight-%04d"%(frames+i))
	if movie:
		mix.close()
		cues.close()
	else: await capture("099-finish")
	if not r.finished or r.index!=r.route.gates.size() or (not movie and next != n):
		quit(1)
		return
	if r.touring and skill and r.goals.mask(r)!=7:
		push_error("Missed tour stars in "+course)
		quit(1)
		return
	print("PASS ",mode," shots=",shots," lap=",r.elapsed," recoveries=",r.recoveries," gates=",r.index)
	quit()
