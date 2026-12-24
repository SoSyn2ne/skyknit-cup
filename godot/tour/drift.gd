extends RefCounted

# Seconds of continuous braking. Edges are inclusive at the 60 Hz physics tick.
const OPEN := .22
const PERFECT_IN := .35
const PERFECT_OUT := .48
const CLOSE := .65
const STEER := .25
const GOOD_TIME := .80
const PERFECT_TIME := 1.12

var bend := 0
var bend_age := 0.
var side := 0
var held := 0.
var burst := 0.
var count := 0
var perfects := 0
var result := ""
var notice := 0.
var _press := 0.
var _neutral := 0.
var _last_side := 0
var _paid_at := -INF
var _next_at := 0.

func duration() -> float:
	return PERFECT_TIME if result == "perfect" else GOOD_TIME

func ready() -> bool:
	return held >= OPEN and held <= CLOSE + .00001

func perfect() -> bool:
	return held >= PERFECT_IN - .00001 and held <= PERFECT_OUT

# An interruption is never a release. Require the pedal to come up first.
func cancel(wait_for_release := true) -> void:
	bend = 0
	bend_age = 0.
	side = 0
	held = 0.
	_neutral = 0.
	_press = INF if wait_for_release else 0.

func clear_motion() -> void:
	cancel()
	burst = 0.
	notice = 0.
	result = ""

func _corner(route, s: float) -> int:
	# Compare level headings so steep dives and the vertical loop cannot
	# masquerade as turns. The far sample gives a little over a second of lead.
	var a: Vector3 = route.tangent(s-10.)
	var b: Vector3 = route.tangent(s+56.)
	a.y = 0.
	b.y = 0.
	if minf(a.length_squared(),b.length_squared()) < .16: return 0
	var yaw := a.cross(Vector3.UP).normalized().dot(b.normalized())
	return int(signf(yaw)) if absf(yaw) > .25 else 0

func _blocked(r) -> bool:
	if r.wrong_way or r.shortcut or r.reward > 0. or r.launch > 0.: return true
	if r.touring and r.route.spec.goal == "soar":
		# Include the approach so no automatic burst can enter the no-boost gate.
		var lift: Vector3 = r.route.spec.lift
		if r.distance >= lift.x-150. and r.distance <= lift.y+65.: return true
	return false

func advance(r, dt: float, steer: float, brake: bool) -> void:
	if brake and burst > 0.: notice = 0.
	burst = 0. if brake else maxf(0.,burst-dt)
	notice = maxf(0.,notice-dt)
	_press = _press+dt if brake else 0.
	var at: float = (r.lap-1)*r.route.length+r.distance
	var corner := _corner(r.route,r.distance)
	# Respawning before a paid bend must not open its far end for a second boost.
	if _last_side and at >= _paid_at and corner != _last_side:
		_next_at = maxf(_next_at,at)
		_last_side = 0
	if _blocked(r):
		cancel(brake)
		return
	if not side:
		var offer := corner if at>=_next_at and corner!=_last_side and r.speed>=32. and burst==0. else 0
		bend_age = bend_age+dt if offer and bend==offer else 0.
		bend = offer
		# Let steering and brake arrive a few frames apart on either device.
		if not brake or _press > .14 or steer*bend < STEER: return
		side = bend
		notice = 0.
	_neutral = _neutral+dt if steer*side < STEER else 0.
	# On the release tick the stick already belongs to the exit line.
	if brake and (steer*side < -STEER or _neutral > .09 or corner == -side):
		cancel()
	elif brake:
		held += dt
		if held > CLOSE + .00001:
			result = "late"
			notice = .68
			cancel()
	else:
		if ready():
			var sweet := perfect()
			count += 1
			perfects += int(sweet)
			result = "perfect" if sweet else "good"
			burst = duration()
			notice = burst
			_last_side = side
			_paid_at = at
			_next_at = at+165.
		elif held >= .09:
			result = "early"
			notice = .55
		cancel(false)
