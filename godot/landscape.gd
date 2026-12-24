extends Node3D

const Course = preload("res://course.gd")
const Cascades = preload("res://cascades.gd")
const TEMPLE = preload("res://art/sun_temple.glb")
const ROYAL_COURT = preload("res://art/royal_palace.glb")
const COURT_ORIGIN := Vector3(0,0,-848)
const CROWN := COURT_ORIGIN + Vector3(0,335,60)
const CANOPY = preload("res://art/canopy.glb")
const PALM = preload("res://art/palm.glb")
const MARKET = preload("res://art/quarter_a.glb")
const PALACE = preload("res://art/quarter_b.glb")
const CONDOR = preload("res://art/gold_condor.glb")
const QUAY = preload("res://art/lake_quay.glb")
const JAGUAR = preload("res://art/jaguar_gate.glb")
const AQUEDUCT = preload("res://art/aqueduct.glb")
const BOAT = preload("res://art/reed_boat.glb")
const VIADUCT_ANGLE := .41
const SITES := [
	Vector4(152, 16, -240, .79), Vector4(-141, 8, -466, .68)
]
# Centers, radius and relief of the shoulders between the carved districts.
const HEADLANDS := [
	Vector4(375,-825,124,68),Vector4(709,-763,115,59),
	Vector4(765,-534,151,87),Vector4(743,-241,161,93),
	Vector4(651,-68,106,51),Vector4(658,134,163,76),
	Vector4(522,289,117,59),Vector4(427,417,165,91),
	Vector4(173,431,139,47),Vector4(-61,330,116,46),
	Vector4(-116,189,105,64),Vector4(209,-61,110,46)
]
var hall := preload("res://hall.gd").new()
var route: Course.Route
var handheld := RenderingServer.get_current_rendering_method()=="mobile"
const District = preload("res://district.gd")
var districts: Array[District] = []
var water := ShaderMaterial.new()
var fill := DirectionalLight3D.new()
var stands: Array[Vector3] = []
var waterfront: Array[AABB] = []
var rng := RandomNumberGenerator.new()
var noise := FastNoiseLite.new()
var banks_by_cell: Dictionary[Vector2i, Array] = {}
var blocks := BoxMesh.new()
var stone := material("d3b58a")
var gold := material("f7b84c", .36)
var falls := Cascades.new()
var tiles: Array[ShaderMaterial] = []
var palms: Array[Transform3D] = []
var boats: Array[Node3D] = []
var flock: Array[MeshInstance3D] = []
var mirror := Camera3D.new()
var surface_view := SubViewport.new()

