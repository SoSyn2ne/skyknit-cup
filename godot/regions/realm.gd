extends Node3D

# Building blocks for the new regions. All landmarks, paths and collision
# profiles are placed by each region. Only repeated details are batched.
const Route = preload("res://route.gd")
var route: Route
var handheld := RenderingServer.get_current_rendering_method()=="mobile"
var env := Environment.new()
var sky_light := ShaderMaterial.new()
var sun := DirectionalLight3D.new()
var signals := ShaderMaterial.new()
var water := ShaderMaterial.new()
var reflection: SubViewport
var mirror: Camera3D
var water_level := 0.
var sea: MeshInstance3D
var props: Dictionary = {}

func asset(id: String) -> PackedScene:
	return load("res://art/%s/%s.glb" % [route.id,id]) as PackedScene

func place(id: String, p:=Vector3.ZERO, yaw:=0., scale_by:=1.) -> Node3D:
	var node := asset(id).instantiate() as Node3D
	node.position = p
	node.rotation_degrees.y = yaw
	node.scale *= scale_by
	add_child(node)
	return node

func inst(id:String, p:Vector3, yaw:=0., amount:=1., stretch:=Vector3.ONE) -> void:
	if id not in props: props[id] = []
	var rot := Basis(Vector3.UP,deg_to_rad(yaw))
	props[id].append(Transform3D(rot.scaled_local(stretch*amount),p))

func flush(shadowless:=[], cell:=0., tile_after:=38) -> void:
	if handheld and cell==0.:cell=312.
	for id: String in props:
		var scene := asset(id).instantiate() as Node3D
		for piece: MeshInstance3D in scene.find_children("*","MeshInstance3D",true,false):
			var local := piece.transform
			var parent := piece.get_parent() as Node3D
			while parent:
				local = parent.transform*local
				parent = parent.get_parent() as Node3D
			# Tiling keeps distant trees out of the draw when they lie entirely
			# outside the camera. No distance cut or replacement silhouette.
			var tiles := {}
			for frame:Transform3D in props[id]:
				var key:=Vector2i.ZERO
				if cell>0. and props[id].size()>tile_after:
					key=Vector2i(floori(frame.origin.x/cell),floori(frame.origin.z/cell))
				if not tiles.has(key):tiles[key]=[]
				tiles[key].append(frame)
			for units:Array in tiles.values():
				var batch := MultiMesh.new()
				batch.transform_format = MultiMesh.TRANSFORM_3D
				batch.mesh = piece.mesh
				batch.instance_count = units.size()
				for i in batch.instance_count:
					batch.set_instance_transform(i,units[i]*local)
				var grove := MultiMeshInstance3D.new()
				grove.multimesh = batch
				# The headless rendering server does not retain MultiMesh transforms.
				if DisplayServer.get_name()=="headless":
					grove.set_meta("formation",units)
					grove.set_meta("asset_frame",local)
				if id in shadowless: grove.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				add_child(grove)
		scene.free()
	props.clear()

func light(shader:Shader, angles:Vector3, tint:Color, intensity:float, ambient:Color, haze:Color, density:float) -> void:
	sun.rotation_degrees = angles
	sun.light_color = tint
	sun.light_energy = intensity
	sun.light_specular = .58
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 295.
	sun.directional_shadow_blend_splits = true
	sun.light_angular_distance = .8
	add_child(sun)
	var heavens := WorldEnvironment.new()
	var sky := Sky.new()
	sky_light.shader = shader
	sky_light.set_shader_parameter("toward_sun",sun.basis.z)
	sky.sky_material = sky_light
	sky.radiance_size = Sky.RADIANCE_SIZE_64
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = ambient
	env.ambient_light_energy = .65
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = .85
	env.tonemap_white = 5.
	env.fog_enabled = true
	env.fog_density = density
	env.fog_light_color = haze
	env.fog_sun_scatter = .13
	env.fog_sky_affect = .015
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.068
	env.adjustment_saturation = 1.12
	env.ssao_enabled = RenderingServer.get_current_rendering_method()=="forward_plus"
	env.ssao_radius = 1.7
	env.ssao_intensity = 2.4
	env.glow_enabled = true
	env.glow_intensity = .34
	env.glow_bloom = .009
	heavens.environment = env
	add_child(heavens)
	waymarks()

func fill(angles:Vector3,tint:Color,energy:float) -> void:
	var lamp := DirectionalLight3D.new()
	lamp.rotation_degrees = angles
	lamp.light_color = tint
	lamp.light_energy = energy
	lamp.light_specular = .26
	add_child(lamp)

func lake(shader:Shader, level:=0., reflect:=true) -> void:
	water_level = level
	water.shader = shader
	water.set_shader_parameter("toward_sun",sun.basis.z)
	if reflect:
		reflection = SubViewport.new()
		reflection.gui_disable_input = true
		reflection.render_target_update_mode = SubViewport.UPDATE_ALWAYS
		reflection.world_3d = get_world_3d()
		add_child(reflection)
		mirror = Camera3D.new()
		mirror.cull_mask = 1
		mirror.environment = env.duplicate()
		mirror.environment.ssao_enabled = false
		mirror.environment.glow_enabled = false
		mirror.environment.adjustment_enabled = false
		mirror.far = 1550.
		reflection.add_child(mirror)
		water.set_shader_parameter("reflections",reflection.get_texture())
	var plane := PlaneMesh.new()
	plane.size = Vector2.ONE*5900.
	sea = MeshInstance3D.new()
	sea.mesh = plane
	sea.material_override = water
	sea.layers = 2
	sea.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sea.position = Vector3(100.,level,-500.)
	add_child(sea)

func frame_view(camera:Camera3D,race) -> void:
	signals.set_shader_parameter("target",race.index)
	if reflection:
		var view_size:=get_viewport().get_visible_rect().size
		var extent:=Vector2i(view_size*(minf(.44,480./maxf(1.,view_size.x)) if handheld else .44))
		if reflection.size != extent: reflection.size = extent
		mirror.fov = camera.fov
		mirror.position = camera.position * Vector3(1,-1,1) + Vector3.UP*water_level*2.
		mirror.rotation = Vector3(-camera.rotation.x,camera.rotation.y,0.)

func waymarks() -> void:
	# Inlaid gold blades frame the valid plane, leaving the flight centre open.
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var radius: float = route.spec.get("radius",28.)*.92
	for i in route.gates.size():
		var distance := route.gates[i]
		var forward := route.tangent(distance)
		var right := forward.cross(Vector3.UP).normalized()
		var up := right.cross(forward)
		var center := route.point(distance)
		for side in [-1.,1.]:
			for band in 3:
				var span := [1.,.69,.22][band] as float
				for k in 24:
					for uv:Vector2 in [Vector2(0,-1),Vector2(1,-1),Vector2(1,1),Vector2(0,-1),Vector2(1,1),Vector2(0,1)]:
						var a := (k+uv.x)/12.-1.
						var theta := span*a*.74 + float(band)*.056
						var taper := pow(maxf(0.,1.-a*a),.65)
						var r := radius+2.5*band+(.07+1.35*taper*span)*uv.y
						var p: Vector3 = center + right*side*r*cos(theta)+up*r*sin(theta)
						s.set_uv(Vector2(uv.y,a))
						s.set_uv2(Vector2(i,band))
						s.add_vertex(p)
	signals.shader = preload("res://regions/gilding.gdshader")
	var hoops := MeshInstance3D.new()
	hoops.mesh = s.commit()
	hoops.material_override = signals
	hoops.layers = 2
	hoops.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(hoops)

func animate(_seconds:float) -> void:
	pass
