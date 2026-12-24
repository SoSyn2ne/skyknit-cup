extends Node3D

const Route = preload("res://route.gd")
const BRIDGE = preload("res://art/cinder/bridge.glb")
const KEEP = preload("res://art/cinder/keep.glb")
const SPIRE = preload("res://art/cinder/spire.glb")
const WARD = preload("res://art/cinder/ward.glb")
const WYRM = preload("res://art/cinder/wyrm.glb")
const RIBS = preload("res://art/cinder/vertebra.glb")
const GRID := 641
const ORIGIN := Vector2(-1024,-1856)
const STEP := 4.
const ARCH := Vector3(0,0,-266)
const SKULL := Vector3(698,37,-610)
var route: Route
var field: Image
var currents: Texture2D
var crust := ShaderMaterial.new()
var rocks := preload("res://cinder/basalt.gd").new()
var wings := ShaderMaterial.new()
var vents := preload("res://cinder/vents.gd").new()
var smelter := preload("res://cinder/foundry.gd").new()
var footings := SurfaceTool.new()
var curtains: Array[PackedVector3Array] = []
var towers: Array[Vector4] = []

func _ready() -> void:
	name = "LavaKingdom"
	var data := FileAccess.get_file_as_bytes("res://art/cinder/relief.bin")
	field = Image.create_from_data(GRID,GRID,false,Image.FORMAT_RGBAH,data)
	var flow := Image.create_from_data(512,512,false,Image.FORMAT_RGBA8,
		FileAccess.get_file_as_bytes("res://art/cinder/currents.bin"))
	flow.generate_mipmaps()
	currents = ImageTexture.create_from_image(flow)
	sunset()
	bedrock()
	add_child(rocks)
	rocks.build(self)
	footings.begin(Mesh.PRIMITIVE_TRIANGLES)
	footings.set_smooth_group(-1)
	citadel()
	finish_footings()
	add_child(smelter)
	smelter.build(currents)
	fossils()
	add_child(vents)
	vents.build(self)
	signals()

func sunset() -> void:
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-14.8,-159.,0.)
	sun.light_color = Color("ffb471")
	sun.light_energy = 2.05
	sun.light_specular = .58
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 255.
	sun.directional_shadow_blend_splits = true
	sun.light_angular_distance = 1.
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-24.,28.,0.)
	fill.light_color = Color("bdd3ff")
	fill.light_energy = .67
	fill.light_specular = .37
	add_child(fill)
	var bounce := DirectionalLight3D.new()
	bounce.rotation_degrees = Vector3(65.,-37.,0.)
	bounce.light_color = Color("ff5622")
	bounce.light_energy = .81
	bounce.light_specular = .50
	add_child(bounce)
	var world := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://cinder/dusk.gdshader")
	mat.set_shader_parameter("toward_sun",sun.basis.z)
	mat.set_shader_parameter("currents",currents)
	sky.sky_material = mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c2c1fb")
	env.ambient_light_energy = .57
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = .72
	env.tonemap_white = 4.
	env.fog_enabled = true
	env.fog_density = .00049
	env.fog_light_color = Color("947daa")
	env.fog_sun_scatter = .09
	env.fog_sky_affect = .025
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.065
	env.adjustment_saturation = 1.08
	env.ssao_enabled = RenderingServer.get_current_rendering_method()=="forward_plus"
	env.ssao_radius = 2.4
	env.ssao_intensity = 2.55
	env.glow_enabled = true
	env.glow_intensity = .37
	env.glow_bloom = .007
	world.environment = env
	add_child(world)