static func material(hex: String, metal := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(hex)
	m.metallic = metal
	m.roughness = .43 if metal else .9
	return m

func piece(mesh: Mesh, at: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	var obj := MeshInstance3D.new()
	obj.mesh = mesh
	obj.position = at
	obj.scale = size
	obj.material_override = mat
	add_child(obj)
	return obj

func box(at: Vector3, size: Vector3, mat: Material) -> MeshInstance3D:
	return piece(blocks, at, size, mat)

func _ready() -> void:
	rng.seed = 20261215
	noise.seed = 243
	noise.frequency = .013
	noise.fractal_octaves = 4
	for site: Vector4 in HEADLANDS:
		var p := Vector2(site.x,site.y)
		var r := Vector2.ONE*site.z*1.3
		var lo := ((p-r)/128.).floor()
		var hi := ((p+r)/128.).floor()
		for x in range(int(lo.x),int(hi.x)+1):
			for z in range(int(lo.y),int(hi.y)+1):
				var key := Vector2i(x,z)
				if not banks_by_cell.has(key): banks_by_cell[key] = []
				banks_by_cell[key].append(site)
	atmosphere()
	ground()
	city()
	preload("res://highlands.gd").build(self,route)
	preload("res://summit.gd").build(self,route)
	preload("res://ruins.gd").build(self,route)
	preload("res://bazaar.gd").build(self,route)
	var festival := preload("res://festival.gd").new()
	add_child(festival)
	festival.build(self)
	districts.append(District.new(self,"observatory",route.sections[4],route.sections[6]))
	districts.append(District.new(self,"ruins",route.sections[6],route.sections[7]))
	districts.append(District.new(self,"bazaar",route.sections[7],route.sections[8]))
	markers()
	add_child(hall)
	viaduct()
	jungle()
	shorebirds()
	headlands()
	batch_buildings()
	shoreline()

func update_regions(s: float) -> void:
	for district in districts: district.refresh(self,s)

func batch_buildings() -> void:
	# Partition identical facades by street so the frustum can cull whole rows.
	var groups := {}
	for node in get_children():
		if node.scene_file_path not in [MARKET.resource_path,PALACE.resource_path,QUAY.resource_path]: continue
		var key := "%s:%d" % [node.scene_file_path, floori(node.position.z/215.)]
		if not groups.has(key): groups[key] = []
		groups[key].append(node)
	for group: Array in groups.values():
		if group.size() < 2: continue
		for part: MeshInstance3D in group[0].find_children("*","MeshInstance3D",true,false):
			var batch := MultiMesh.new()
			batch.transform_format = MultiMesh.TRANSFORM_3D
			var mesh := part.mesh.duplicate() as ArrayMesh
			for i in mesh.get_surface_count(): mesh.surface_set_material(i,part.get_active_material(i))
			batch.mesh = mesh
			batch.instance_count = group.size()
			var local: Transform3D = group[0].global_transform.affine_inverse()*part.global_transform
			for i in group.size(): batch.set_instance_transform(i,group[i].transform*local)
			var street := MultiMeshInstance3D.new()
			street.multimesh = batch
			add_child(street)
		for node in group: node.free()

func bind_maps(mat: ShaderMaterial, stone: String) -> void:
	for channel in ["base","normal","orm","height"]:
		mat.set_shader_parameter(channel+"_map",load("res://art/circuit_%s_%s.png" % [stone,channel]))

func shoreline() -> void:
	# One distance field for the visible banks and the piers, sampled by all waves.
	var field := Image.create(768,768,false,Image.FORMAT_R8)
	for y in 768:
		for x in 768:
			var h := height(x*2.-600.,y*2.-1060.)
			if h > -4.: field.set_pixel(x,y,Color(smoothstep(-4.,.35,h),0,0))
	for wall in waterfront:
		if wall.position.y > .2: continue
		var a := Vector2(wall.position.x+600.,wall.position.z+1060.)*.5
		var b := a + Vector2(wall.size.x,wall.size.z)*.5
		for y in range(maxi(0,floori(a.y)-3),mini(768,ceili(b.y)+4)):
			for x in range(maxi(0,floori(a.x)-3),mini(768,ceili(b.x)+4)):
				var p := Vector2(x,y)
				var proximity := 1.-smoothstep(0.,3.,p.distance_to(p.clamp(a,b)))
				if proximity > field.get_pixel(x,y).r: field.set_pixel(x,y,Color(proximity,0,0))
	field.generate_mipmaps()
	water.set_shader_parameter("banks",ImageTexture.create_from_image(field))

func atmosphere() -> void:
	# Use one physical direction for the disc, the long shadows and the lake.
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-13.,-150.,0.)
	sun.light_color = Color("ffce8a")
	sun.light_energy = 1.88
	sun.light_specular = .65
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 295.
	sun.directional_shadow_blend_splits = true
	sun.light_angular_distance = 1.25
	add_child(sun)
	water.set_shader_parameter("toward_sun",sun.basis.z)
	var world := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sky_mat := ShaderMaterial.new()
	sky_mat.shader = preload("res://sky.gdshader")
	sky_mat.set_shader_parameter("toward_sun",sun.basis.z)
	sky_mat.set_shader_parameter("panorama",preload("res://art/lake_sky.png"))
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.ambient_light_color = Color("c4d2f6")
	env.ambient_light_energy = .40
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.tonemap_exposure = .61
	env.tonemap_white = 4.0
	env.fog_enabled = true
	env.fog_density = .000465
	env.fog_light_color = Color("acafcf")
	env.fog_sun_scatter = .14
	env.fog_sky_affect = .02
	env.adjustment_enabled = true
	env.adjustment_contrast = 1.085
	env.adjustment_saturation = 1.01
	env.ssao_enabled = RenderingServer.get_current_rendering_method()=="forward_plus"
	env.ssao_radius = 1.8
	env.ssao_intensity = 2.4
	env.glow_enabled = true
	env.glow_intensity = .32
	env.glow_bloom = .016
	world.environment = env
	add_child(world)
	# A reduced reflection pass captures even objects above the screen.
	surface_view.disable_3d = false
	surface_view.gui_disable_input = true
	surface_view.render_target_update_mode = SubViewport.UPDATE_ALWAYS
	surface_view.world_3d = get_world_3d()
	add_child(surface_view)
	surface_view.add_child(mirror)
	mirror.cull_mask = 1
	mirror.environment = env.duplicate()
	mirror.environment.ssao_enabled = false
	mirror.environment.glow_enabled = false
	mirror.environment.adjustment_enabled = false
	mirror.far = 1100.
	# Diffuse bounce keeps the warm stone, red wings and faces legible in silhouette.
	fill.rotation_degrees = Vector3(-42.,28.,0.)
	fill.light_color = Color("ffecd6")
	fill.light_energy = .73
	fill.light_specular = 0.
	add_child(fill)

func reflect_lake(camera: Camera3D) -> void:
	var view_size:=get_viewport().get_visible_rect().size
	var extent:=Vector2i(view_size*(minf(.50,480./maxf(1.,view_size.x)) if handheld else .50))
	if surface_view.size != extent: surface_view.size = extent
	mirror.fov = camera.fov
	mirror.position = camera.position * Vector3(1,-1,1)
	mirror.rotation = Vector3(-camera.rotation.x,camera.rotation.y,0.)

func height(x: float, z: float) -> float:
	var n := noise.get_noise_2d(x,z)
	var side := maxf(x-176.,maxf(-x-342.,-z-598.))
	var rise := smoothstep(0.,162.,side+n*40.)*(1.-smoothstep(195.,349.,x))*(1.-smoothstep(-140.,30.,z))
	var hill := Vector2((x+239.)*.78,z+252.).length()
	var island := (1.-smoothstep(36.,94.,hill+n*14.))*(89.+n*25.)
	var rim := maxf(maxf(-z-1360.,z-360.),maxf(x-795.,-x-500.))
	var crest := noise.get_noise_2d(x*.135,z*.135)
	var ridge := smoothstep(0.,430.,rim+crest*86.)*(153.+crest*182.+n*11.-z*.046)
	ridge *= 1.+smoothstep(1140.,1750.,-z)*.84
	var cell := Vector2i(floori(x/128.),floori(z/128.))
	if banks_by_cell.has(cell):
		for site: Vector4 in banks_by_cell[cell]:
			var dx := x-site.x
			var dz := z-site.y
			var d := sqrt(dx*dx+dz*dz)/site.z + n*.19 + crest*.12
			var terrace := 1.-smoothstep(.14,.91,d)
			var toe := 1.-smoothstep(.64,1.04,d)
			ridge = maxf(ridge,(.76*terrace+.24*toe)*(site.w+n*19.))
	return -6.+ridge+island+rise*(32.+noise.get_noise_2d(x*.32,z*.34)*55.+n*13.)

func headlands() -> void:
	# The same terrain supplies collision, water depth and planting heights.
	var trees: Array[Transform3D] = []
	var fronds: Array[Transform3D] = []
	var rocks: Array[Transform3D] = []
	for site: Vector4 in HEADLANDS:
		for i in (125 if site.y < -700. else 78):
			var a := i*2.39996
			var r := site.z*sqrt(rng.randf_range(.04,.97))
			var x := site.x+cos(a)*r
			var z := site.y+sin(a)*r
			var y := height(x,z)
			if y > -2. and y < 6.:
				var b := Basis(Vector3.UP,a).rotated(Vector3.RIGHT,.26).scaled(Vector3(13.,8.,10.))
				rocks.append(Transform3D(b,Vector3(x,y-.9,z)))
			if y < 1.1: continue
			var scale_tree := rng.randf_range(.78,1.72)
			var tree := Transform3D(Basis(Vector3.UP,a).scaled(Vector3.ONE*scale_tree),Vector3(x,y-1.5,z))
			if y<14. and i%2 == 0: fronds.append(tree)
			else: trees.append(tree)
	var boulder := SphereMesh.new()
	boulder.radial_segments = 7
	boulder.rings = 4
	boulder.material = material("635444")
	var shoals := MultiMeshInstance3D.new()
	shoals.multimesh = MultiMesh.new()
	shoals.multimesh.transform_format = MultiMesh.TRANSFORM_3D
	shoals.multimesh.mesh = boulder
	shoals.multimesh.instance_count = rocks.size()
	for i in rocks.size(): shoals.multimesh.set_instance_transform(i,rocks[i])
	add_child(shoals)
	# Group the riverside quarters in short rows on the sheltered slopes.
	for row in [Vector3(650,117,-1.52),Vector3(435,395,-2.89),Vector3(-91,202,1.42)]:
		var axis := Basis(Vector3.UP,row.z)
		for j in range(-2,3):
			var p := Vector3(row.x,0,row.y) + axis*Vector3(j*29.,0,42.+cos(j*1.8)*7.)
			p.y = maxf(10.,height(p.x,p.z)+3.)
			if row.x < 0.:
				var dock := Vector3(row.x,0,row.y)+axis*Vector3(j*29.,0,64.)
				model(QUAY,dock,row.z,29./48.,true)
				waterfront.append(AABB(dock+Vector3(-16,0,-15),Vector3(17,11,30)))
				p.y = 10.1
				p = dock+axis*Vector3(0,p.y,-17.)
				for i in [-10.,8.]:
					var at := dock+axis*Vector3(i,1.4,-2.)
					fronds.append(Transform3D(Basis(Vector3.UP,i+j),at))
				if j%2: boats.append(model(BOAT,dock+axis*Vector3(1,0,9.),.5*j,1.12))
			var block_height := (p.y+2.)*.5
			var base := p-Vector3.UP*.48
			for floor_id in 2:
				var w := 29.4-floor_id*1.2
				var at := base-Vector3.UP*(block_height*(1.5-floor_id))
				box(at,Vector3(w,block_height,w),stone).rotation.y = row.z
				box(at+Vector3.UP*block_height*.5,Vector3(w+.6,1.1,w+.6),gold).rotation.y = row.z
			model(PALACE if j%2 else MARKET,p,row.z,.81,true)
			waterfront.append(AABB(p-Vector3(16,p.y,16),Vector3(32,p.y+23,32)))
	foliage(CANOPY,trees)
	foliage(PALM,fronds)

func blocked(p: Vector3) -> bool:
	if hall.blocked(p): return true
	var local_gate: Vector3 = p - Course.GATES[1]
	if absf(local_gate.z) < 8. and absf(local_gate.x)<42. and p.y < 75.:
		if Vector2(local_gate.x,maxf(0.,local_gate.y)).length() > 21.: return true
	if absf(local_gate.x) >= 42. and absf(local_gate.x)<220. and p.y < 54.:
		var span := local_gate.x - signf(local_gate.x)*42.
		if absf(local_gate.z+span*tan(VIADUCT_ANGLE)) < 10.:
			var cut := (p-Course.CUTS[1]).rotated(Vector3.UP,-VIADUCT_ANGLE)
			if Vector2(cut.x,maxf(cut.y,0.)).length()>6.55 or p.y<3.: return true
	for i in [0,2]:
		var local: Vector3 = p-Course.GATES[i]
		if absf(local.z)<8. and absf(local.x)>17. and absf(local.x)<42. and p.y>17. and p.y<34.: return true
	if p.y <= height(p.x,p.z) + 1.5: return true
	for wall in waterfront:
		if wall.has_point(p): return true
	for site: Vector4 in SITES:
		var local := (p - Vector3(site.x,site.y,site.z)) / site.w
		var width := 1.0 - clampf(local.y / 61.0,0.,.8)
		if local.y < 68. and absf(local.x) < 45.*width+2. and absf(local.z) < 38.*width+2.:
			return true
	return false

func ground() -> void:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	const N := 300
	for j in N+1:
		var v := float(j)/N
		var z := 830.0 - 2730.0*v
		for i in N+1:
			var u := float(i)/N*2.-1.
			var x := u*940.0 + pow(u,5)*280.+145.
			var y := height(x,z)
			var c := Color("d9b869").lerp(Color("717a46"),clampf(y*.061,0,1))
			if y < 1.6: c = Color("dfba75")
			if y > 27.: c = Color("526650").lerp(Color("414957"),smoothstep(36,125,y))
			s.set_color(c.srgb_to_linear())
			s.add_vertex(Vector3(x,y,z))
			if i and j:
				var k := j*(N+1)+i
				for t in [k-N-2,k-1,k,k-N-2,k,k-N-1]: s.add_index(t)
	s.generate_normals()
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://shore.gdshader")
	bind_maps(mat,"cliff")
	piece(s.commit(),Vector3.ZERO,Vector3.ONE,mat).layers = 2
	water.shader = preload("res://water.gdshader")
	water.set_shader_parameter("ripples",preload("res://art/ripples.png"))
	water.set_shader_parameter("wind",preload("res://art/lake_wind.png"))
	water.set_shader_parameter("bed",preload("res://art/riverbed.png"))
	water.set_shader_parameter("reflections",surface_view.get_texture())
	var lake := piece(PlaneMesh.new(),Vector3(0,0,-490),Vector3(1370,1,1390),water)
	lake.layers = 2
	lake.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF

func model(scene: PackedScene, at: Vector3, yaw := 0., factor := 1., textured := false) -> Node3D:
	var node := scene.instantiate() as Node3D
	node.position = at
	node.rotation.y = yaw
	node.scale = Vector3.ONE*factor
	if textured:
		for mesh: MeshInstance3D in node.find_children("*","MeshInstance3D",true,false):
			for i in mesh.mesh.get_surface_count():
				var mat := mesh.mesh.surface_get_material(i) as StandardMaterial3D
				if mat and mat.vertex_color_use_as_albedo:
					mesh.set_surface_override_material(i,tiles[1 if mat.metallic > .1 else 0])
	add_child(node)
	return node

func palm(at: Vector3, size: float) -> void:
	palms.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size),at))

