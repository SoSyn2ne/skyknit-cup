extends SceneTree

const Course := preload("res://course.gd")
const Pace := preload("res://tour/pace.gd")
const DT := 1./60.

func _initialize() -> void:
	var folder := OS.get_cmdline_user_args()[0].path_join("pace-%d" % OS.get_process_id())
	assert(DirAccess.make_dir_recursive_absolute(folder) == OK)
	var pace := Pace.new(folder)
	var r := Course.new("lava")
	r.laps = 1
	r.save_enabled = true
	pace.begin(r)
	assert(not pace.available() and pace.sector == -1 and pace.worst_sector == -1)
	lava_run(pace,r,[10,20,30,40,50,60,70,80,90],true)
	assert(not pace.available() and pace.sector == -1 and pace.worst_sector == -1)
	pace.begin(r)
	assert(pace.available() and pace.prior.splits.size() == 9)
	lava_run(pace,r,[8,20,31,41,47,57,67,77,87],true)
	assert(pace.delta == -3. and pace.sector == 8)
	assert(pace.worst == 2. and pace.worst_sector == 1)
	assert(pace.prior.splits[-1] == 90. and r.best == 87.)
	pace.begin(r)
	assert(pace.available() and pace.prior.splits[-1] == 87.)
	assert(pace.sector == -1 and pace.worst_sector == -1 and pace.worst == 0.)
	lava_run(pace,r,[10,20,30,40,50,60,70,80,93],false)
	pace.begin(r)
	assert(pace.available() and pace.prior.splits[-1] == 87.)
	r.touring = true
	pace.begin(r)
	assert(not pace.available())
	r.touring = false
	r.save_enabled = false
	pace.begin(r)
	assert(not pace.available())
	r.save_enabled = true
	r.best = 88.
	pace.begin(r)
	assert(not pace.available())
	print("PASS pace first PB, split delta, worst local loss, improved PB, non-record, mode and save isolation")

	var race := Course.new("eldorado")
	var records := folder.path_join("test.cfg")
	pace.begin(race)
	race.start()
	var recovered := false
	var snap := 0.
	var restored := Vector3.ZERO
	for i in 20000:
		race.step(DT,race.pilot(true),false)
		if race.lap == 2 and race.distance > 1300. and not recovered:
			race.recover()
			recovered = true
			snap = race.elapsed
			restored = race.pos
		if race.finished:
			race.save_enabled = true
			race.records(true,records)
			assert(race.record)
		pace.tick(race,Transform3D(Basis.IDENTITY,race.pos))
		if race.finished: break
	assert(recovered and race.finished and race.cuts == 6 and race.recoveries == 1)
	var times := pace.current.splits.duplicate()
	assert(times.size() == 27 and times[-1] == race.elapsed)
	for i in range(1,times.size()): assert(times[i] > times[i-1])
	assert(is_equal_approx(times[8],race.lap_times[0]))
	assert(is_equal_approx(times[17],race.lap_times[0]+race.lap_times[1]))
	assert(not pace.available() and pace.sector == -1)
	print("PASS pace 3 actual laps, 6 shortcuts, recovery, 27 monotonic splits and exact finish")
	var next := Course.new("eldorado")
	next.save_enabled = true
	next.records(false,records)
	pace.begin(next)
	assert(pace.available() and pace.prior.splits == times)
	assert(pace.prior.at(snap).origin.is_equal_approx(restored))
	next.laps = 1
	pace.begin(next)
	assert(not pace.available())
	print("PASS real record reload, replay recovery position and lap isolation")
	quit()

# Supply deterministic timing deltas without writing the game's settings file.
func lava_run(pace: Pace, r: Course, times: Array, record: bool) -> void:
	r.running = true
	r.finished = false
	r.lap_times.clear()
	r.elapsed = 0.
	r.distance = 0.
	r.record = false
	pace.tick(r,Transform3D.IDENTITY)
	pace.tick(r,Transform3D.IDENTITY)
	for i in times.size():
		r.elapsed = times[i]
		if i+1 < times.size():
			r.distance = r.route.sections[i+1]+.1
		else:
			r.lap_times.append(r.elapsed)
			r.distance = 0.
			r.running = false
			r.finished = true
			r.record = record
			if record: r.best = r.elapsed
		pace.tick(r,Transform3D(Basis.IDENTITY,Vector3(r.elapsed,0,0)))
		assert(pace.current.splits.size() == i+1)
		if pace.available():
			assert(pace.sector == i)
			assert(pace.delta == r.elapsed-pace.prior.splits[i])
	pace.tick(r,Transform3D.IDENTITY)
	assert(pace.current.splits.size() == times.size())
