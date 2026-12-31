extends RefCounted

# Charge saturates at the last mark. A single brake-up spends one tier.
const THRESHOLDS := [.20, .50, .90]
const DURATIONS := [0., .70, 1.16, 1.80]
const EXTRA_SPEED := [0., 0., 6., 14.]
const STEER := .25

var side := 0
var held := 0.
var released := 0
var burst := 0.
var count := 0
var max_charges := 0
var result := ""
var notice := 0.
var protected_zone := false
var _require_release := false

func level() -> int:
	for i in range(THRESHOLDS.size()-1,-1,-1):
		if held + .00001 >= THRESHOLDS[i]: return i+1
	return 0

func duration() -> float:
	return DURATIONS[released]

# Pausing or losing the input device must never look like a brake-up.
func cancel() -> void:
	side = 0
	held = 0.
	_require_release = true

func clear_motion() -> void:
	cancel()
	released = 0
	burst = 0.
	notice = 0.
	result = ""

func _protect_lift(r) -> bool:
	if not r.touring or r.route.spec.goal != "soar" or r.goals.skill: return false
	var lift: Vector3 = r.route.spec.lift
	return r.distance >= lift.x-150. and r.distance <= lift.y+65.

func advance(r, dt: float, steer: float, brake: bool) -> void:
	protected_zone = _protect_lift(r)
	burst = 0. if brake else maxf(0.,burst-dt)
	notice = 0. if brake else maxf(0.,notice-dt)
	if protected_zone and r.distance >= r.route.spec.lift.x-3. and burst>0.:
		burst = 0.
		notice = 0.
	if r.wrong_way: cancel()
	if not brake: _require_release = false
	if _require_release: return

	if brake:
		if absf(steer)>=STEER: side = int(signf(steer))
		if side: held = minf(held+dt,THRESHOLDS.back())
		return
	if not side: return
	released = level()
	if protected_zone:
		released = 0
		result = "protected"
		notice = .7
	elif released:
		count += 1
		max_charges += int(released==3)
		result = "charged"
		burst = duration()
		notice = burst
	elif held >= .09:
		result = "early"
		notice = .55
	side = 0
	held = 0.
