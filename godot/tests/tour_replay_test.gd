extends SceneTree

const Replay := preload("res://tour/replay.gd")
const KEY := "frost/v1/tour/1"
const FINISH := 61. / 60.

func pose(t: float, jump := 0.) -> Transform3D:
	return Transform3D(Basis(Vector3.UP,t), Vector3(t*42.,24.,jump))

func _initialize() -> void:
	var path := OS.get_cmdline_user_args()[0].path_join("ghost-%d.rpl" % OS.get_process_id())
	var track := Replay.new()
	assert(not track.valid() and track.at(0.) == Transform3D.IDENTITY)
	for i in 61:
		var t := i / 60.
		track.sample(t,pose(t),0)
		track.sample(t,pose(t,90.),1) # A pause must not overwrite the current frame.
	assert(track.valid() and track._times.size() == 21)
	assert(track.at(-1.).is_equal_approx(pose(0.)))
	assert(track.at(.025).is_equal_approx(pose(.025)))
	assert(track.at(5.).is_equal_approx(pose(1.)))
	track.sample(NAN,pose(0.),0)
	track.sample(FINISH,Transform3D(Basis.IDENTITY,Vector3(INF,0,0)),0)
	track.sample(FINISH,Transform3D(Basis.IDENTITY.scaled(Vector3.ZERO),Vector3.ZERO),0)
	assert(track._times.size() == 21)
	track.clear()
	assert(not track.valid() and track.splits.is_empty())
	for i in 62:
		var t := i / 60.
		track.sample(t,pose(t,0. if i < 8 else 500.),int(i >= 8))
	assert(track.at(.13).is_equal_approx(pose(7./60.)))
	assert(track.at(8./60.).is_equal_approx(pose(8./60.,500.)))
	assert(track.at(.14).is_equal_approx(pose(.14,500.)))
	assert(track.at(2.).is_equal_approx(pose(FINISH,500.)))
	print("PASS 60 Hz to 20 Hz, pause, interpolation, recovery snap and finish tick")
	track.splits = PackedFloat64Array([.3,.65,FINISH])
	assert(track.save_track(path,KEY,FINISH))
	assert(track.save_track(path,KEY,FINISH)) # Replace an existing personal best.
	assert(not track.save_track(path,KEY,1.))
	track.splits[1] = .2
	assert(not track.save_track(path,KEY,FINISH))
	var loaded := Replay.new()
	assert(loaded.load_track(path,KEY,FINISH,3))
	assert(loaded.splits == PackedFloat64Array([.3,.65,FINISH]))
	assert(loaded.at(.13).is_equal_approx(pose(7./60.)))
	assert(loaded.at(8./60.).is_equal_approx(pose(8./60.,500.)))
	assert(loaded.at(FINISH).is_equal_approx(pose(FINISH,500.)))
	assert(not loaded.load_track(path,KEY+"3",FINISH,3))
	assert(not loaded.load_track(path,"fjord/v1/tour/1",FINISH,3))
	assert(not loaded.valid() and loaded.splits.is_empty())
	assert(not loaded.load_track(path,KEY,FINISH,4))
	assert(not loaded.load_track(path,KEY,1.,3))
	assert(not loaded.load_track(path,KEY,NAN,3))
	assert(not loaded.load_track(path+".missing",KEY,FINISH,3))
	print("PASS ghost round trip, replacement, cumulative splits, mismatched PB/key/count")
	var bytes := FileAccess.get_file_as_bytes(path)
	var corrupt := bytes.duplicate()
	var last := bytes.size()-Replay.FRAME_BYTES
	corrupt.encode_float(last+8,NAN)
	reject(loaded,path,corrupt)
	corrupt = bytes.duplicate()
	corrupt.encode_double(last-Replay.FRAME_BYTES,FINISH)
	reject(loaded,path,corrupt)
	corrupt = bytes.duplicate()
	corrupt.encode_float(last+20,3.)
	reject(loaded,path,corrupt)
	corrupt = bytes.duplicate()
	corrupt.encode_double(bytes.size()-Replay.FRAME_BYTES*track._times.size()-16,INF)
	reject(loaded,path,corrupt)
	reject(loaded,path,bytes.slice(0,-1))
	reject(loaded,path,bytes.slice(0,3))
	reject(loaded,path,bytes+bytes)
	print("PASS malformed and truncated tracks leave no stale ghost")
	track.clear()
	var seconds := 0.
	for tick in 16204:
		if tick > 0: seconds += 1./60.
		track.sample(seconds,pose(seconds),0)
		if tick > 0 and tick < 16200 and tick % 600 == 0: track.splits.append(seconds)
	track.splits.append(seconds)
	assert(track._times.size() == 5402)
	assert(track.save_track(path,KEY,seconds))
	assert(loaded.load_track(path,KEY,seconds,27))
	assert(loaded.at(218.38).is_equal_approx(pose(218.38)))
	print("PASS three laps, 27 splits, ",track._times.size()," sampled frames")
	track.clear()
	track.sample(1./60.,pose(0.),0)
	track.splits.append(1./60.)
	assert(not track.save_track(path,KEY,1./60.))
	assert(loaded.load_track(path,KEY,seconds,27))
	print("PASS single-frame capture cannot replace an existing PB")
	quit()

func reject(track: Replay, path: String, data: PackedByteArray) -> void:
	var file := FileAccess.open(path,FileAccess.WRITE)
	file.store_buffer(data)
	file.close()
	assert(not track.load_track(path,KEY,FINISH,3))
	assert(not track.valid() and track.splits.is_empty())
