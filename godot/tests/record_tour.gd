extends SceneTree

# Capture synchronously to keep at most one uncompressed frame in memory.
var folder := ""
var frame := 0
var music_started := false

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() < 2 or args[0] != "--tour" or not args[1].is_absolute_path():
		push_error("Expected --tour <absolute stage directory>")
		quit(1)
		return
	# Keep runs independent so an earlier, longer lap cannot add stale frames.
	var run := "frames-%d-%d" % [int(Time.get_unix_time_from_system()), OS.get_process_id()]
	folder = args[1].path_join(run)
	if DirAccess.make_dir_recursive_absolute(folder) != OK:
		push_error(folder)
		quit(1)
		return
	print("FRAME_DIR ", run)
	if change_scene_to_file("res://main.tscn") != OK:
		quit(1)
		return
	RenderingServer.frame_post_draw.connect(save_frame)

func save_frame() -> void:
	if not current_scene: return
	frame += 1
	# Preserve the actual music cue when muxing the soundtrack offline.
	if not music_started and current_scene.music.playing:
		music_started = true
		print("MUSIC_FRAME ", frame)
		current_scene.music.stop()
	var output := folder.path_join("race-%04d.jpg" % frame)
	if root.get_texture().get_image().save_jpg(output,.965) != OK:
		push_error(output)
		quit(1)
	if frame % 180 == 0: print("Recorded ",frame)
