extends RefCounted

# Standard Godot button positions. Keep analog steering and digital menu
# gestures separate, so holding a turn never skips a course on landing.
const DEAD_ZONE:=.18
const PS_LABELS:={"A":"×","B":"○","X":"□","Y":"△","LB":"L1","RB":"R1","LT":"L2","RT":"R2","VIEW":"공유","START":"옵션"}
const LABELS:={"T":"Y","C":"X","G":"LB","J":"VIEW","ENTER":"A","R":"Y","ESC":"B","TAB":"RB",
	"BACKSPACE":"B","V":"RB","M":"LB","F11":"VIEW","SPACE":"RT","SHIFT":"LT","1":"X","2":"Y","3":"LB"}
var active:=false
var device:=-1
var sony:=false
var brake:=false
var boost:=false
var _lever:=Vector2.ZERO
var _arrows:=0
var _flick:=false

func clear() -> void:
	_lever=Vector2.ZERO
	_arrows=0
	_flick=false
	brake=false
	boost=false

func release() -> void:
	clear()
	device= -1
	active=false
	sony=false

func claim(id:int) -> void:
	if active and id==device:return
	clear()
	device=id
	active=true
	var name:=Input.get_joy_name(device).to_lower() if device in Input.get_connected_joypads() else ""
	sony="dualsense" in name or "dualshock" in name or "ps4" in name or "ps5" in name or "playstation" in name

func stick() -> Vector2:
	if _arrows:
		var x:=int(bool(_arrows & (1<<JOY_BUTTON_DPAD_RIGHT)))-int(bool(_arrows & (1<<JOY_BUTTON_DPAD_LEFT)))
		var y:=int(bool(_arrows & (1<<JOY_BUTTON_DPAD_UP)))-int(bool(_arrows & (1<<JOY_BUTTON_DPAD_DOWN)))
		return Vector2(x,y).limit_length()
	var amount:=_lever.length()
	if amount<=DEAD_ZONE:return Vector2.ZERO
	return _lever.normalized()*minf(1.,(amount-DEAD_ZONE)/(1.-DEAD_ZONE))

func cap(key:String,paused:=false) -> String:
	if not active:return key
	var standard:String="A" if paused and key=="ESC" else LABELS.get(key,key)
	return PS_LABELS.get(standard,standard) if sony else standard

func read(event:InputEvent,game) -> Key:
	var in_flight:bool=game.race.running and not game.race.paused
	if event is InputEventJoypadMotion:
		var axis:int=event.axis
		if axis not in [JOY_AXIS_LEFT_X,JOY_AXIS_LEFT_Y,JOY_AXIS_TRIGGER_LEFT,JOY_AXIS_TRIGGER_RIGHT]:return KEY_NONE
		var amount:float=event.axis_value
		if not active or event.device!=device:
			if absf(amount)<.34 or (active and in_flight):return KEY_NONE
			claim(event.device)
		match axis:
			JOY_AXIS_TRIGGER_LEFT:brake=amount>.32
			JOY_AXIS_TRIGGER_RIGHT:boost=amount>.32
			JOY_AXIS_LEFT_Y:_lever.y= -amount
			JOY_AXIS_LEFT_X:
				_lever.x=amount
				if absf(amount)<.32:_flick=false
				elif absf(amount)>.68 and not _flick:
					_flick=true
					if not game.race.running and not game.victory.visible:
						return KEY_RIGHT if amount>0. else KEY_LEFT
		return KEY_NONE
	if not event is InputEventJoypadButton:return KEY_NONE
	var b:int=event.button_index
	if not event.pressed:
		if event.device==device:_arrows &= ~(1<<b)
		return KEY_NONE
	if active and event.device!=device and in_flight:return KEY_NONE
	claim(event.device)
	if b in [JOY_BUTTON_DPAD_UP,JOY_BUTTON_DPAD_DOWN,JOY_BUTTON_DPAD_LEFT,JOY_BUTTON_DPAD_RIGHT]:
		_arrows|=1<<b
		if not game.race.running and not game.victory.visible:
			if b==JOY_BUTTON_DPAD_LEFT:return KEY_LEFT
			if b==JOY_BUTTON_DPAD_RIGHT:return KEY_RIGHT
		return KEY_NONE
	if game.victory.visible:
		if b in [JOY_BUTTON_A,JOY_BUTTON_B,JOY_BUTTON_START,JOY_BUTTON_BACK]:return KEY_ENTER
		return KEY_NONE
	if game.dressing:
		return {JOY_BUTTON_A:KEY_ENTER,JOY_BUTTON_START:KEY_ENTER,JOY_BUTTON_B:KEY_ESCAPE,
			JOY_BUTTON_RIGHT_SHOULDER:KEY_TAB,JOY_BUTTON_X:KEY_1,JOY_BUTTON_Y:KEY_2,
			JOY_BUTTON_LEFT_SHOULDER:KEY_3}.get(b,KEY_NONE)
	if game.race.paused:
		return {JOY_BUTTON_START:KEY_ESCAPE,JOY_BUTTON_A:KEY_ESCAPE,JOY_BUTTON_B:KEY_BACKSPACE,
			JOY_BUTTON_Y:KEY_R,JOY_BUTTON_RIGHT_SHOULDER:KEY_V,JOY_BUTTON_LEFT_SHOULDER:KEY_M,
			JOY_BUTTON_BACK:KEY_F11}.get(b,KEY_NONE)
	if in_flight:
		if b==JOY_BUTTON_START:return KEY_ESCAPE
		if b==JOY_BUTTON_LEFT_SHOULDER:return KEY_G
		return KEY_NONE
	match b:
		JOY_BUTTON_A,JOY_BUTTON_START:return KEY_ENTER
		JOY_BUTTON_B:return KEY_ESCAPE
		JOY_BUTTON_X:return KEY_C
		JOY_BUTTON_Y:return KEY_R if game.race.finished else KEY_T
		JOY_BUTTON_LEFT_SHOULDER:return KEY_G
		JOY_BUTTON_RIGHT_SHOULDER:return KEY_TAB
		JOY_BUTTON_BACK:return KEY_J
	return KEY_NONE
