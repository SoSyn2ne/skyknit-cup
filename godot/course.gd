extends RefCounted

const Store=preload("res://tour/storage.gd")

const Drift = preload("res://tour/drift.gd")
const Route = preload("res://route.gd")
const START: Vector3 = Route.NODES[0]
const GATES := [Route.NODES[2],Route.NODES[3],Route.NODES[4]]
const CRUISE := 42.0
const BOOST_SPEED := 60.0
const BRAKE_SPEED := 24.0
var route: Route
const CUTS := {1:Vector3(16.09,11,-320.38),11:Vector3(470,38,-500)}
var touring := false
var drift := Drift.new()
var goals := preload("res://tour/objectives.gd").new()
var laps := 3
var lap := 1
var lap_times: Array[float] = []
var lap_start := 0.
var countdown := 0.
var launch := 0.
var armed := false
var held := false
var wrong_way := false
var reverse_time := 0.
var steering_time := 0.
var braking := false
var save_enabled := false
var records_path := "user://el-dorado.cfg"
var best := 0.
var record := false
var record_saved:=true
var cuts := 0
var shortcut := false
var reward := 0.
var safe_position := START
var pos := START
var direction := Vector3.FORWARD
var speed := CRUISE
var elapsed := 0.0
var distance := 0.0
var turn := 0.0
var index := 0
var recoveries := 0
var charge := 1.0
var running := false
var paused := false:
	set(value):
		paused = value
		if value: drift.cancel()
var finished := false
var boosting := false

func _init(course_id := "eldorado") -> void:
	route = Route.new(course_id)
	safe_position = route.point(0.)
	pos = safe_position
	goals.reset(route)

static func valid_time(value: Variant) -> float:
	if not (value is float or value is int): return 0.
	return float(value) if is_finite(value) and value > 0. else 0.

func record_key() -> String:
	return "%s_v2_%s_%d" % [route.id,"tour" if touring else "free",laps]

func records(update := false, path := "") -> void:
	if path.is_empty(): path = records_path
	record_saved=true
	if not save_enabled: return
	var keys := [record_key()]
	if not touring and route.id in ["eldorado","lava"]:
		keys.append(("circuit" if route.id == "eldorado" else "lava")+"_v1_%d"%laps)
	var lines := PackedStringArray()
	if FileAccess.file_exists(path):
		var source := FileAccess.open(path,FileAccess.READ)
		if not source:
			record_saved=false
			return
		lines = source.get_as_text().split("\n")
		record_saved=source.get_error() in [OK,ERR_FILE_EOF]
		source.close()
		if not record_saved:return
	# Parse only the requested numeric entries. Invalid unrelated lines and
	# settings in the original file must survive an update of another time.
	var in_times := false
	var insert_at := -1
	best = 0.
	for i in lines.size():
		var line := lines[i].strip_edges()
		if line.begins_with("["):
			in_times = line == "[times]"
			if in_times: insert_at = i+1
			continue
		if not in_times: continue
		var pair := line.split("=",true,1)
		if pair.size()!=2 or pair[0].strip_edges() not in keys: continue
		var raw := pair[1].strip_edges()
		var time := valid_time(raw.to_float()) if raw.is_valid_float() else 0.
		if time > 0. and (not best or time < best): best = time
		if update: lines[i] = ""
	# Compare at the precision used on disk so the same sequence of
	# 60 Hz inputs can never replace a ghost because of text rounding.
	if not update or not valid_time(elapsed):return
	var result:=String.num(elapsed,10)
	if best and result.to_float()>=best:return
	if insert_at < 0:
		lines.append("[times]")
		insert_at = lines.size()
	for key: String in keys:
		lines.insert(insert_at,key+"="+result)
	var bytes:="\n".join(lines).replace("\n\n\n","\n\n").to_utf8_buffer()
	record_saved=Store.replace_bytes(path,bytes)
	if record_saved:
		record = true
		best = elapsed

func reset() -> void:
	drift = Drift.new()
	goals.reset(route)
	lap = 1
	lap_times.clear()
	lap_start = 0.
	countdown = 0.
	held = false
	armed = false
	record = false
	records()
	cuts = 0
	safe_position = route.point(0.)
	index = 0
	elapsed = 0.0
	recoveries = 0
	charge = 1.0
	running = false
	finished = false
	paused = false
	_restore()

func start() -> void:
	if running: return
	if finished: reset()
	countdown = 3.
	running = true

func pause() -> void:
	if running: paused = not paused

