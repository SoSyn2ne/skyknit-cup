extends Node3D

# Share one small tile across the spillways, mist and impact eddies.
var curtain := ShaderMaterial.new()
var spray := ShaderMaterial.new()
var foam := ShaderMaterial.new()

func _init(shared: Node3D = null) -> void:
	if shared:
		curtain = shared.curtain
		spray = shared.spray
		foam = shared.foam
		return
	var turbulence := FastNoiseLite.new()
	turbulence.seed = 1741
	turbulence.frequency = .071
	turbulence.fractal_octaves = 4
	var image := turbulence.get_seamless_image(256, 256)
	image.generate_mipmaps()
	var tile := ImageTexture.create_from_image(image)
	curtain.shader = preload("res://falls.gdshader")
	spray.shader = preload("res://spray.gdshader")
	foam.shader = spray.shader
	foam.set_shader_parameter("ground", true)
	for mat: ShaderMaterial in [curtain, spray, foam]:
		mat.set_shader_parameter("eddies", tile)
	curtain.render_priority = 2
	foam.render_priority = 3
	spray.render_priority = 4

func _sheet(at: Vector3, size: Vector2, mat: ShaderMaterial) -> MeshInstance3D:
	var mesh := PlaneMesh.new()
	mesh.orientation = PlaneMesh.FACE_Y if mat == foam else PlaneMesh.FACE_Z
	mesh.size = size
	mesh.material = mat
	var obj := MeshInstance3D.new()
	obj.mesh = mesh
	obj.position = at
	obj.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(obj)
	return obj

func pour(lip: Vector3, width: float, bottom: float, reach: float) -> void:
	var drop := lip.y - bottom
	if drop <= 0.0 or width <= 0.0: return
	var water := _sheet(lip, Vector2(width, drop), curtain)
	var surface := water.mesh as PlaneMesh
	surface.subdivide_width = clampi(ceili(width * 1.6), 12, 64)
	surface.subdivide_depth = clampi(ceili(drop * .7), 14, 44)
	water.set_instance_shader_parameter("span", Vector3(width, drop, reach))
	water.custom_aabb = AABB(Vector3(-width*.7-1, -drop-1, -1), Vector3(width*1.4+2, drop+2, reach+4))

	var impact := Vector3(lip.x, bottom, lip.z + reach)
	var radius := minf(drop * .48, sqrt(width * drop) * .52)
	_sheet(impact + Vector3.UP*.09, Vector2(width*1.25+radius*2.2, radius*2.3), foam)
	# Two offset curtains of drifting spray. Keep the nearer one lower and wider.
	for i in 2:
		var height := radius * (1.15 if i == 0 else .74)
		var at := impact + Vector3(0, height*.43, radius*(.08+i*.27))
		_sheet(at, Vector2(width*1.22+radius*(1.0+i*.4), height), spray)
