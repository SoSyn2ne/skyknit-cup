extends RefCounted

const SITES := [
	Vector4(-132,199,-1195,85),Vector4(265,222,-1115,101),Vector4(265,222,-1465,104),
	Vector4(472,265,-1430,110),Vector4(88,231,-1430,84),Vector4(459,154,-1070,67)
]

static func build(world, _route) -> void:
	var trees: Array[Transform3D] = []
	var blooms: Array[Transform3D] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 339
	for v: Vector4 in SITES:
		var r := v.w
		var center := Vector3(v.x,v.y,v.z)
		world.waterfront.append(AABB(Vector3(v.x-r,-1,v.z-r),Vector3(r*2,v.y+17,r*2)))
		for i in 95:
			var a := rng.randf()*TAU
			var layer := i%3
			var dir := Vector3(cos(a),0,sin(a))
			var p := center + dir * r * (.84-.16*layer) + Vector3.UP*(10*layer-4.5)
			if i%4 == 0:
				world.palm(p,rng.randf_range(.84,1.54))
			elif i%3 != 2:
				trees.append(Transform3D(Basis(Vector3.UP,a).scaled(Vector3.ONE*rng.randf_range(.5,1.24)),p))
			for j in 6:
				var at := p + dir * r*.05 + Vector3.UP.cross(dir)*(j-3)*1.4 + Vector3.UP*.27
				blooms.append(Transform3D(Basis(Vector3.UP,a).scaled(Vector3(1.8,rng.randf_range(1.4,4.),1.8)),at))
	for side in [-1.,1.]:
		world.waterfront.append(AABB(Vector3(251,210,-1290+side*46-12),Vector3(28,90,24)))
	for i in range(-5,6):
		world.waterfront.append(AABB(Vector3(253,199,-1302+i*24),Vector3(24,22+.96*i*i,24)))
	for v: Vector3 in [Vector3(912,176,53),Vector3(1040,225,81),Vector3(1168,201,36)]:
		world.waterfront.append(AABB(Vector3(639,-1,-v.x-64),Vector3(252,v.y+12,128)))
		var spill := preload("res://cascades.gd").new(world.falls)
		spill.rotation.y = -PI*.5
		spill.position = Vector3(648,0,-v.x)
		world.add_child(spill)
		spill.pour(Vector3(0,v.y+1.6,0),v.z,0.,18.)
		for i in 56:
			var at := Vector3(rng.randf_range(670,829),v.y+1.,-v.x+signf(i-27.5)*rng.randf_range(47.,63.))
			trees.append(Transform3D(Basis(Vector3.UP,rng.randf()*TAU).scaled(Vector3.ONE*rng.randf_range(.75,1.9)),at))
	# Keep the pool and the dive line clear between the two headlands.
	for ledge in [Vector3(638,193,-1104),Vector3(637,135,-973)]:
		world.waterfront.append(AABB(ledge-Vector3(11,31,30),Vector3(25,62,60)))
	# Low groups of wind-shaped trees rooted on the outer banks of the headrace.
	for v: Vector3 in [Vector3(912,176,53),Vector3(1040,225,81),Vector3(1168,201,36)]:
		for side in [-1.,1.]:
			for j in 14:
				var foot := Vector3(658.+j*5.,v.y+2.,-v.x+side*(v.z*.5+8.+rng.randf_range(-3.,3.)))
				var size := rng.randf_range(.67,1.68)
				trees.append(Transform3D(Basis(Vector3.UP,j*2.4).scaled(Vector3(size,size*.87,size)),foot))
	world.foliage(world.CANOPY,trees)
	var batch := MultiMesh.new()
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_colors = true
	var flower := SphereMesh.new()
	flower.radial_segments = 5
	flower.rings = 2
	var pigment := StandardMaterial3D.new()
	pigment.vertex_color_use_as_albedo = true
	flower.material = pigment
	batch.mesh = flower
	batch.instance_count = blooms.size()
	for i in blooms.size():
		batch.set_instance_transform(i,blooms[i])
		batch.set_instance_color(i,[Color("ff4275"),Color("fdb828"),Color("ec4939")][(i/36)%3])
	var beds := MultiMeshInstance3D.new()
	beds.multimesh = batch
	world.add_child(beds)
