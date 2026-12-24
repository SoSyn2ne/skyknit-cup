extends Node3D

# The crowd shares one mesh. Arm vertices wave in local space before instancing.
func spectator() -> ArrayMesh:
	var geometry := SurfaceTool.new()
	geometry.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		limb(geometry,Vector3(.14*side,.34,0),Vector3(.19,.7,.23),0.)
		limb(geometry,Vector3(.39*side,1.46,0),Vector3(.14,.83,.17),-.51*side)
	limb(geometry,Vector3(0,.91,0),Vector3(.56,.84,.4),0.)
	limb(geometry,Vector3(0,1.54,0),Vector3(.45,.49,.44),0.)
	limb(geometry,Vector3(0,1.75,0),Vector3(.52,.2,.53),0.)
	geometry.generate_normals()
	return geometry.commit()

func limb(geometry: SurfaceTool, at: Vector3, size: Vector3, angle: float) -> void:
	var basis := Basis(Vector3.FORWARD,-angle)
	var vertices := PackedVector3Array()
	for i in 8:
		var corner := Vector3(i%2,(i>>1)%2,(i>>2)%2)-Vector3.ONE*.5
		vertices.append(at + basis*(corner*size))
	for i in [0,1,3,3,2,0, 4,6,7,7,5,4, 0,2,6,6,4,0, 1,5,7,7,3,1,
			0,4,5,5,1,0, 2,3,7,7,6,2]:
		geometry.add_vertex(vertices[i])

func build(world) -> void:
	world.model(preload("res://art/festival.glb"),Vector3.ZERO,0.,1.,true)
	var rng := RandomNumberGenerator.new()
	rng.seed = 2812
	for s in [-1,1]:
		world.waterfront.append(AABB(Vector3(s*34-7.5,-1,-7.5), Vector3(15,37,15)))
		world.waterfront.append(AABB(Vector3(s*43-7,-1,4),Vector3(14,15,72)))
		for row in 4:
			for j in 43:
				if rng.randf() < .18: continue
				world.stands.append(Vector3(s*(38+row*3),3.35+row*1.4,9+j*1.5))
	for i in 6:
		for j in 19:
			if rng.randf() < .3: continue
			world.stands.append(Vector3(50 if i<4 else 42,2.5,-3-i*48-j*2.4))
	var clothes := [Color("f44642"),Color("22ceac"),Color("ffc937"),Color("ffeed7"),Color("3a63ac")]
	var crowd := MultiMesh.new()
	crowd.transform_format = MultiMesh.TRANSFORM_3D
	crowd.use_colors = true
	crowd.mesh = spectator()
	crowd.instance_count = world.stands.size()
	for i in crowd.instance_count:
		var p: Vector3 = world.stands[i]
		var yaw := -signf(p.x)*PI*.5+rng.randf_range(-.45,.45)
		var axis := Basis(Vector3.UP,yaw).scaled(Vector3.ONE*rng.randf_range(.84,1.24))
		crowd.set_instance_transform(i,Transform3D(axis,p))
		crowd.set_instance_color(i,clothes[rng.randi_range(0,clothes.size()-1)].srgb_to_linear())
	var crowd_node := MultiMeshInstance3D.new()
	crowd_node.multimesh = crowd
	var paint := ShaderMaterial.new()
	paint.shader = preload("res://cheer.gdshader")
	crowd_node.material_override = paint
	crowd_node.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	crowd_node.layers = 2
	add_child(crowd_node)
