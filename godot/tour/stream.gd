extends Node3D

var pennants: Array[Node3D] = []
var blue := StandardMaterial3D.new()

func _init() -> void:
	blue.vertex_color_use_as_albedo = true
	blue.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	blue.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in 3:
		var pin := MeshInstance3D.new()
		pin.mesh = crest(i)
		pin.material_override = blue
		pin.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(pin)
		pennants.append(pin)

func crest(sequence:int) -> ArrayMesh:
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for side in [-1.,1.]:
		for layer in 3:
			var paint: Color = [Color("06465c"),Color("10eff4"),Color("f7fff5")][layer]
			s.set_color(paint)
			for k in 24:
				for uv in [Vector2(0,-1),Vector2(1,-1),Vector2(0,1),Vector2(0,1),Vector2(1,-1),Vector2(1,1)]:
					var t: float = (k+uv.x)/24.
					var a := lerpf(-.86,1.10,t)
					var w := (.135-layer*.047)*pow(1.-absf(2.*t-1.),.55)
					var rad: float = 1.05+w*uv.y
					s.add_vertex(Vector3(side*cos(a)*rad,sin(a)*rad,.045*layer))
	for i in sequence+1:
		var x := (i-sequence*.5)*.20
		s.set_color(Color(.22,1.72,1.88))
		for uv in [Vector2(0,.135),Vector2(-.09,0),Vector2(0,-.135),Vector2(0,-.135),Vector2(.09,0),Vector2(0,.135)]:
			s.add_vertex(Vector3(x+uv.x,1.+uv.y,0))
	return s.commit()

func arrange(r) -> void:
	visible = r.touring
	for i in 3:
		var pin := pennants[i]
		pin.position = r.goals.centers[i]
		pin.basis = Basis.looking_at(r.goals.normals[i],Vector3.UP)
		pin.scale *= r.route.spec.wind[i].w
		pin.hide()

func advance(r) -> void:
	if not visible: return
	for i in 3:
		var gap: float = r.route.spec.wind[i].x - r.distance
		# Closest path distance can lead a tilted or offset aperture. Match
		# the exact crossing plane until the rider actually flies through.
		var ahead:float=(r.goals.centers[i]-r.pos).dot(r.goals.normals[i])
		pennants[i].visible = r.running and gap > -65. and gap < 310. and ahead > -4. and not r.goals.paid