func bedrock() -> void:
	crust.shader = preload("res://cinder/crust.gdshader")
	crust.set_shader_parameter("relief",ImageTexture.create_from_image(field))
	crust.set_shader_parameter("currents",currents)
	crust.set_shader_parameter("origin",ORIGIN)
	crust.set_shader_parameter("spacing",STEP)
	# One shared grid, 64 quads per side. Heights are displaced by the GPU.
	var mesh := PlaneMesh.new()
	mesh.size = Vector2.ONE*256.
	mesh.subdivide_width = 63
	mesh.subdivide_depth = 63
	mesh.material = crust
	for j in 10:
		for i in 10:
			var tile := MeshInstance3D.new()
			tile.mesh = mesh
			tile.position = Vector3(ORIGIN.x+128.+256.*i,0,ORIGIN.y+128.+256.*j)
			tile.custom_aabb = AABB(Vector3(-128.,-8.,-128.),Vector3(256.,494.,256.))
			tile.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			add_child(tile)

func ground_at(x: float, z: float) -> float:
	var p := ((Vector2(x,z)-ORIGIN)/STEP).clamp(Vector2.ZERO,Vector2.ONE*(GRID-1.001))
	var i := int(p.x)
	var j := int(p.y)
	var a := lerpf(field.get_pixel(i,j).r,field.get_pixel(i+1,j).r,p.x-i)
	var b := lerpf(field.get_pixel(i,j+1).r,field.get_pixel(i+1,j+1).r,p.x-i)
	return lerpf(a,b,p.y-j)

func place(asset: PackedScene, at: Vector3, angle: float, size: float) -> void:
	var model := asset.instantiate() as Node3D
	model.position = at
	model.rotation.y = angle
	model.scale = Vector3.ONE*size
	add_child(model)

func tower(asset: PackedScene, x: float, z: float, size: float, angle: float) -> void:
	var y := ground_at(x,z)-1.3
	place(asset,Vector3(x,y,z),angle,size)
	var radius := 23. if asset == KEEP else 11.
	var height := 83. if asset == KEEP else 60. if asset == SPIRE else 25.
	towers.append(Vector4(x,z,y+height*size,radius*size))
	foundation(Vector3(x,y,z),size*(26. if asset == KEEP else 12.7),angle)

func foundation(at: Vector3, radius: float, angle: float) -> void:
	# Each radial buttress descends independently to the actual cliff face.
	var top := PackedVector3Array()
	var under := PackedVector3Array()
	var sides := 24 if radius > 18. else 16
	for j in sides:
		var dir := Vector3.RIGHT.rotated(Vector3.UP,angle+TAU*j/sides)
		var cap := at+dir*radius*(1.04 if j%2 else 1.12)
		var base := at+dir*radius*(1.21 if j%2 else 1.34)
		base.y = minf(ground_at(base.x,base.z)-20.,at.y-18.)
		top.append(cap)
		under.append(base)
	for j in sides:
		var a := top[j-1]
		var b := top[j]
		var c := under[j]
		var d := under[j-1]
		var col := Color("3e3545") if j%2 else Color("292737")
		face(a,b,c,d,col)
		footings.set_color(Color("51405c").srgb_to_linear())
		for v in [at,b,a]: footings.add_vertex(v)

func face(a: Vector3,b: Vector3,c: Vector3,d: Vector3,tint: Color) -> void:
	footings.set_color(tint.srgb_to_linear())
	for v in [a,b,c,a,c,d]: footings.add_vertex(v)

