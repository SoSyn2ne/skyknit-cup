extends Node3D

# The large fountains are to either side of the saddle and cast a silhouette
# above the skyline on approach. The smaller ones follow the lava gullies.
const SITES := [
	Vector4(64,-1082,152,32),Vector4(226,-1093,119,31),Vector4(104,-1128,73,27),
	Vector4(295,-1171,95,22),Vector4(347,-1120,54,23),Vector4(-373,-1068,96,34),
	Vector4(-26,-696,58,17),Vector4(153,-801,48,16),Vector4(480,-1110,82,21),
	Vector4(585,-1000,46,23),Vector4(652,-748,35,14),Vector4(668,-305,21,12),
	Vector4(562,-241,33,11),Vector4(506,-24,45,19),Vector4(232,198,18,13),
	Vector4(588,130,16,8),Vector4(515,189,12,7),
]
var fire := ShaderMaterial.new()
var ash := ShaderMaterial.new()
var rng := RandomNumberGenerator.new()

func build(site) -> void:
	rng.seed = 7417
	fire.shader = preload("res://cinder/ejecta.gdshader")
	ash.shader = preload("res://cinder/ash.gdshader")
	ash.set_shader_parameter("currents",site.currents)
	var arcs := SurfaceTool.new()
	arcs.begin(Mesh.PRIMITIVE_TRIANGLES)
	# One ribbon segment is the distance a particle travels during a fraction
	# of its flight. The shader evaluates the parabola for every vertex.
	for i in 6:
		for p in [Vector2(-1,0),Vector2(1,0),Vector2(1,1),Vector2(-1,0),Vector2(1,1),Vector2(-1,1)]:
			arcs.add_vertex(Vector3(p.x,(i+p.y)/6.,0.))
	var jets := arcs.commit()
	var particles: Array[Transform3D] = []
	var data := PackedColorArray()
	var smoke: Array[Transform3D] = []
	var details := PackedColorArray()
	for vent: Vector4 in SITES:
		var p := Vector3(vent.x,site.ground_at(vent.x,vent.y)-3.,vent.y)
		for i in (78 if vent.z >= 64. else 31):
			var a := rng.randf_range(0.,TAU)
			var height := rng.randf_range(.28,1.02)*vent.z
			var reach := rng.randf_range(.18,1.63)*vent.w
			var width := rng.randf_range(.27,1.28)*vent.z*.011
			var source := p+Vector3(sin(a),0,cos(a))*vent.w*.08
			var shape := Basis(Vector3.UP,a).scaled_local(Vector3(width,height,reach))
			particles.append(Transform3D(shape,source))
			data.append(Color(rng.randf(),rng.randf(),rng.randf(),0.))
		if vent.z >= 62.:
			for k in 10:
				var extent := vent.z*rng.randf_range(.68,1.19)
				var at := p + Vector3(rng.randf_range(-22.,22.),0.,rng.randf_range(-12.,12.))
				smoke.append(Transform3D(Basis.IDENTITY.scaled(Vector3.ONE*extent),at))
				details.append(Color((k+rng.randf())/10.,rng.randf(),rng.randf(),rng.randf()))
	# Drifting near-field embers. They are part of the world and are never
	# drawn on top of scenery or the player.
	for i in 1540:
		var s := rng.randf_range(0.,site.route.length)
		var right: Vector3 = site.route.tangent(s).cross(Vector3.UP).normalized()
		var pos: Vector3 = site.route.point(s)+right*rng.randf_range(-26.,26.)
		pos.y = site.ground_at(pos.x,pos.z)-.7
		var shape := Basis(Vector3.UP,rng.randf()*TAU)
		shape = shape.scaled_local(Vector3(rng.randf_range(.032,.117),rng.randf_range(8.,42.),rng.randf_range(.8,6.)))
		particles.append(Transform3D(shape,pos))
		data.append(Color(rng.randf(),rng.randf(),rng.randf(),1.))
	add_batch(jets,fire,particles,data)
	add_batch(QuadMesh.new(),ash,smoke,details)

func add_batch(mesh: Mesh, mat: Material, transforms: Array[Transform3D], params: PackedColorArray) -> void:
	var batch := MultiMesh.new()
	batch.mesh = mesh
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_custom_data = true
	batch.instance_count = transforms.size()
	for i in transforms.size():
		batch.set_instance_transform(i,transforms[i])
		batch.set_instance_custom_data(i,params[i])
	var display := MultiMeshInstance3D.new()
	display.multimesh = batch
	display.material_override = mat
	display.custom_aabb = AABB(Vector3(-760.,-90.,-1630.),Vector3(1890.,1120.,2130.))
	display.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(display)

func animate(seconds: float) -> void:
	fire.set_shader_parameter("clock",seconds)
	ash.set_shader_parameter("clock",seconds)
