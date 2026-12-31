extends RefCounted

# DisplayServer gives the safe area in physical pixels, while input events
# arrive in stretched canvas coordinates. Layout and hit-testing share this
# transform. A landscape playfield has at most 340 logical rows.
const REACH:=38.
const DEAD_ZONE:=.08
const HIT:=46.
const PEDAL_HALO:=6.
const PEDAL_GRACE:=22.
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
var _stick_anchor:=Vector2.ZERO
var _boost_id:= -1
var _brake_id:= -1
var _tap_id:= -1
var _tap_page:=-1
var _page:= -1

func clear() -> void:
	_stick_id= -1
	_boost_id= -1
	_brake_id= -1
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
	if page>=6 and game.victory.can_replay(game.profile):page+=10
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
			put(KEY_SHIFT,w-169.,h-80.,68.,68.)
			put(KEY_SPACE,w-87.,h-102.,76.,76.)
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
	var delta:=(point-_stick_anchor)*Vector2(1,-1)/REACH
	var power:=clampf((delta.length()-DEAD_ZONE)/(1.-DEAD_ZONE),0.,1.)
	stick=delta.normalized()*power

func _pedal_hit(p:Vector2) -> Key:
	for k in [KEY_SHIFT,KEY_SPACE]:
		if boxes.has(k) and boxes[k].has_point(p):return k
	for k in [KEY_SHIFT,KEY_SPACE]:
		if boxes.has(k) and boxes[k].grow(PEDAL_HALO).has_point(p):return k
	return KEY_NONE

func _sync_pedals() -> void:
	boost=_boost_id>=0
	brake=_brake_id>=0

func _drag_pedal(id:int,p:Vector2) -> void:
	if id==_boost_id:
		if boxes.has(KEY_SHIFT) and boxes[KEY_SHIFT].has_point(p) and _brake_id<0:
			_boost_id= -1
			_brake_id=id
		elif not boxes.has(KEY_SPACE) or not boxes[KEY_SPACE].grow(PEDAL_GRACE).has_point(p):
			_boost_id= -1
		_sync_pedals()
	elif id==_brake_id:
		if boxes.has(KEY_SPACE) and boxes[KEY_SPACE].has_point(p) and _boost_id<0:
			_brake_id= -1
			_boost_id=id
		elif not boxes.has(KEY_SHIFT) or not boxes[KEY_SHIFT].grow(PEDAL_GRACE).has_point(p):
			_brake_id= -1
		_sync_pedals()

func read(e:InputEvent,game,clockwise:=false) -> Key:
	if portrait:return KEY_NONE
	var id:int=e.index
	var p:Vector2=(e.position-origin)/unit
	# Web normalizes touches to the transformed canvas bounds. Undo the
	# quarter turn in unit coordinates before testing buttons or dragging.
	if clockwise:
		var uv:=p/area
		p=Vector2(uv.y,1.-uv.x)*area
	if e is InputEventScreenDrag:
		if id==_stick_id:steer(p)
		elif id==_boost_id or id==_brake_id:_drag_pedal(id,p)
		return KEY_NONE
	refresh(game)
	if e.pressed and not e.canceled:
		var target:=hit(p)
		var pedal_target:=_pedal_hit(p) if _page==5 and target==KEY_NONE else (target if target in [KEY_SPACE,KEY_SHIFT] else KEY_NONE)
		if _page==5 and target==KEY_NONE and pedal_target==KEY_NONE and _stick_id<0 \
				and p.x>=0. and p.x<area.x*.46 and p.y>=area.y*.28 and p.y<area.y:
			_stick_id=id
			# Keep the drawn pad inside the safe area without moving the input origin.
			_stick_anchor=p
			thumb=p.clamp(Vector2(44.,maxf(96.,area.y*.32)),Vector2(area.x*.46,area.y-44.))
			steer(p)
		elif pedal_target==KEY_SPACE:
			if _boost_id<0:
				_boost_id=id
				_sync_pedals()
		elif pedal_target==KEY_SHIFT:
			if _brake_id<0:
				_brake_id=id
				_sync_pedals()
		elif target!=KEY_NONE and _tap_id<0:
			_tap_id=id
			_tap_page=_page
			pressed=target
		return KEY_NONE
	if e.canceled and id in [_stick_id,_brake_id]: game.race.drift.cancel()
	if id==_stick_id:
		_stick_id= -1
		thumb=center
		stick=Vector2.ZERO
	elif id==_boost_id:
		_boost_id= -1
		_sync_pedals()
	elif id==_brake_id:
		_brake_id= -1
		_sync_pedals()
	elif id==_tap_id:
		var cmd:=pressed
		_tap_id= -1
		pressed=KEY_NONE
		if not e.canceled and _tap_page==_page and hit(p)==cmd:return cmd
	return KEY_NONE