func city() -> void:
	for metal in [false,true]:
		var mat := ShaderMaterial.new()
		mat.shader = preload("res://terrace.gdshader")
		bind_maps(mat,"metal" if metal else "stone")
		mat.set_shader_parameter("gilded",metal)
		tiles.append(mat)
	add_child(falls)
	# A single high bank on the east. Leave the opposite side open to the lake.
	for j in 6:
		var z := -25.-j*48.
		var x := 48. if j < 4 else 40.
		model(QUAY,Vector3(x,0,z),-PI*.5,1.,true)
		waterfront.append(AABB(Vector3(x,0,z-24),Vector3(26,17,48)))
		for offset in [-14.,6.]:
			palm(Vector3(x+4.,2.46,z+offset),rng.randf_range(.69,1.12))
		palm(Vector3(x+14.,16.,z+16.),1.08)
		var top := 15.+j*1.4
		box(Vector3(x+40.,(top-4.)*.5,z),Vector3(37,top+4,48),stone)
		model(MARKET if j%2 else PALACE,Vector3(x+31.,top+3.,z),-PI*.5,.99,true)
		waterfront.append(AABB(Vector3(x+24,0,z-24),Vector3(37,top+23,48)))
		if j < 3:
			model(PALACE,Vector3(x+68.,top+8.,z),-PI*.5,1.13,true)
			box(Vector3(x+70.,top*.5,z),Vector3(44,top+10,48),stone)
	# The monuments themselves frame the timed checkpoints.
	for index in [0,2]:
		var gate: Vector3 = Course.GATES[index]
		for side in [-1.,1.]:
			var base := Vector3(gate.x+side*29.,.7,gate.z)
			var bird := model(CONDOR,base,-side*.62,1.16,true)
			bird.scale.x *= .79
			box(base-Vector3.UP*1.5,Vector3(15.,3.,16),stone).rotation.y = bird.rotation.y
			waterfront.append(AABB(base+Vector3(-10,-1,-9),Vector3(20,36,18)))
			var spout := base+Vector3(0,4.3,6.05)
			box(spout,Vector3(3.85,1.6,3.),gold)
			falls.pour(spout+Vector3(0,.78,1.59),3.2,0.,4.5)
	for site: Vector4 in SITES:
		var at := Vector3(site.x,site.y,site.z)
		model(TEMPLE,at,-.46 if site.x>100 else .0,site.w,true)
		box(at-Vector3.UP*(site.y*.5+1.),Vector3(99.*site.w,site.y+2.,92*site.w),stone)
		box(at-Vector3.UP*.6,Vector3(99.5*site.w,1.2,92.5*site.w),gold)
		for side in [-1.,1.]:
			for j in 5:
				palm(at+Vector3(side*46.,-.1,(j-2)*16.)*site.w,rng.randf_range(.9,1.35))
	var court := model(ROYAL_COURT,COURT_ORIGIN,0.,1.,true)
	court.name = "RoyalCourt"
	for side in [-1.,1.]:
		model(QUAY,Vector3(side*44,0,-511),0,1.04,true)
		for j in 3:
			palm(Vector3(side*(26+j*13),16.4,-522),1.12)
		for j in 5:
			for k in 6:
				var p := Vector3(side*(40+k*24),33+21*j,-552-34*j)
				palm(p,rng.randf_range(1.35,1.97))
	for j in 16:
		var y := 12.1-j*.76
		box(Vector3(0,y*.5-.25,-525+j*1.12),Vector3(39,y+.5,1.2),stone)
		for side in [-1.,1.]:
			box(Vector3(side*19,y*.5+.35,-525+j*1.12),Vector3(1.9,y+1.8,1.2),gold)
	for j in 4:
		var z := -369.-j*48.
		for side in [-1.,1.]:
			var x: float = (-85.+j*7.) if side < 0 else (31.+j*7.)
			model(QUAY,Vector3(x,0,z),-side*PI*.5,1.,true)
			waterfront.append(AABB(Vector3(x+minf(0,side*24.),0,z-24),Vector3(24,17,48)))
			model(PALACE if j%2 else MARKET,Vector3(x+side*19.,19.5,z),-side*PI*.5,1.06,true)
			palm(Vector3(x+4.*side,2.5,z-14.),.9)
			palm(Vector3(x+13.*side,16.,z+12.),1.05)
	for p: Vector3 in [Vector3(-53,-62,1.16),Vector3(-91,-95,.9),Vector3(-132,-118,1.3),
			Vector3(-64,-184,.83),Vector3(-182,-226,1.6),Vector3(31,-102,.72),Vector3(14,-222,1.12),
			Vector3(-71,-439,.81),Vector3(35,-403,.7)]:
		boats.append(model(BOAT,Vector3(p.x,0,p.y),rng.randf_range(-.53,.38),p.z))

