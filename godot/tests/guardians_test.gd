extends SceneTree

const Game := preload("res://main.tscn")
const Profile := preload("res://tour/profile.gd")
const DT := 1. / 60.
var game

func _initialize() -> void:
	run.call_deferred()

func key(code: Key) -> void:
	var event := InputEventKey.new()
	event.keycode = code
	event.pressed = true
	game._unhandled_key_input(event)

func run() -> void:
	game = Game.instantiate()
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	assert(game.body.id == Profile.GUARDIANS[0] and not game.race.save_enabled)
	assert(Profile.GUARDIANS.size() == 4 and "azure-dragon" in Profile.GUARDIANS)
	key(KEY_C)
	key(KEY_RIGHT)
	assert(game.dressing and game.body.id == "ember-phoenix" and game.profile.guardian == "sunrise-dragon")
	key(KEY_TAB)
	assert(game.rear_view)
	key(KEY_1)
	assert(not game.body.gear)
	key(KEY_ESCAPE)
	assert(not game.dressing and not game.rear_view and game.body.id == "sunrise-dragon")
	key(KEY_C)
	key(KEY_LEFT)
	key(KEY_ENTER)
	assert(game.profile.guardian == "azure-dragon" and not game.dressing)
	# Verify all 3 regalia pieces attach cleanly on azure-dragon without clipping or missing sockets.
	assert(game.body.equip("azure-dragon", 7))
	assert(game.body.model.find_child("WindGoggles", true, false) != null)
	assert(game.body.model.find_child("FestivalSilk", true, false) != null)
	assert(game.body.wings[0] is MeshInstance3D and game.body.wings[0].material_override is ShaderMaterial)
	assert(game.body.wings[1] is MeshInstance3D and game.body.wings[1].material_override is ShaderMaterial)
	assert(game.body.equip("azure-dragon", 0))
	key(KEY_TAB)
	for course in ["eldorado","lava"]:
		game.select_course(course)
		var reference := PackedVector3Array()
		var baseline := 0.
		for idx in Profile.GUARDIANS.size():
			key(KEY_C)
			key(KEY_RIGHT)
			key(KEY_ENTER)
			assert(game.body.id == Profile.GUARDIANS[idx])
			assert(game.body.head and game.body.wings.size()==2 and game.body.tail.size()==5)
			key(KEY_ENTER)
			key(KEY_C)
			assert(not game.dressing and game.race.running)
			var r = game.race
			for tick in 7000:
				game.advance(DT,r.pilot(),tick>360 and tick<435)
				if tick % 8 == 0:
					if not idx: reference.append(r.pos)
					else: assert(reference[tick/8] == r.pos, "tick %d: %s vs %s heading %s" % [tick,reference[tick/8],r.pos,r.route.tangent(0.)])
				if tick == 360:
					for side in 2:
						assert(game.wing_paths[side][0].distance_to(game.body.tip(side)) < .002)
				if tick % 560 == 0: await process_frame
				if r.finished: break
			assert(r.finished and r.recoveries==0 and r.index==18 and r.laps==1)
			if idx==0: baseline = r.elapsed
			else: assert(r.elapsed==baseline)
			print("PASS ",course," ",game.body.id," ",r.elapsed)
			r.reset()
	game.music.stop()
	game.music.stream = null
	game.queue_free()
	await create_timer(.5).timeout
	print("PASS eight flights and 4-guardian apply, cancel, regalia, timing and wing tips")
	quit()
