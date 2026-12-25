extends Node

# Keep browser-only I/O out of the flight simulation. The page owns network
# retries. Only a complete, mounted pack may replace the current course.
const Catalog = preload("res://tour/catalog.gd")
var shell := JavaScriptBridge.get_interface("DragonTour")
var paint := preload("res://tour/web_paint.gd").new()
var mounted := {}
var busy := false
var can_pick := false
var warm_hall := true

func _ready() -> void:
	get_tree().node_added.connect(paint.added)
	var names := {}
	for id in Catalog.ids(): names[id] = Catalog.BOOK[id].title
	shell.setup(JSON.stringify(names, "", false))

func open(id: String) -> bool:
	if busy: return false
	if mounted.has(id): return true
	busy = true
	var game := get_parent()
	game.touch.clear()
	game.pad.clear()
	shell.request(id, Catalog.BOOK[id].title)
	while shell.waiting:
		await get_tree().process_frame
	if shell.cancelled:
		busy = false
		return false
	if not ProjectSettings.load_resource_pack("/" + id + ".pck", false):
		shell.invalid()
		return false
	mounted[id] = true
	return true

func light_course(id: String, world: Node3D) -> void:
	# White stone and sun-facing sails clip sooner in WebGL's LDR pass.
	# Keep the sky and ambient illumination, adjust just the key light.
	match id:
		"meadow": world.sun.light_energy *= .34
		"falls": world.sun.light_energy *= .39
		"fjord": world.sun.light_energy *= .77
		"lantern":
			world.env.ambient_light_energy *= 1.23
			world.env.adjustment_contrast = .96

func entered(id: String) -> void:
	if not busy:
		if shell.current != id: shell.entered(id)
		return
	if id == "eldorado" and warm_hall:
		# Seeing the torch-lit hall for the first time can block WebGL for
		# seconds. Compile that variant behind the cover, before the clock runs.
		warm_hall = false
		var game := get_parent()
		var cam: Camera3D = game.camera
		var original := cam.global_transform
		var env: Environment = game.world.get_world_3d().environment
		cam.global_position = Vector3(0,196,-780)
		cam.look_at(Vector3(-10,196,-890))
		game.world.hall.approach(cam.global_position,env)
		await RenderingServer.frame_post_draw
		game.world.hall.approach(game.race.pos,env)
		cam.global_transform = original
	await RenderingServer.frame_post_draw
	busy = false
	shell.entered(id)

func _process(_dt: float) -> void:
	var game := get_parent()
	var free_menu: bool = not busy and game.race != null and not game.race.running and not game.race.finished \
		and not game.touring and not game.dressing and not game.victory.visible and not (game.phone and game.touch.portrait)
	if free_menu != can_pick:
		can_pick = free_menu
		shell.offer(can_pick)
	if can_pick:
		var choice: String = shell.choice
		if not choice.is_empty():
			shell.choice = ""
			game.select_course(choice)
