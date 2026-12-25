extends SceneTree

# Reuse the engine's own PCK writer. No dependency on offsets, padding, UID
# encoding or compression details of a particular Godot binary format.
func _init() -> void:
	var args := OS.get_cmdline_user_args()
	var root := args[0]
	var files: Dictionary = JSON.parse_string(FileAccess.get_file_as_string(root.path_join("packs.json")))
	var archive := ZIPReader.new()
	if archive.open(root.path_join("all.zip")) != OK:
		quit(1)
		return
	for id: String in files:
		var pack := PCKPacker.new()
		if pack.pck_start(root.path_join(id + ".pck")) != OK:
			quit(1)
			return
		for path: String in files[id]:
			var replacement: String = files[id][path]
			var result: Error
			if replacement.is_empty():
				result = pack.add_file_from_buffer("res://" + path, archive.read_file(path))
			else:
				result = pack.add_file("res://" + path, replacement)
			if result != OK:
				push_error("Could not add " + path)
				quit(1)
				return
		if pack.flush() != OK:
			quit(1)
			return
	archive.close()
	quit()
