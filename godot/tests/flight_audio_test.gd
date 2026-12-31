extends SceneTree

# Synthetic controls drive the real scene. Only the explicitly silent driver
# may mix a signal in tests. No user save files and no OS-level input.
const DT:=1./60.
const Game=preload("res://main.tscn")
var game
var s
var errors:=0
var tally:Dictionary={}

func _initialize() -> void:
	run.call_deferred()

func expect(ok:bool,why:String) -> void:
	if not ok:
		if errors<12:printerr("FAIL ",why)
		errors+=1

func count(id:String) -> int:
	return tally.get(id,0)

func tick(stick:=Vector2.ZERO,gas:=false,brake:=false) -> void:
	game.advance(DT,stick,gas,brake)
	for id in s.events:
		tally[id]=count(id)+1

func controls() -> void:
	var r=game.race
	for i in 10:tick()
	expect(s.loops.eldorado.playing and not s.wind.playing,"only the place before start")
	game.notification(NOTIFICATION_APPLICATION_FOCUS_OUT)
	expect(s.loops.eldorado.stream_paused,"silence background menu")
	game.notification(NOTIFICATION_APPLICATION_FOCUS_IN)
	expect(not s.loops.eldorado.stream_paused,"resume active menu")
	game.command(KEY_C)
	game.command(KEY_RIGHT)
	expect(s.clips.call_phoenix.playing,"phoenix preview")
	game.command(KEY_RIGHT)
	expect(s.clips.call_tiger.playing and not s.clips.call_phoenix.playing,"one preview voice")
	game.command(KEY_M)
	expect(s.muted and not s.clips.call_tiger.playing,"mute preview from selection")
	game.command(KEY_M)
	game.command(KEY_RIGHT)
	expect(not s.muted and s.clips.has("call_azure") and s.clips.call_azure.playing,"azure dragon preview")
	game.command(KEY_RIGHT)
	expect(s.clips.call_dragon.playing and not s.clips.call_azure.playing,"wrap back to sun drake preview")
	game.command(KEY_ESCAPE)
	expect(not s.clips.call_dragon.playing,"cancel stops preview")
	tick()
	expect(s.loops.eldorado.playing,"ambience on unmute")
	game.command(KEY_ENTER)
	expect(s.loops.eldorado.playing,"keep harbour ambience through countdown")
	for i in 180:tick()
	expect(count("count")==3 and count("go")==1,"3-2-1 go")
	expect(count("boost")==0 and count("gate")==0,"no false start")
	for i in 48:tick(r.pilot())
	var base:float=s.wind.volume_db
	var pitch:float=s.wind.pitch_scale
	for i in 75:tick(r.pilot(),true)
	expect(s.wind.volume_db>base and s.wind.pitch_scale>pitch and s.loops.rush.playing,"faster air")
	expect(count("boost")==1,"hold boost")
	for t in 4:
		tick(r.pilot(),false)
		tick(r.pilot(),true)
	expect(count("boost")==1,"no repeated transient on rapid boost taps")
	game.command(KEY_ESCAPE)
	expect(r.paused and s.wind.stream_paused and game.music.stream_paused,"pause")
	var before:float=r.elapsed
	game.advance(DT,Vector2.ZERO,true)
	expect(r.elapsed==before,"pause time")
	game.command(KEY_M)
	expect(s.muted and not s.wind.playing,"paused mute stops effects")
	game.command(KEY_ESCAPE)
	for i in 30:tick(r.pilot(),true)
	expect(not s.wind.playing and game.music.stream_paused,"mute survives resume")
	for sound in s.clips.values():expect(not sound.playing,"no leftover cue")
	game.command(KEY_M)
	tick(r.pilot(),true)
	expect(not s.muted and s.wind.playing and count("boost")==1,"no stale boost on unmute")
	for i in 44:tick(r.pilot(),false,true)
	expect(count("brake")==1,"braking onset")
	expect(s.clips.boost.volume_db< -36.,"boost recedes during braking")
	r.recover()
	tick()
	expect(count("fold")==1,"recover cue")
	game.command(KEY_R)
	expect(not s.clips.fold.playing,"restart stops old cue")
	for i in 3:tick()
	expect(count("count")==4,"restart countdown")
	game.command(KEY_ESCAPE)
	game.command(KEY_BACKSPACE)
	expect(not s.wind.playing and not game.music.playing,"abandon")
	expect(s.Places.water_level("eldorado",Vector3(0,3.,-30))>.4 and s.Places.water_level("eldorado",Vector3(0,46.,-30))==0.,"skim depth")
	for id in ["frost","lava","dunes","meadow","whale"]:
		expect(s.Places.water_level(id,Vector3.ZERO)==0.,"dry "+id)
	expect(s.Places.water_level("falls",Vector3(-41,228,-61))>.4 and s.Places.water_level("falls",Vector3(400,228,-61))==0.,"waterway height")
	game.command(KEY_T)

