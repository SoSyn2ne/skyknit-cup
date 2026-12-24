extends RefCounted

# The skyline stays resident. One sector ahead, request its full mesh in the
# background. Keep it through the next bend to avoid thrashing on a recovery.
var asset: String
var skyline: Node3D
var detail: Node3D
var interval: Vector2
var loading := false

func _init(world, key: String, start: float, finish: float) -> void:
	asset = "res://art/%s.glb" % key
	interval = Vector2(start,finish)
	skyline = world.model(load("res://art/%s_far.glb" % key),Vector3.ZERO,0.,1.,true)
	for part in skyline.find_children("*","MeshInstance3D",true,false):
		part.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func refresh(world, s: float) -> void:
	var near := s >= interval.x-620. and s <= interval.y+300.
	if near and not detail and not loading:
		loading = ResourceLoader.load_threaded_request(asset,"PackedScene") == OK
	if loading:
		var status := ResourceLoader.load_threaded_get_status(asset)
		if status == ResourceLoader.THREAD_LOAD_LOADED:
			var scene := ResourceLoader.load_threaded_get(asset) as PackedScene
			detail = world.model(scene,Vector3.ZERO,0.,1.,true)
			loading = false
			if "--capture" in OS.get_cmdline_user_args(): print("STREAM ",asset," at ",int(s),"m")
		elif status != ResourceLoader.THREAD_LOAD_IN_PROGRESS:
			loading = false
			push_error("Failed to load "+asset)
	if detail:
		detail.visible = s >= interval.x-335. and s <= interval.y+200.
		skyline.visible = not detail.visible
		if not near:
			detail.queue_free()
			detail = null
