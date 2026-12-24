extends RefCounted

# Footprints and spectator lines correspond to tools/blender/bazaar.py.
static func build(world, _route) -> void:
	for z in range(-150,71,44):
		quay(world,377,z,1)
		quay(world,543,z,-1)
	for x in range(130,351,44): quay(world,x,111,0)
	for x in range(109,374,44): quay(world,x,307,2)
	quay(world,401,263,2)
	quay(world,446,219,2)
	quay(world,490,175,2)
	world.waterfront.append(AABB(Vector3(242,27,-76+208),Vector3(20,12,152)))
	for sign_z in [-1.,1.]:
		var pier := Vector3(252,0,208+sign_z*63.)
		world.waterfront.append(AABB(pier-Vector3(13,0,13),Vector3(26,34,26)))
		world.waterfront.append(AABB(Vector3(242,34,201+sign_z*52),Vector3(20,36,14)))
		for i in 8:
			var bottom := 27.35-i*i*.46
			var at := Vector3(243,bottom,206.4+sign_z*(29.+i*2.9))
			world.waterfront.append(AABB(at,Vector3(18,34.-bottom,3.2)))
	for p: Vector3 in [Vector3(412,0,-117),Vector3(507,0,-83),Vector3(358,0,147),
			Vector3(326,0,268),Vector3(168,0,270),Vector3(118,0,149),Vector3(473,0,177)]:
		world.boats.append(world.model(world.BOAT,p,p.x*.65,1.3))

static func quay(world, x: float, z: float, turns: int) -> void:
	var axis := Basis(Vector3.UP,turns*PI*.5)
	var base := Vector3(x,0,z)
	var half := (axis*Vector3(22,0,28)).abs()
	world.waterfront.append(AABB(base-half,half*2.+Vector3.UP*3.))
	var walls := (axis*Vector3(18,0,11)).abs()
	world.waterfront.append(AABB(base+axis*Vector3(0,3,-10)-walls,walls*2.+Vector3.UP*35))
	var tents := (axis*Vector3(16,0,4)).abs()
	world.waterfront.append(AABB(base+axis*Vector3(0,3,14)-tents,tents*2.+Vector3.UP*8))
	for i in range(-18,19,6):
		world.stands.append(base+axis*Vector3(i,3.,24.))
	for side in [-1.,1.]:
		world.palm(base+axis*Vector3(19.2*side,3.,12.),world.rng.randf_range(.8,1.4))
