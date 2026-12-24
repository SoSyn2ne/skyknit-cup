extends RefCounted

# Supplement the silhouette meshes in eldorado_trees.py with a near field
# of cutouts. One shared mesh per species and a draw call per visible grove.
static var meshes := {}

static func add_detail(world, scene: PackedScene, transforms: Array[Transform3D]) -> void:
	var palm: bool = scene == world.PALM
	if not meshes.has(palm): meshes[palm] = sprigs(palm)
	var cells := {}
	for t in transforms:
		if t.origin.y < -2.: continue
		var key := Vector2i(floori(t.origin.x/110.),floori(t.origin.z/110.))
		if not cells.has(key): cells[key] = []
		cells[key].append(t)
	for group in cells.values():
		var batch := MultiMesh.new()
		batch.transform_format = MultiMesh.TRANSFORM_3D
		batch.mesh = meshes[palm]
		batch.use_colors = true
		batch.instance_count = group.size()
		for i in group.size():
			batch.set_instance_transform(i,group[i])
			batch.set_instance_color(i,Color(.71,.85,.84).lerp(Color(1.,1.,.87),.5+.5*sin(i*2.371)))
		var patch := MultiMeshInstance3D.new()
		patch.multimesh = batch
		patch.visibility_range_end = 285.
		patch.layers = 2
		patch.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		world.add_child(patch)

static func card(st: SurfaceTool, base: Vector3, span: Vector3, reach: Vector3, tile: int) -> void:
	var corner := Vector2(tile%2,tile/2)*.5
	var normal := span.cross(reach).normalized()
	for k in [0,1,2,2,1,3]:
		var uv := Vector2(k%2,k/2)
		st.set_uv(corner + uv*.48 + Vector2.ONE*.01)
		st.set_normal(normal)
		st.add_vertex(base + span*(uv.x-.5) + reach*uv.y)

static func stem(st: SurfaceTool, a: Vector3, b: Vector3, radius: float) -> void:
	var dir := (b-a).normalized()
	var axis := dir.cross(Vector3.FORWARD).normalized()
	for i in 4:
		for k in [0,1,2,2,1,3]:
			var uv := Vector2(k%2,k/2)
			var n := axis.rotated(dir,(i+uv.x)*PI*.5)
			st.set_uv(Vector2(.52,.52)+uv*.46)
			st.set_normal(n)
			st.add_vertex(a.lerp(b,uv.y)+n*radius*(1.-uv.y*.52))

static func sprigs(palm: bool) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var root := Vector3(1.59,10.65,.40) if palm else Vector3(.31,5.65,.32)
	var count := 11 if palm else 7
	for i in count:
		var radial := Vector3.RIGHT.rotated(Vector3.UP,TAU*i/count+.14)
		var side := radial.cross(Vector3.UP)
		if palm:
			var tip := root + radial*2.2 + Vector3.UP*(1.1+.58*sin(i*5.))
			card(st,root,side*1.74,tip-root,1)
			card(st,tip,side*1.9,radial*3.3-Vector3.UP*(2.45+sin(i*4.)),1)
		else:
			var joint := root + radial*3.9 + Vector3.UP*(1.55+.57*cos(i*2.))
			var twig := joint + radial*2.6 + side*.52 + Vector3.UP*.97
			stem(st,root,joint,.18)
			stem(st,joint,twig,.105)
			for j in 4:
				var lift := Vector3.UP*(j*.93-.97)
				card(st,twig,side*1.6+lift*.27,radial*2.23+lift+side*(j-1.5),0)
	# Low rosettes are anchored to the foot of the existing plant.
	for i in 8:
		var dir := Vector3.RIGHT.rotated(Vector3.UP,i*2.4)
		var across := dir.cross(Vector3.UP)
		card(st,Vector3.UP*.07,across*1.25,dir*1.86+Vector3.UP*(1.37+.67*sin(i*5.)),0)
		if i%3 == 0:
			var end := dir*1.14 + Vector3.UP*(1.31+.46*sin(i*5.))
			card(st,end,across*.83,(Vector3.UP-dir)*.58,2)
	var m := ShaderMaterial.new()
	m.shader = preload("res://leaf.gdshader")
	m.set_shader_parameter("atlas",preload("res://art/leaf_atlas.png"))
	st.set_material(m)
	return st.commit()