func _restore() -> void:
	drift.clear_motion()
	distance = 0. if index == 0 else route.gates[index-1]
	pos = safe_position
	shortcut = false
	reward = 0.
	# The first flight faces down the start lane. Baked curve tangents can differ
	# slightly at the seam, so use the same exact heading for every restart.
	direction = Vector3.FORWARD if index == 0 else route.tangent(distance)
	turn = 0.
	reverse_time = 0.
	steering_time = 0.
	wrong_way = false
	braking = false
	launch = 0.
	speed = CRUISE
	boosting = false

func recover() -> void:
	if touring: goals.interrupt()
	recoveries += 1
	_restore()

static func crosses(a: Vector3, b: Vector3, gate: Vector3, normal: Vector3, radius: float) -> bool:
	var before := (a-gate).dot(normal)
	var after := (b-gate).dot(normal)
	if before >= 0 or after < 0: return false
	return a.lerp(b,before/(before-after)).distance_squared_to(gate) <= radius*radius

# Used only by reproducible trials and recordings. Players control the
# throttle freely, including in the no-boost challenge.
func pilot_boost() -> bool:
	if route.spec.goal=="soar":
		var band:Vector3 = route.spec.lift
		if distance>=band.x-3. and distance<=band.y+33.:
			return (pos-goals.centers[2]).dot(goals.normals[2])>=.25
	return countdown<.12 and (elapsed<4.5 or fmod(elapsed,6.)<2.9)

func pilot(take_cuts := false) -> Vector2:
	if take_cuts and route.id == "eldorado" and index in CUTS and not shortcut:
		return Vector2(.55 if index == 1 else -.48,0)
	if shortcut: return Vector2.ZERO
	var forward := guide()
	var right := forward.cross(Vector3.UP).normalized()
	var focus := route.point(distance+22.)
	if take_cuts: focus += goals.offset(route,distance+22.)
	var aim := (focus-pos).normalized()
	return Vector2(aim.dot(right), aim.dot(right.cross(forward))).limit_length()

# Wind follows the slope but lags a bend, so the rider has to lead the turn.
func guide() -> Vector3:
	var slope := route.tangent(distance)
	var delayed := route.tangent(distance-27.)
	var yaw := Vector3(delayed.x,0,delayed.z).normalized()
	return yaw*sqrt(maxf(0.,1.-slope.y*slope.y))+Vector3.UP*slope.y

func branch_weight(branch:Vector3,offset:Vector3) -> float:
	if branch.length_squared()<=16.:return 0.
	return smoothstep(.31,.64,-offset.dot(branch)/branch.length_squared())

func waypoint() -> Vector3:
	if shortcut:return CUTS[index]
	var plane:=route.gates[index]
	var look:=minf(plane,distance+100.)
	var centre:=route.point(look)
	if look>=plane or not route.spec.get("channel",false):return centre
	var entered:=branch_weight(goals.offset(route,distance),route.point(distance)-pos)
	return centre+goals.offset(route,look)*entered

