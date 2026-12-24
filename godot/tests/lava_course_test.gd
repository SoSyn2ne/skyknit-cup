extends SceneTree

const Course = preload("res://course.gd")
const DT := 1.0 / 60.0

func _initialize() -> void:
	var race := Course.new("lava")
	assert(race.route.id == "lava" and race.route.point(0.) == race.pos)
	var path := race.route
	assert(path.curve.closed and path.length > 3400. and path.length < 4200.)
	assert(path.gates.size() == 18 and path.sections.size() == 9)
	assert(path.sections[0] == 0. and path.names.size() == path.sections.size())
	assert(absf(path.gates[-1]-path.length) < .001)
	assert(path.tangent(0.).dot(Vector3.FORWARD) > .999)
	assert(not race.crosses(path.point(0.),path.point(10.),path.point(path.gates[1]),path.tangent(path.gates[1]),30.))
	for k in range(1, path.gates.size()): assert(path.gates[k] > path.gates[k-1]+80.)
	var other := Course.new()
	var file := OS.get_cmdline_user_args()[0].path_join("lava-%d.cfg"%OS.get_process_id())
	other.save_enabled = true
	other.elapsed = 270.
	other.records(true,file)
	race.save_enabled = true
	race.records(false,file)
	assert(race.best == 0.)
	race.elapsed = 280.
	race.records(true,file)
	race.laps = 1
	race.records(false,file)
	assert(race.best == 0.)
	race.elapsed = 101.
	race.records(true,file)
	race.laps = 3
	race.records(false,file)
	assert(race.best == 280.)
	other.records(false,file)
	assert(other.best == 270.)
	race.save_enabled = false
	print("PASS unshared timings, distance ",path.length," checkpoints ",path.gates," zones ",path.sections)
	race.laps = 1
	race.reset()
	race.start()
	var peak := 0.
	var crest := 0.
	for step in 7500:
		race.step(DT,race.pilot(true),false)
		peak = maxf(peak,race.speed)
		crest = maxf(crest,race.pos.y)
		if race.finished: break
	assert(race.finished and race.cuts == 0 and race.recoveries == 0)
	assert(peak > 60. and crest > 290. and race.elapsed > 78. and race.elapsed < 110.)
	print("PASS caldera, elapsed ",race.elapsed," s, crest ",crest," m, peak ",peak," m/s")
	race.reset()
	race.start()
	for step in 8400:
		race.step(DT, Vector2.ZERO,false)
		if race.recoveries or race.finished: break
	assert(not race.finished and race.recoveries == 1)
	assert(race.safe_position == race.pos and race.elapsed > 0.)
	print("PASS manual steering and recovery, checkpoint ",race.index)
	quit()
