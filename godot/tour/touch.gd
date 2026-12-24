extends RefCounted

# DisplayServer gives the safe area in physical pixels, while input events
# arrive in stretched canvas coordinates. Layout and hit-testing share this
# transform. A landscape playfield has at most 340 logical rows.
const REACH:=38.
const DEAD_ZONE:=.08
const HIT:=46.
var boxes:Dictionary={}
var origin:=Vector2.ZERO
var area:=Vector2.ZERO
var center:=Vector2.ZERO
var unit:=1.
var portrait:=false
var stick:=Vector2.ZERO
var boost:=false
var brake:=false
var thumb:=Vector2.ZERO
var pressed:Key=KEY_NONE
var _stick_id:= -1
var _pedal_id:= -1
var _tap_id:= -1
var _tap_page:=-1
var _page:= -1

func clear() -> void:
	_stick_id= -1
	_pedal_id= -1
	_tap_id= -1
	stick=Vector2.ZERO
	thumb=center
	boost=false
	brake=false
	pressed=KEY_NONE

func screen(p:Vector2) -> Vector2:
	return origin+p*unit

func fit(game,view:Vector2,pixels:Vector2,safe:Rect2) -> void:
	if pixels.x<=0. or pixels.y<=0. or view.x<=0. or view.y<=0.:return
	var bounds:=Rect2(Vector2.ZERO,pixels)
	var inset:=bounds.intersection(safe)
	if inset.size.x<1. or inset.size.y<1.:inset=bounds
	origin=inset.position*view/pixels
	var canvas:=inset.size*view/pixels
	unit=canvas.y/minf(340.,inset.size.y)
	area=canvas/unit
	portrait=area.x<448. or area.y<268.
	center=Vector2(74.,area.y-75.)
	_page= -1
	refresh(game)

func put(key:Key,x:float,y:float,w:float,h:=HIT) -> void:
	boxes[key]=Rect2(x,y,w,h)

func refresh(game) -> void:
	var r=game.race
	var page:=0
	if portrait:page=1
	elif game.victory.visible:page=2
	elif game.dressing:page=3
	elif r.paused:page=4
	elif r.running:page=5
	elif r.finished:page=6
	elif r.touring:page=7
	else:page=8
	# Completing the tour also exposes the album on the result and home pages.
	if page>=6 and game.victory.complete(game.profile):page+=10
	if page==_page:return
	_page=page
	clear()
	boxes.clear()
	var w:=area.x
	var h:=area.y
	var b:=h-54.
	match page:
		1:return
		2:put(KEY_ENTER,w-115.,6.,107.)
		3:
			put(KEY_LEFT,9.,b,HIT)
			put(KEY_RIGHT,60.,b,HIT)
			put(KEY_TAB,114.,b,84.)
			put(KEY_ESCAPE,w-176.,b,68.)
			put(KEY_ENTER,w-100.,b,91.)
			for i in 3:put(KEY_1+i,9.,h*.5-68.+i*49.,minf(w*.46,218.))
		4:
			put(KEY_M,9.,6.,87.)
			put(KEY_V,103.,6.,118.)
			put(KEY_BACKSPACE,9.,b,94.)
			put(KEY_R,111.,b,94.)
			put(KEY_ESCAPE,w-121.,b,112.)
		5:
			put(KEY_ESCAPE,w-54.,6.,HIT)
			put(KEY_SHIFT,w-156.,h-80.,61.,61.)
			put(KEY_SPACE,w-88.,h-101.,77.,77.)
		_:
			if page>=10:put(KEY_J,w-161.,6.,72.)
			if r.finished:
				put(KEY_C,9.,6.,74.)
				put(KEY_ESCAPE,9.,b,93.)
				put(KEY_R,109.,b,94.)
			else:
				put(KEY_T,9.,6.,96.)
				put(KEY_C,111.,6.,74.)
				put(KEY_G,191.,6.,95.)
				put(KEY_LEFT,9.,b,HIT)
				put(KEY_RIGHT,60.,b,HIT)
				if not r.touring:put(KEY_TAB,114.,b,98.)
			put(KEY_ENTER,w-121.,b,112.)

func hit(p:Vector2) -> Key:
	for k in boxes:
		if boxes[k].has_point(p):return k
	return KEY_NONE

func steer(point:Vector2) -> void:
	var delta:=(point-thumb)*Vector2(1,-1)/REACH
	var power:=clampf((delta.length()-DEAD_ZONE)/(1.-DEAD_ZONE),0.,1.)
	stick=delta.normalized()*power

func pedal(key:Key) -> void:
	boost=key==KEY_SPACE
	brake=key==KEY_SHIFT

func read(e:InputEvent,game) -> Key:
	if portrait:return KEY_NONE
	var id:int=e.index
	var p:Vector2=(e.position-origin)/unit
	if e is InputEventScreenDrag:
		if id==_stick_id:steer(p)
		elif id==_pedal_id:pedal(hit(p))
		return KEY_NONE
	refresh(game)
	if e.pressed and not e.canceled:
		var target:=hit(p)
		if _page==5 and target==KEY_NONE and _stick_id<0 and p.x>=0. and p.x<area.x*.44 and p.y>area.y*.41 and p.y<area.y:
			_stick_id=id
			thumb=p.clamp(Vector2(44.,area.y*.41),Vector2(area.x*.44,area.y-44.))
			steer(p)
		elif target in [KEY_SPACE,KEY_SHIFT]:
			if _pedal_id<0:
				_pedal_id=id
				pedal(target)
		elif target!=KEY_NONE and _tap_id<0:
			_tap_id=id
			_tap_page=_page
			pressed=target
		return KEY_NONE
	if e.canceled and id in [_stick_id,_pedal_id]: game.race.drift.cancel()
	if id==_stick_id:
		_stick_id= -1
		thumb=center
		stick=Vector2.ZERO
	elif id==_pedal_id:
		_pedal_id= -1
		pedal(KEY_NONE)
	elif id==_tap_id:
		var cmd:=pressed
		_tap_id= -1
		pressed=KEY_NONE
		if not e.canceled and _tap_page==_page and hit(p)==cmd:return cmd
	return KEY_NONE