func free_laps() -> void:
	game.command(KEY_T)
	game.select_course("eldorado")
	game.command(KEY_ENTER)
	tally.clear()
	var r=game.race
	for i in 18300:
		tick(r.pilot())
		if r.finished or r.recoveries:break
		if i%450==0:await process_frame
	expect(r.finished and not r.recoveries and r.lap_times.size()==3,"three laps")
	expect(count("lap")==2 and count("finish")==1,"one cheer per lap")
	expect(count("gate")==3*(r.route.gates.size()-1),"lap transition gate")
	expect(count("charge")==0 and count("bead")==0,"free flight without tour rewards")
	print("FREE MIX laps=",count("lap")," finish=",count("finish")," gates=",count("gate"))

func race_test(i:int) -> void:
	var r=game.race
	var id:String=game.Profile.IDS[i]
	expect(r.route.id==id and s.loops.has(id),"ambience "+id)
	expect(s.loops.size()<=6,"bounded loop count")
	if i:expect(not s.loops.has(game.Profile.IDS[i-1]),"old course released")
	game.command(KEY_C)
	game.command(KEY_RIGHT)
	game.command(KEY_ENTER)
	game.command(KEY_ENTER)
	tally.clear()
	var peak_water:=0.
	var closest:=0.
	var farthest:=1.
	var last_stroke:float=game.body.wing_stroke
	var max_lr:=0.
	var voice:String=s.species(game.body.id)
	for k in 7900:
		tick(r.pilot(true),r.pilot_boost())
		for event in s.events:
			if event.begins_with(voice+"_"):expect(game.body.wing_stroke<last_stroke and not r.braking,"downstroke only")
		last_stroke=game.body.wing_stroke
		if s.loops.has("spray"):peak_water=maxf(peak_water,s.loops.spray.volume_linear)
		closest=maxf(closest,s.nearby)
		farthest=minf(farthest,s.nearby)
		max_lr=maxf(max_lr,absf(s.scene_pan.pan))
		if k%340==0:await process_frame
		if r.finished or r.recoveries:break
	var beat:=count(voice+"_a")+count(voice+"_b")
	expect(r.finished and not r.recoveries and r.goals.mask(r)==7,"unchanged course "+id)
	expect(beat>=9 and beat<=112,"flaps "+id)
	expect(count("count")==3 and count("go")==1,"start "+id)
	expect(count("gate")==r.route.gates.size()-1,"only valid gates "+id)
	expect(count("bead")==2 and count("charge")==1,"single recharge "+id)
	expect(count("finish")==1 and count("lap")==0,"finish "+id)
	expect(closest>.45 and farthest<.25,"audible pass "+id)
	if id=="whale":expect(max_lr>.25,"passing whale pan")
	if id=="fjord":expect(peak_water>.01,"fjord spray")
	for j in 60:tick()
	expect(count("finish")==1,"no repeated finish")
	print("MIX ",id," ",voice," strokes=",beat," gates=",count("gate")," charge=",count("charge")," near=",snappedf(closest,.01)," pan=",snappedf(max_lr,.01)," water=",snappedf(peak_water,.01)," time=",r.elapsed)
	if game.victory.visible:game.command(KEY_ENTER)
	if i<game.Profile.IDS.size()-1:game.command(KEY_ENTER)

func run() -> void:
	if AudioServer.get_driver_name()!="Dummy":
		printerr("FAIL only silent audio allowed")
		quit(1)
		return
	game=Game.instantiate()
	game.initial_course="eldorado"
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	if not "sound" in game:
		printerr("FAIL flight sound engine missing")
		game.free()
		quit(1)
		return
	s=game.sound
	expect(not game.race.save_enabled,"no player files")
	s.output=true
	controls()
	s.output=false
	var courses:int=game.Profile.IDS.size()
	for i in courses:
		await race_test(i)
		if errors>0:break
	expect(game.profile.total()==3*courses,"all tour stars")
	if not errors:await free_laps()
	game.music.stop()
	game.music.stream=null
	game.free()
	await create_timer(.37).timeout
	if not errors:print("PASS Sound signals, wings, spatial beds, water, mute and tour")
	quit(int(errors>0))