func shorebirds() -> void:
	var wings := SurfaceTool.new()
	wings.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		for i in 10:
			for k in [0,1,2,2,1,3]:
				var u := (i+float(k%2))*.1
				var span := sin(u*PI*.84)
				wings.add_vertex(Vector3(side*u*1.5,.39*span,
					u*u*.52+(.39 if k>1 else -.16)*(1.-u*u)))
	var mesh := wings.commit()
	var plume := ShaderMaterial.new()
	plume.shader = preload("res://plume.gdshader")
	for i in 11:
		var bird := piece(mesh,Vector3.ZERO,Vector3.ONE*rng.randf_range(.70,1.12),plume)
		bird.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bird.rotation.y = -.97
		bird.set_instance_shader_parameter("phase",i*1.97)
		flock.append(bird)

func animate(seconds: float) -> void:
	for i in boats.size():
		var t := seconds*1.31+i*2.4
		boats[i].position.y = .10*sin(t)
		boats[i].rotation.x = .039*sin(t+.85)
		boats[i].rotation.z = .021*sin(.83*t)
	for i in flock.size():
		var t := fposmod(seconds+i*.54,62.)
		flock[i].position = Vector3(142.-t*13.,68.+sin(t*.83+i)*3.+i*.61,-259.+cos(t*.26)*33.+sin(i*12.)*10.)

