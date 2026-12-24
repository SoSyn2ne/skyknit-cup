extends Node3D

const LOCATION := Vector3(562,38,173)
const ANGLE := -2.47
var wheel := preload("res://art/cinder/turbine.glb").instantiate() as Node3D
var stream := ShaderMaterial.new()

func build(currents: Texture2D) -> void:
	name = "Foundry"
	position = LOCATION
	rotation.y = ANGLE
	add_child(preload("res://art/cinder/foundry.glb").instantiate())
	wheel.name = "Wheel"
	wheel.position = Vector3(0,46,10)
	add_child(wheel)
	stream.shader = preload("res://cinder/molten.gdshader")
	stream.set_shader_parameter("currents",currents)
	var sheet := SurfaceTool.new()
	sheet.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		# A horizontal outflow at the lip accelerates under gravity, stretching
		# into a curtain. The lower end meets the channel baked into the bank.
		for step in 48:
			for band in 14:
				for corner in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
					var t: float = (step+corner.x)/48.
					var width: float = (band+corner.y)/7.-1.
					var x: float = side*47.+width*(4.86-1.27*t+1.68*smoothstep(.8,1.,t))
					var y := 66.35-94.*t*t
					var z := 2.46+14.65*t+t*(1.-absf(width))*1.6
					sheet.set_uv(Vector2(width,t))
					sheet.add_vertex(Vector3(x,y,z))
		var glow := OmniLight3D.new()
		glow.position = Vector3(side*47.,54.,13.)
		glow.light_color = Color("ff5719")
		glow.omni_range = 43.
		glow.light_energy = 4.
		add_child(glow)
	var falls := MeshInstance3D.new()
	sheet.index()
	falls.mesh = sheet.commit()
	falls.material_override = stream
	falls.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(falls)

func animate(seconds: float) -> void:
	wheel.rotation.z = -seconds*.274
	stream.set_shader_parameter("clock",seconds)

func blocked(p: Vector3) -> bool:
	var local := transform.affine_inverse()*p
	if local.z < -26. or local.z > 16. or absf(local.x) > 74.: return false
	if local.z < 5.: return local.y < (111. if absf(local.x)>35. else 89.)
	if absf(absf(local.x)-47.) < 5. and local.y < 67.: return true
	return Vector2(local.x,local.y-46.).length_squared() < 36.*36.
