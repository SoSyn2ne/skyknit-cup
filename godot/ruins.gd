extends RefCounted

# (east, elevation, north, radius) of the exposed banks of the lagoon.
const BANKS := [
	Vector4(329,27,629,63),Vector4(612,11,618,77),Vector4(323,12,398,59),
	Vector4(626,19,357,70),Vector4(369,8,282,49),Vector4(569,6,229,38)
]

static func build(world, _route) -> void:
	var trees: Array[Transform3D] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 2410
	for site: Vector4 in BANKS:
		var r := site.w
		var center := Vector3(site.x,site.y,-site.z)
		world.waterfront.append(AABB(center-Vector3(r,site.y,r),Vector3(r*2,site.y+1,r*2)))
		if r > 50.:
			world.waterfront.append(AABB(center-Vector3(45,0,29),Vector3(72,41,57)))
			if site.x in [329.,626.]:
				world.waterfront.append(AABB(center+Vector3(-44,40,-12),Vector3(29,37,24)))
			for j in 9:
				var a := j*TAU/9
				var base := center+Vector3(cos(a)*12,20+6*sin(3*a),sin(a)*12)
				trees.append(Transform3D(Basis(Vector3.UP,a).scaled(Vector3.ONE*rng.randf_range(2.7,4.2)),base))
		for i in 59:
			var a := rng.randf()*TAU
			var p := center+Vector3(cos(a),0,sin(a))*rng.randf_range(.39,.78)*r
			if i%5 == 0:
				world.palm(p,rng.randf_range(1.2,2.1))
			else:
				trees.append(Transform3D(Basis(Vector3.UP,a).scaled(Vector3.ONE*rng.randf_range(.6,1.45)),p))
	world.foliage(world.CANOPY,trees)
	world.waterfront.append(AABB(Vector3(442,0,-513),Vector3(56,26,26)))
	world.waterfront.append(AABB(Vector3(441,49,-517),Vector3(58,19,34)))
	for x in [443.,481.]:
		world.waterfront.append(AABB(Vector3(x,26,-512),Vector3(16,23,24)))
	var spill := preload("res://cascades.gd").new(world.falls)
	spill.position = Vector3(470,0,-500)
	spill.rotation.y = PI
	world.add_child(spill)
	for x in [-18.,18.]:
		spill.pour(Vector3(x,25.86,13.),7.5,0.,6.)
		world.falls.pour(Vector3(470+x,25.86,-487),7.5,0.,6.)
