extends Node

# All players read local recordings. The game state is observed only after
# the 60 Hz collision, gate and animation updates have settled for a step.
const Places=preload("res://tour/sound_locations.gd")
const LIBRARY:="res://art/flight/"
const CUES:=["count","go","boost","gate","bead","charge","brake","lap","finish","fold","latch"]
const CREATURES:={"sunrise-dragon":"dragon","ember-phoenix":"phoenix","storm-white-tiger":"tiger","azure-dragon":"azure"}
var clips:Dictionary={}
var loops:Dictionary={}
var events:Array[String]=[]
var wind:AudioStreamPlayer
var scene_pan:AudioEffectPanner
var bank_pan:AudioEffectPanner
var nearby:=0.
var muted:=false
var output:=false
var _paused:=false
var _course:=""
var _count:=0
var _gate:=0
var _lap:=0
var _recoveries:=0
var _chain:=0
var _paid:=false
var _braking:=false
var _boosting:=false
var _boost_gap:=0.
var _brake_gap:=0.
var _wing_wait:=0.
var _last_stroke:=0.
var _stroke_no:=0
var _duck:=0.

func _ready() -> void:
	scene_pan=AudioServer.get_bus_effect(AudioServer.get_bus_index("Scenery"),0)
	bank_pan=AudioServer.get_bus_effect(AudioServer.get_bus_index("Slipstream"),0)
	for key in CUES:clips[key]=player(key,false)
	for animal in CREATURES.values():
		for key in ["call_"+animal,animal+"_a",animal+"_b"]:clips[key]=player(key,false)

func player(key:String,loop:bool,bus:StringName=&"Master") -> AudioStreamPlayer:
	var voice:=AudioStreamPlayer.new()
	voice.name=key
	voice.bus=bus
	voice.volume_db= -80.
	voice.stream=load(LIBRARY+key+(".ogg" if loop else ".wav"))
	if loop:voice.stream.loop=true
	add_child(voice)
	return voice

func reset(id:String) -> void:
	for sound in clips.values():sound.stop()
	# Carry the same location through the menu, countdown and restart.
	for key in loops:
		if key==id:continue
		var sound:AudioStreamPlayer=loops[key]
		sound.stop()
		sound.volume_db= -80.
	if id!=_course:
		for sound in loops.values():sound.free()
		loops.clear()
		_course=id
		wind=player("breeze",true)
		loops.breeze=wind
		loops.rush=player("rush",true,&"Slipstream")
		loops.buffet=player("buffet",true,&"Slipstream")
		loops[id]=player(id,true,&"Scenery")
		if id in Places.WET:loops.spray=player("spray",true)
		if id in ["eldorado","fjord"]:loops.falls=player("falls",true)
	events.clear()
	scene_pan.pan=0.
	bank_pan.pan=0.
	nearby=0.
	_count=0
	_gate=0
	_lap=0
	_recoveries=0
	_chain=0
	_paid=false
	_boosting=false
	_braking=false
	_boost_gap=0.
	_brake_gap=0.
	_wing_wait=0.
	_last_stroke=0.
	_stroke_no=0
	_duck=0.
	pause(false,muted)

func pause(held:bool,quiet:bool) -> void:
	_paused=held
	muted=quiet
	for sound in loops.values()+clips.values():
		if muted:sound.stop()
		sound.stream_paused=held
	if held or muted:events.clear()

func species(id:String) -> String:
	return CREATURES[id]

func stop_preview() -> void:
	for animal in CREATURES.values():clips["call_"+animal].stop()
	clips.latch.stop()

func preview(id:String) -> void:
	stop_preview()
	play("call_"+species(id),-10.)

func play(key:String,db:float,pitch:=1.) -> void:
	if muted or _paused:return
	var voice:AudioStreamPlayer=clips[key]
	voice.volume_db=db
	voice.pitch_scale=pitch
	events.append(key)
	if output:voice.play()

func bed(key:String,level:float,pitch:float,slew:float) -> void:
	var voice:AudioStreamPlayer=loops[key]
	var gain:=lerpf(voice.volume_linear,level,slew)
	voice.pitch_scale=pitch
	voice.volume_linear=maxf(.0001,gain)
	if not output or muted or gain<=.0004:
		if voice.playing:voice.stop()
	elif not voice.playing:
		voice.play()