func viaduct() -> void:
	var center: Vector3 = Course.GATES[1]
	var origin := Vector3(center.x,0,center.z)
	model(JAGUAR,origin,0,1,true)
	for side in [-1.,1.]:
		var angle := VIADUCT_ANGLE
		var axis := Basis(Vector3.UP,angle)
		for i in (3 if side < 0 else 4):
			var at := origin + Vector3(side*42.,0,0) + axis*Vector3(side*(23.+48.*i),0,0)
			model(AQUEDUCT,at,angle,1,true)
			var spillway := Cascades.new(falls)
			spillway.position = at
			spillway.rotation.y = angle
			add_child(spillway)
			spillway.pour(Vector3(0,52.,11.3),12.,0.,rng.randf_range(12.,18.))
			if i == 0 and side > 0:
				spillway.pour(Vector3(-12.,24.5,8.4),12.,0.,4.)
			for dx in [-18.,13.]:
				palm(at+axis*Vector3(dx,51.7,2.),rng.randf_range(.56,1.08))
		var lip := origin+Vector3(side*34.,24.,6.1)
		box(lip-Vector3(0,1.,1.),Vector3(13.,2.,4.),gold)
		falls.pour(lip+Vector3(0,0,1.2),11.5,0.,12.)
		for j in 5:
			palm(origin + Vector3(side*(33.+j*2.),53.3,-2.-sin(j)*4.),rng.randf_range(.49,1.1))

