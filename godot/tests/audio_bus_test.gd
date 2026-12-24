extends SceneTree

# Read only the engine's output bus under the non-rendering Dummy driver.
# Advance one physics step per actual 1/60 s of the mix, regardless of CPU speed.
const Game=preload("res://main.tscn")
const DT:=1./60.
const END:=600
var frames:=0
var tick:=0
var peak:=0.
var loudest:=[0.,0.,0.,0.,0.]
var energy:=[0.,0.,0.,0.,0.]
var samples:=[0,0,0,0,0]

func _initialize() -> void:
	run.call_deferred()

func check(frames_in:PackedVector2Array,hz:int) -> void:
	for pair in frames_in:
		var time:=float(frames)/hz
		var span:= -1
		if time>.4 and time<1.85:span=0
		if time>2.45 and time<3.4:span=1
		if time>4. and time<6.:span=2
		if time>6.75 and time<7.65:span=3
		if time>8.2 and time<9.9:span=4
		var v:=maxf(absf(pair.x),absf(pair.y))
		peak=maxf(peak,v)
		if span>=0:
			energy[span]+=pair.length_squared()*.5
			loudest[span]=maxf(loudest[span],v)
			samples[span]+=1
		frames+=1

func run() -> void:
	if DisplayServer.get_name()!="headless" or AudioServer.get_driver_name()!="Dummy":
		printerr("FAIL test requires isolated headless Dummy")
		quit(1)
		return
	var folder:=OS.get_cmdline_user_args()[0]
	var game=Game.instantiate()
	game.initial_course="fjord"
	game.qa=true
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	game.sound.output=true
	game.touring=true
	game.select_course("fjord")
	var tap:=AudioEffectCapture.new()
	tap.buffer_length=2.
	var index:=AudioServer.get_bus_effect_count(0)
	AudioServer.add_bus_effect(0,tap)
	var hz:=int(AudioServer.get_mix_rate())
	var handle:=FileAccess.open(folder.path_join("audio-bus.f32"),FileAccess.WRITE)
	var started:=Time.get_ticks_msec()
	game.command(KEY_ENTER)
	while tick<END and Time.get_ticks_msec()-started<23000:
		await process_frame
		var count:=tap.get_frames_available()
		if count==0:continue
		var block:=tap.get_buffer(count)
		handle.store_buffer(block.to_byte_array())
		check(block,hz)
		while tick<END and (tick+1)*hz<=frames*60:
			if tick==120 or tick==210:game.command(KEY_ESCAPE)
			if tick==378 or tick==468:game.command(KEY_M)
			game.advance(DT,game.race.pilot(true),game.race.pilot_boost())
			tick+=1
	handle.close()
	var lost:=tap.get_discarded_frames()
	AudioServer.remove_bus_effect(0,index)
	game.free()
	var levels:=[]
	var ok:=tick==END and lost==0 and is_finite(peak) and peak<.99 and peak>.01
	for i in 5:
		var rms:=sqrt(energy[i]/maxf(1.,samples[i]))
		levels.append(snappedf(linear_to_db(maxf(.0000001,rms)),.1))
		ok=ok and samples[i]>hz*.6 and (loudest[i]<.00001 if i in [1,3] else rms>.00035)
	print("BUS ",hz," Hz peak=",snappedf(peak,.0001)," rms_db=",levels," discarded=",lost," samples=",frames)
	if ok:print("PASS actual stereo output, pause, mute, resume under Dummy")
	else:printerr("FAIL output levels or synchronization")
	quit(int(not ok))
