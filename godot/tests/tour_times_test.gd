extends SceneTree
const Course = preload("res://course.gd")
func _initialize() -> void:
	var path: String = OS.get_cmdline_user_args()[0].path_join("tour-times-%d.cfg"%OS.get_process_id())
	var file := FileAccess.open(path,FileAccess.WRITE)
	file.store_string("[times]\ncircuit_v1_1=88.222\nlava_v1_1=unterminated(\nlava_v1_3=274.1\nfrost_v2_free_1=inf\n[settings]\nkeep=1\n")
	file.close()
	var r := Course.new("eldorado")
	if not r.has_method("record_key"):
		printerr("FAILED records are not mode-specific")
		quit(1)
		return
	var seen := {}
	for id in ["eldorado","lava","frost"]:
		r = Course.new(id)
		r.save_enabled = true
		for laps in [1,3]:
			r.laps = laps
			r.records(false,path)
			var expected := 0.
			if id=="eldorado" and laps==1: expected = 88.222
			if id=="lava" and laps==3: expected = 274.1
			assert(is_equal_approx(expected,r.best))
			var key: String = r.call("record_key")
			assert(key == "%s_v2_free_%d" % [id,laps] and key not in seen)
			seen[key] = true
			r.elapsed = 83.1*laps
			r.records(true,path)
			assert(r.record and r.best == r.elapsed)
		r.laps = 1
		r.set("touring",true)
		assert(r.call("record_key") == id+"_v2_tour_1")
		r.records(false,path)
		assert(r.best==0.)
		r.elapsed = 80.5
		r.records(true,path)
		r.set("touring",false)
		r.records(false,path)
		assert(r.best==83.1)
	var data := FileAccess.get_file_as_string(path)
	assert(data.contains("keep=1") and data.contains("circuit_v1_1=83.1") and data.contains("lava_v1_1=83.1"))
	print("PASS versioned records, legacy fallback, recovery of individual entries")
	quit()
