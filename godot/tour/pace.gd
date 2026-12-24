extends RefCounted

const Replay := preload("res://tour/replay.gd")

var current := Replay.new()
var prior := Replay.new()
# Positive seconds mean behind. Both indices are local to the route's names.
var delta := 0.
var sector := -1
var worst := 0.
var worst_sector := -1
var _directory: String
var _key: String
var _path: String
var _per_lap: int
var _expected: int
var _previous := 0.
var _done := false
var ghost_saved:=true

func _init(directory := "user://") -> void:
	_directory = directory

func begin(r) -> void:
	ghost_saved=true
	current.clear()
	prior.clear()
	delta = 0.
	sector = -1
	worst = 0.
	worst_sector = -1
	_done = false
	_previous = 0.
	_per_lap = r.route.sections.size()
	_expected = _per_lap*r.laps
	_key = r.record_key()
	_path = _directory.path_join("ghost-"+_key+".rpl")
	if r.save_enabled and r.best > 0.:
		prior.load_track(_path,_key,r.best,_expected)

func available() -> bool:
	return prior.valid()

func tick(r, pose: Transform3D) -> void:
	if _done or r.paused or (not r.running and not r.finished): return
	var now: float = r.elapsed
	current.sample(now,pose,r.recoveries)
	if now <= _previous: return
	# Only an accepted crossing ends a lap. Shortcuts may cross the gate
	# without being nearest to that point on the regular curve.
	var passed: int = r.lap_times.size()*_per_lap
	if not r.finished:
		var distance: float = r.distance
		if r.index > 0: distance = maxf(distance,r.route.gates[r.index-1])
		passed += r.route.section(distance)
	# A respawn can revisit a sector but must never add it twice.
	var count := passed-current.splits.size()
	for i in count:
		var split := now if i+1 == count else lerpf(_previous,now,float(i+1)/count)
		current.splits.append(split)
		if available():
			var index := current.splits.size()-1
			var old_delta := delta
			delta = split-prior.splits[index]
			sector = index % _per_lap
			var lost := delta-old_delta
			if lost > worst+Replay.EPS:
				worst = lost
				worst_sector = sector
	_previous = now
	if r.finished:
		_done = true
		# Continue comparing against the old run until the next begin().
		if r.record and r.save_enabled:
			ghost_saved=current.splits.size()==_expected and current.save_track(_path,_key,now)
