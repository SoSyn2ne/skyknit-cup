extends Node

# Keep browser-only I/O out of the flight simulation. The page owns network
# retries. Only a complete, mounted pack may replace the current course.
const Catalog = preload("res://tour/catalog.gd")
var shell := JavaScriptBridge.get_interface("DragonTour")
var paint := preload("res://tour/web_paint.gd").new()
var mounted := {}
var busy := false
var menu := ""
var needs_refresh:=true
var pad_type:=""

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
		"coral": world.sun.light_energy *= .52
		"clockwork": world.sun.light_energy *= .58
		"lantern":
			world.env.ambient_light_energy *= 1.23
			world.env.adjustment_contrast = .96

func entered(id: String) -> void:
	needs_refresh=true
	if not busy:
		if shell.current != id: shell.entered(id)
		return
	# Only new packs reach this point. Draw expensive variants under the
	# cover without changing the race clock, player or checkpoints.
	if id in ["eldorado", "lava", "frost", "meadow"]:
		var game := get_parent()
		var cam: Camera3D = game.camera
		var original := cam.global_transform
		match id:
			"eldorado":
				var env: Environment = game.world.get_world_3d().environment
				# Passing the lamps changes which lights reach the painted stone.
				for eye: Vector3 in [Vector3(0,196,-780), Vector3(-3,190,-810), Vector3(0,192,-911)]:
					cam.global_position = eye
					cam.look_at(Vector3(0,188,-1030))
					game.world.hall.approach(eye,env)
					game.world.reflect_lake(cam)
					await RenderingServer.frame_post_draw
				# When the room opens the chase camera is still outside it.
				cam.global_position = Vector3(4,26,-457)
				cam.look_at(Vector3(4,79,-850))
				game.world.hall.approach(Vector3(5,25,-482),env)
				game.world.reflect_lake(cam)
				await RenderingServer.frame_post_draw
				game.world.hall.approach(game.race.pos,env)
			"lava":
				# Looking back down the valley brings the foundry lights into view.
				cam.global_position = Vector3(651,61,-992)
				cam.look_at(Vector3(611,67,124))
				await RenderingServer.frame_post_draw
			"frost":
				# The turn towards the bell tower reveals new material variants.
				var route = game.race.route
				cam.global_position = route.point(1308.) + Vector3.UP * 8.
				cam.look_at(route.point(1375.))
				game.world.frame_view(cam,game.race)
				await RenderingServer.frame_post_draw
			"meadow":
				# The first wind marker normally stays hidden until the ridge.
				var marker: Node3D = game.stream.pennants[0]
				var was_visible: bool = game.stream.visible
				cam.global_position = marker.global_position - game.race.goals.normals[0] * 48.
				cam.look_at(marker.global_position)
				game.stream.show()
				marker.show()
				await RenderingServer.frame_post_draw
				marker.hide()
				game.stream.visible = was_visible
		cam.global_transform = original
		if id == "eldorado": game.world.reflect_lake(cam)
		elif id == "frost": game.world.frame_view(cam,game.race)
	await RenderingServer.frame_post_draw
	busy = false
	shell.entered(id)

func blocks_input() -> bool:
	return busy or (not menu.is_empty() and shell.dialogOpen)

func offer(game) -> void:
	var r=game.race
	var state:={"ghost":game.profile.ghost_enabled}
	if menu=="courses":
		var results:=[]
		for id in Catalog.ids():results.append(game.profile.stars(id))
		state.merge({
			"id":r.route.id, "tour":game.touring, "laps":game.free_laps,
			"best":game.Hud.stamp(r.best) if r.best>0. else "",
			"objective":r.route.spec.challenge, "target":game.Hud.stamp(r.route.spec.target),
			"opened":game.profile.opened(), "stars":results, "total":game.profile.total(),
			"replay":game.victory.can_replay(game.profile), "saved":game.saved,
			"keys":[game.pad.cap("C"),game.pad.cap("J"),game.pad.cap("ENTER")],
		})
	shell.offer(menu,JSON.stringify(state))
	needs_refresh=false

func _process(_dt: float) -> void:
	var game := get_parent()
	var mode := ""
	if not busy and game.race != null and not game.race.finished and not game.dressing and not game.victory.visible:
		if game.race.paused:
			mode = "paused"
		elif not game.race.running:
			mode = "settings" if game.phone and game.touch.portrait else "courses"
	if mode=="courses" and pad_type!=game.pad.cap("ENTER"):
		pad_type=game.pad.cap("ENTER")
		needs_refresh=true
	if mode != menu or needs_refresh:
		menu = mode
		offer(game)
	if menu.is_empty():return
	var action:String=shell.intent
	if action.is_empty():return
	shell.intent=""
	if action=="ghost":
		game.command(KEY_G)
		return
	if menu!="courses":return
	match action:
		"launch":game.command(KEY_ENTER)
		"guardian":game.command(KEY_C)
		"ending":game.command(KEY_J)
		"pick":
			var choice:String=shell.choice
			var tour:bool=shell.tour
			var idx:=Catalog.ids().find(choice)
			if idx<0 or (tour and idx>game.profile.opened()):return
			game.select_course(choice,tour,1 if shell.laps==1 else 3)