func step(dt: float, stick: Vector2, boost: bool, brake := false) -> void:
	if not running or paused: return
	if countdown > 0.:
		if boost and not held and countdown <= .24: armed = true
		held = boost
		countdown = maxf(0.,countdown-dt)
		if countdown < .00001:
			countdown = 0.
			if armed:
				launch = 1.75
				speed = BOOST_SPEED - 4.
		return
	elapsed += dt
	launch = maxf(0.,launch-dt)
	braking = brake
	var controls := stick.limit_length()
	drift.advance(self,dt,controls.x,brake)
	var manual := boost and charge > 0. and not brake and launch == 0. and drift.burst == 0.
	boosting = (manual or launch > 0. or reward > 0. or drift.burst > 0.) and not brake
	if manual: charge = maxf(0.0,charge - dt / 3.5)
	elif not boost:
		var corner := smoothstep(.12,.65,absf(turn))*smoothstep(.15,.65,absf(stick.x))
		charge = minf(1.,charge+dt*(.038+.34*corner))
	var tangent := guide()
	var right := tangent.cross(Vector3.UP).normalized()
	var up := right.cross(tangent)

	var offset := route.point(distance)-pos
	var core := 0.
	# Once the rider deliberately enters an alternate channel, its own
	# centreline replaces the assistance toward the high road.
	if route.spec.get("channel",false):
		var branch := goals.offset(route,distance)
		if branch.length_squared() > 16.:
			var entered:=branch_weight(branch,offset)
			offset += branch*entered
			if route.spec.has("lift"):
				core=entered*(1.-smoothstep(5.,12.,offset.length()))
	if route.id == "eldorado" and index in CUTS and not shortcut:
		shortcut = (index == 1 and pos.x > 5. and pos.z < -183.) or (index == 11 and pos.x > 459. and pos.z > -610.)
	# Both branches keep a free steering vector. The slipstream leads through the narrow opening.
	if shortcut:
		var goal: Vector3 = CUTS[index]
		var normal := Vector3.FORWARD if index == 1 else Vector3.BACK
		var delta := goal-pos
		var approach := maxf(0.,delta.dot(normal))
		offset = delta-normal*approach
		tangent = (normal + offset/maxf(17.,approach*.61)).normalized()
		right = tangent.cross(Vector3.UP).normalized()
		up = right.cross(tangent)
	var thermal := route.thermal(distance)
	thermal *= 1.-smoothstep(12.,24.,offset.length())
	var dive := smoothstep(.16,.56,-direction.y)
	reward = maxf(0.,reward-dt)
	var desired := (BOOST_SPEED if boosting else CRUISE) + dive*23. + thermal*(8.+core*12.)
	# The low tunnel funnels the wind. It is an environmental current in both modes.
	if route.spec.has("sluice"):
		var flow:Vector4=route.spec.sluice
		var stream:=smoothstep(flow.x,flow.x+35.,distance)*(1.-smoothstep(flow.y-35.,flow.y,distance))
		stream*=1.-smoothstep(flow.z-6.,flow.z,pos.y)
		desired+=flow.w*stream*(1.-smoothstep(13.,18.,absf(offset.dot(right))))
	if brake: desired = 30. if drift.side else BRAKE_SPEED
	var acceleration := 32. if boosting else 19.
	if drift.burst > 0.:
		acceleration = 96. + 12.*drift.released
		desired += Drift.EXTRA_SPEED[drift.released]
	speed = move_toward(speed,desired,dt*(34. if brake else acceleration if speed < desired else 6.))
	var heading := tangent + right*controls.x*(1.48 if drift.side else 1.3) + up*controls.y*.94
	heading.y += thermal*.12
	if not shortcut:
		heading += right*clampf(offset.dot(right)*.004,-.08,.08)*(1.-controls.length())
		heading += up*clampf(offset.dot(up)*.018,-.36,.36)*(1.-absf(controls.y))
	# Holding a drift must not trigger the sustained-stick U-turn.
	steering_time = steering_time+dt if not drift.side and absf(controls.x) > .94 else 0.
	var turn_back := smoothstep(.85,1.65,steering_time)
	heading = heading.rotated(Vector3.UP,-signf(controls.x)*turn_back*1.39)
	var last := direction
	var response := 13.5 if drift.side else 9. if brake else 5.7
	direction = direction.slerp(heading.normalized(),1.-exp(-dt*response)).normalized()
	turn = lerpf(turn,(direction-last).dot(right)/dt,1.-exp(-dt*6.))
	wrong_way = direction.dot(tangent) < -.12
	reverse_time = reverse_time+dt if wrong_way else 0.
	var previous := pos
	pos += direction * speed * dt
	pos.y = maxf(1.6,pos.y)
	distance = route.progress(pos,distance,index)
	if touring: goals.advance(self,previous,thermal)
	var s := route.gates[index]
	var radius := (19. if index < 6 else 35.) if route.id == "eldorado" else float(route.spec.get("radius",28.))
	var gate := route.point(s)
	var axis := route.tangent(s)
	if shortcut:
		gate = CUTS[index]
		axis = Vector3.FORWARD if index == 1 else Vector3.BACK
		radius = 6. if index == 1 else 10.
	if crosses(previous,pos,gate,axis,radius):
		safe_position = gate
		if shortcut:
			if touring: goals.exit_at = s + route.spec.clearance
			cuts += 1
			reward = 2.
			shortcut = false
		index += 1
		if touring and route.spec.goal=="clean":goals.clean_gate(route,index)
		charge = minf(1.0,charge + 0.10)
		if index == route.gates.size():
			lap_times.append(elapsed-lap_start)
			lap_start = elapsed
			if lap == laps:
				finished = true
				running = false
				boosting = false
				drift.clear_motion()
				records(true)
			else:
				index = 0
				distance = 0.
				lap += 1
	elif reverse_time > .8 or distance < -35. or offset.length() > 80. or distance > s+84. \
			or ((pos-gate).dot(axis) > 9. and absf(distance-s) < 90.):
		recover()