func wall(x: float, z: float, xx: float, zz: float, height: float) -> void:
	var a := Vector3(x,ground_at(x,z)+height,z)
	var b := Vector3(xx,ground_at(xx,zz)+height,zz)
	var side := (b-a).cross(Vector3.UP).normalized()*2.5
	var down := Vector3.DOWN
	curtains.append(PackedVector3Array([a,b]))
	var spans := ceili(a.distance_to(b)/6.)
	for i in spans:
		var p := a.lerp(b,float(i)/spans)
		var q := a.lerp(b,(i+1.)/spans)
		var top := Color("80535d")
		face(p-side,q-side,q+side,p+side,top)
		for sign_x in [-1.,1.]:
			var margin: Vector3 = side*sign_x
			var near := p+margin
			var far := q+margin
			face(near,far,far+down*56.,near+down*56.,Color("453346"))
			near += margin*.12+down*.78
			far += margin*.12+down*.78
			face(near,far,far+down*.41,near+down*.41,Color("ee9948"))
			var inset := margin*.42
			near = p+margin*1.06
			far = near.lerp(q+margin,.52)
			face(near,far,far-down*2.,near-down*2.,Color("674555"))
			face(near-inset,near,near-down*2.,near-inset-down*2.,top)
			face(far,far-inset,far-inset-down*2.,far-down*2.,top)
			face(near-inset-down*2.,near-down*2.,far-down*2.,far-inset-down*2.,Color("ab6949"))
			face(near-inset,far-inset,far-inset-down*2.,near-inset-down*2.,top)

func finish_footings() -> void:
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://cinder/stone.gdshader")
	mat.set_shader_parameter("currents",currents)
	var out := MeshInstance3D.new()
	footings.generate_normals()
	out.mesh = footings.commit()
	out.material_override = mat
	add_child(out)
	footings.clear()

func citadel() -> void:
	place(BRIDGE,ARCH,0.,1.)
	# The spires closest to the start frame the notch, leaving the central
	# strip clear through the arch. The west city climbs away from the river.
	tower(KEEP,-81,-71,1.17,.51)
	tower(SPIRE,-48,-86,.93,.18)
	tower(WARD,-44,-46,.92,.29)
	tower(SPIRE,-122,-94,1.26,1.08)
	tower(KEEP,-175,-143,1.15,.57)
	tower(WARD,-108,-129,1.34,.31)
	tower(SPIRE,-65,-155,.76,1.37)
	tower(WARD,-53,-190,1.07,.21)
	tower(KEEP,-119,-205,.87,1.78)
	tower(SPIRE,-207,-238,1.49,.21)
	tower(WARD,-101,-263,1.42,-.14)
	tower(KEEP,108,-143,1.31,-.76)
	tower(SPIRE,47,-61,.84,.27)
	tower(SPIRE,67,-81,1.04,.8)
	tower(WARD,50,-111,.85,.67)
	tower(WARD,78,-42,1.17,-.37)
	tower(SPIRE,56,-154,.62,.18)
	tower(SPIRE,152,-174,1.26,.22)
	tower(KEEP,204,-220,1.48,-.8)
	tower(WARD,123,-216,1.37,-.74)
	tower(SPIRE,60,-208,.78,.48)
	tower(WARD,103,-272,1.3,-.2)
	tower(SPIRE,-140,-353,1.03,.4)
	tower(SPIRE,75,-347,.74,.1)
	tower(WARD,36,-364,.93,-.5)
	tower(KEEP,-215,-492,1.12,1.28)
	# Remnants of the foundry stand across the last bend and its inner bank.
	tower(SPIRE,777,-157,1.3,-.36)
	tower(KEEP,391,-133,1.04,.91)
	tower(SPIRE,452,27,1.32,.32)
	tower(SPIRE,443,96,.72,1.06)
	tower(WARD,402,126,1.05,.15)
	tower(KEEP,663,286,1.11,-.71)
	tower(SPIRE,492,241,.87,.1)
	tower(WARD,355,307,.83,.31)
	tower(KEEP,245,117,.88,2.85)
	tower(WARD,207,157,1.32,.12)
	tower(SPIRE,146,321,1.04,.45)
	tower(WARD,68,297,1.05,.32)
	tower(KEEP,-68,225,1.34,2.61)
	tower(SPIRE,-59,114,1.08,.63)
	tower(WARD,-63,73,1.3,.54)
	tower(SPIRE,-47,17,.77,.12)
	tower(SPIRE,119,98,.95,-.65)
	tower(KEEP,85,32,1.02,2.66)
	tower(WARD,50,31,.86,1.47)
	wall(-68,225,-59,114,13.)
	wall(-59,114,-47,17,11.)
	wall(-47,17,-81,-71,12.)
	wall(-81,-71,-65,-155,10.)
	wall(-65,-155,-119,-205,8.)
	wall(-119,-205,-74,-266,11.)
	wall(119,98,85,32,9.)
	wall(85,32,67,-81,11.)
	wall(67,-81,108,-143,8.)
	wall(108,-143,60,-208,9.)
	wall(60,-208,74,-266,12.)
	wall(443,96,402,126,10.)
	wall(402,126,245,117,9.)
	wall(207,157,119,98,8.)
	wall(492,241,355,307,10.)
	wall(146,321,68,297,7.)