func foliage(scene: PackedScene, transforms: Array[Transform3D]) -> void:
	preload("res://groves.gd").add_detail(self,scene,transforms)
	var obj := scene.instantiate()
	var model := obj.find_children("*","MeshInstance3D",true,false)[0] as MeshInstance3D
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = model.mesh
	mm.instance_count = transforms.size()
	var mat := mm.mesh.surface_get_material(0) as StandardMaterial3D
	mat.vertex_color_use_as_albedo = true
	for i in transforms.size():
		mm.set_instance_transform(i,transforms[i])
		mm.set_instance_color(i,Color(.58,.72,.64).lerp(Color(1.2,1.14,.93),rng.randf()))
	var batch := MultiMeshInstance3D.new()
	batch.multimesh = mm
	add_child(batch)
	obj.free()

func jungle() -> void:
	var trees: Array[Transform3D] = []
	var shore_rocks := SphereMesh.new()
	shore_rocks.radial_segments = 9
	shore_rocks.rings = 5
	var stones := [material("644938"),material("685e4c"),material("464537")]
	for i in 665:
		var a := rng.randf_range(-1.15,2.36)
		var r := sqrt(rng.randf())*95.
		var x := -239. + cos(a)*r/.78
		var z := -252. + sin(a)*r
		var y := height(x,z)
		if y < -2.: continue
		if y < 4.:
			var rock := piece(shore_rocks,Vector3(x,0,z),Vector3(21,5,15)*rng.randf_range(.45,1.42),stones[i%3])
			rock.rotation = Vector3(.1,a,rng.randf_range(-.46,.46))
		elif i%5 == 0 and y<55.:
			palm(Vector3(x,y-.8,z),rng.randf_range(.8,1.5))
		else:
			var scale_tree := Vector3.ONE*rng.randf_range(.67,1.52)
			trees.append(Transform3D(Basis(Vector3.UP,a).scaled(scale_tree),Vector3(x,y-2.,z)))
	for i in 1250:
		var z := rng.randf_range(-795,20)
		var x := rng.randf_range(-475,423)
		var y := height(x,z)
		if y < 1. or noise.get_noise_2d(z,x)<-.08: continue
		var size := rng.randf_range(.5,1.22)
		var b := Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*size)
		trees.append(Transform3D(b,Vector3(x,y-1.35,z)))
	foliage(CANOPY,trees)
	foliage(PALM,palms)

func markers() -> void:
	# Small pairs of wind pennants indicate the bend well before the timing plane.
	var cloth := SurfaceTool.new()
	cloth.begin(Mesh.PRIMITIVE_TRIANGLES)
	for s in range(1080,int(route.length)-60,46):
		var forward := route.tangent(s)
		var right := forward.cross(Vector3.UP).normalized()
		for side in [-1.,1.]:
			var base: Vector3 = route.point(s)+right*side*19.-Vector3.UP*3.
			for v in [base-forward*4.,base+forward*4.+Vector3.UP*1.6,base+Vector3.UP*2.5]:
				cloth.set_color(Color(1.,.55,.08))
				cloth.add_vertex(v)
	var silk := material("ffffff")
	silk.vertex_color_use_as_albedo = true
	silk.cull_mode = BaseMaterial3D.CULL_DISABLED
	silk.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	piece(cloth.commit(),Vector3.ZERO,Vector3.ONE,silk)
