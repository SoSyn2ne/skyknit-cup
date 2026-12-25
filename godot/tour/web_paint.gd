extends RefCounted

# The GLB palette is stored in linear COLOR_0. Compatibility expects sRGB
# from a material, even when imported vertex colours are linear. Apply this
# only to plain painted surfaces, after assigning the region's shader masks.
const PAINT := preload("res://tour/web_paint.gdshader")
var double_sided: Shader

func added(node: Node) -> void:
	if node is MeshInstance3D or node is MultiMeshInstance3D:
		paint.call_deferred(node)

func paint(node) -> void:
	if not is_instance_valid(node) or node.material_override: return
	var mesh: Mesh
	if node is MeshInstance3D:
		mesh = node.mesh
	elif node.multimesh:
		mesh = node.multimesh.mesh
	if not mesh is ArrayMesh or not mesh.resource_path.contains(".glb"): return
	for index in mesh.get_surface_count():
		var base := mesh.surface_get_material(index) as StandardMaterial3D
		if not base or not base.vertex_color_use_as_albedo or base.albedo_texture: continue
		if node is MeshInstance3D:
			if not node.get_surface_override_material(index):
				node.set_surface_override_material(index, pigment(base))
		elif mesh.get_surface_count() == 1:
			node.material_override = pigment(base)

func pigment(base: StandardMaterial3D) -> ShaderMaterial:
	if base.has_meta(&"tour_paint"): return base.get_meta(&"tour_paint")
	var mat := ShaderMaterial.new()
	if base.cull_mode == BaseMaterial3D.CULL_DISABLED:
		if not double_sided:
			double_sided = Shader.new()
			double_sided.code = PAINT.code.replace("cull_back", "cull_disabled")
		mat.shader = double_sided
	else:
		mat.shader = PAINT
	var glow := base.emission.srgb_to_linear() * base.emission_energy_multiplier if base.emission_enabled else Color.BLACK
	var tint := base.albedo_color.srgb_to_linear()
	mat.set_shader_parameter("tint", Vector3(tint.r, tint.g, tint.b))
	mat.set_shader_parameter("finish", Vector3(base.roughness, base.metallic, base.metallic_specular))
	mat.set_shader_parameter("light", Vector3(glow.r, glow.g, glow.b))
	base.set_meta(&"tour_paint", mat)
	return mat