func race_events(r,dt:float) -> void:
	var number:=ceili(r.countdown)
	if _count!=number:
		play("count" if number else "go",-8. if number else -6.)
		_count=number
	if r.recoveries!=_recoveries:
		play("fold",-13.,.9)
		_recoveries=r.recoveries
	if r.lap_times.size()>_lap:
		play("finish" if r.finished else "lap",-6.5)
		_lap=r.lap_times.size()
		_duck=1.
	elif r.index>_gate:
		play("gate",-11.5,1.02 if r.index%2 else .97)
	_gate=r.index
	if r.goals.paid and not _paid:
		play("charge",-7.)
		_duck=.85
	elif r.goals.chain>_chain:
		play("bead",-8.,.96 if r.goals.chain==1 else 1.09)
	_paid=r.goals.paid
	_chain=r.goals.chain
	_boost_gap=maxf(0.,_boost_gap-dt)
	_brake_gap=maxf(0.,_brake_gap-dt)
	if r.boosting and not _boosting and (_boost_gap==0. or r.drift.burst>0.):
		var strong:bool = r.launch>0. or (r.drift.burst>0. and r.drift.result=="perfect")
		play("boost",-8. if strong else -10.,1.17 if strong else 1.)
		_boost_gap=1.85
	elif not r.boosting:
		var whoosh:AudioStreamPlayer=clips.boost
		whoosh.volume_db=move_toward(whoosh.volume_db,-80.,dt*(132. if r.braking else 57.))
	if r.braking and not _braking and _brake_gap==0.:
		play("brake",-11.)
		_brake_gap=.68
	_braking=r.braking
	_boosting=r.boosting

func flap(body,flying:bool,braking:bool,dt:float) -> void:
	# The downward crossing of the animated wing, with the actual damping
	# from gliding, diving and banking. No second metronome to drift.
	var stroke:float=body.wing_stroke
	var velocity:=(_last_stroke-stroke)/maxf(.001,dt)
	_wing_wait=maxf(0.,_wing_wait-dt)
	if flying and not braking and _wing_wait==0. and _last_stroke>.105 and stroke<=.105 and velocity>.38:
		var animal:=species(body.id)
		var variant:="_a" if _stroke_no%2==0 else "_b"
		var scale:=.9 if animal=="tiger" else (1.1 if animal=="phoenix" else (.96 if animal=="azure" else 1.))
		var effort:=smoothstep(.38,2.3,velocity)
		play(animal+variant,lerpf(-16.,-6.5,effort),scale*(.93+effort*.10+(_stroke_no%3)*.018))
		_wing_wait=.44
		_stroke_no+=1
	_last_stroke=stroke

func tick(game,dt:float) -> void:
	events.clear()
	if _paused:return
	var r=game.race
	var flying:bool=r.running and r.countdown==0.
	var flow:float=game.rush
	race_events(r,dt)
	flap(game.body,flying,r.braking,dt)
	var slew:=1.-exp(-dt*11.)
	var offset:=Places.anchor(_course,game.world,r)-Vector3(r.pos)
	var radius:=445. if _course=="whale" else 248.
	var close:=202. if _course=="whale" else 44.
	nearby=1.-smoothstep(close,radius,offset.length())
	var right:Vector3=r.direction.cross(Vector3.UP).normalized()
	var side:=offset.dot(right)/maxf(36.,offset.length())
	scene_pan.pan=lerpf(scene_pan.pan,side*nearby*.65,slew)
	bank_pan.pan=lerpf(bank_pan.pan,clampf(-game.bank*.6,-.56,.56),slew)
	_duck=move_toward(_duck,0.,dt*1.14)
	var room:=1.-.45*_duck
	var intensity:float=(.13+.26*nearby) if flying else (.16 if r.running else .11)
	if _course=="whale":intensity=nearby*(.52 if flying else .19)
	if _course=="lava":intensity+=.12*(1.-smoothstep(20.,94.,r.pos.y))
	if _course=="falls":intensity*=.75
	if _course=="forest":intensity*=1.-.6*smoothstep(86.,267.,r.pos.y)
	if _course=="lantern":intensity*=1.-.54*smoothstep(14.,58.,r.pos.y)
	if _course=="meadow":intensity*=.35+.8*nearby
	var radial:float=offset.normalized().dot(r.direction)
	bed(_course,intensity*room,1.+.06*radial*nearby,slew)
	if _course in ["eldorado","fjord"]:
		bed("falls",Places.cascade(_course,r.pos)*.34*room,1.,slew)
	if loops.has("spray"):
		var wet:=Places.water_level(_course,r.pos) if flying else 0.
		bed("spray",wet*(.17+.35*flow)*room,1.06+.31*flow,slew)
	var dive:=smoothstep(.1,.65,-r.direction.y)
	var bank:=absf(game.bank) if flying else 0.
	var pressure:float=smoothstep(.3,.99,flow)*.35+dive*.19
	if _course=="whale":
		pressure+=.21*smoothstep(1850.,2260.,r.distance)*(1.-smoothstep(2660.,3010.,r.distance))
	bed("breeze",(.14+.16*flow)*room if flying else 0.,.8+.34*flow,slew)
	bed("rush",pressure*room if flying else 0.,.91+.18*flow+.14*dive,slew)
	bed("buffet",bank*(.13+.19*flow)*room,.88+.31*bank,slew)
