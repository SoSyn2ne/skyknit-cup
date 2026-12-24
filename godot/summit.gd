extends RefCounted

static func build(world, route) -> void:
	var material := ShaderMaterial.new()
	material.shader = preload("res://cloudbank.gdshader")
	material.set_shader_parameter("mist",world.falls.curtain.get_shader_parameter("eddies"))
	var cloud := PlaneMesh.new()
	cloud.size = Vector2(2850,1300)
	cloud.subdivide_depth = 64
	cloud.subdivide_width = 128
	var layer: MeshInstance3D = world.piece(cloud,Vector3(165,125,-1550),Vector3.ONE,material)
	layer.layers = 2
	layer.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	for s in [1170.,1215.,1260.]:
		var swirl := MultiMeshInstance3D.new()
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		var stream := QuadMesh.new()
		stream.size = Vector2(.13,5.2)
		stream.subdivide_depth = 3
		batch.mesh = stream
		batch.instance_count = 44
		for i in 44:
			batch.set_instance_transform(i,Transform3D(Basis(Vector3.UP,i*2.4),Vector3.ZERO))
		swirl.multimesh = batch
		swirl.custom_aabb = AABB(Vector3(-22,-30,-22),Vector3(44,60,44))
		var breeze := ShaderMaterial.new()
		breeze.shader = preload("res://thermal.gdshader")
		swirl.material_override = breeze
		swirl.position = route.point(s)
		swirl.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		swirl.visibility_range_end = 260.
		world.add_child(swirl)