func fossils() -> void:
	place(WYRM,SKULL,PI,1.)
	for i in 4:
		var at := SKULL+Vector3(0.,-i*.42,46.+i*37.)
		place(RIBS,at,PI,1.-i*.034)

func signals() -> void:
	var fins := SurfaceTool.new()
	fins.begin(Mesh.PRIMITIVE_TRIANGLES)
	for gate_index in route.gates.size():
		var gate := route.gates[gate_index]
		var dir := route.tangent(gate)
		var axis := dir.cross(Vector3.UP).normalized()
		var vertical := axis.cross(dir)
		for side in [-1.,1.]:
			var center: Vector3 = route.point(gate)+axis*side*25.
			for blade in 2:
				for k in 24:
					for corner in [Vector2(0,-1),Vector2(0,1),Vector2(1,1),Vector2(0,-1),Vector2(1,1),Vector2(1,-1)]:
						var t: float = (k+corner.x)/12.-1.
						var radius: float = 1.-absf(t)
						var span: float = (1.-blade*.28)
						var w: float = (pow(radius,.52)*.98+.03)*span
						var x: float = 2.28*blade-5.6*t*t*span+corner.y*w
						var p: Vector3 = center + vertical*(t*14.2*span+blade*1.1)+axis*side*x
						fins.set_uv(Vector2(corner.y,t))
						fins.set_uv2(Vector2(gate_index,blade))
						fins.add_vertex(p)
	wings.shader = preload("res://cinder/wings.gdshader")
	wings.render_priority = 2
	var arc := MeshInstance3D.new()
	arc.mesh = fins.commit()
	arc.material_override = wings
	arc.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(arc)

func blocked(p: Vector3) -> bool:
	if p.y < ground_at(p.x,p.z)+1.65 or rocks.blocked(p) or smelter.blocked(p): return true
	var span := (p-ARCH).abs()
	if span.z < 13. and span.x < 82. and p.y < 112.:
		if span.x > 34. or (p.y > 61.-.009*span.x*span.x and p.y < 79.): return true
	var bone := p-SKULL
	var width := absf(bone.x)
	if bone.z > -39. and bone.z < 31. and width < 55. and bone.y < 71.:
		if width > 32. or absf(bone.y) > 23.: return true
	if bone.z >= 31. and bone.z < 171. and width < 49. and bone.y < 49.:
		if width > 33. or bone.y > 29.: return true
	for tower_shape in towers:
		if p.y < tower_shape.z and Vector2(p.x-tower_shape.x,p.z-tower_shape.y).length_squared() < tower_shape.w*tower_shape.w: return true
	for wall_span in curtains:
		var a := wall_span[0]
		var b := wall_span[1]
		var line := (b-a)*Vector3(1,0,1)
		var at := a.lerp(b,clampf((p-a).dot(line)/line.length_squared(),0.,1.))
		if p.y < at.y+2. and Vector2(p.x-at.x,p.z-at.z).length_squared() < 13.: return true
	return false

func animate(seconds: float) -> void:
	crust.set_shader_parameter("clock",seconds)
	vents.animate(seconds)
	smelter.animate(seconds)
