extends Node3D

const ORIGIN := Vector3(0,173,-779)
var doors: Array[Node3D] = []
var bases: Array[float] = []
var opening := 0.
var room := Node3D.new()

func _ready() -> void:
	var parent = get_parent()
	var gate := load("res://art/solar_gate.glb") as PackedScene
	if gate:
		var entry: Node3D = parent.model(gate,ORIGIN,0.,1.,true)
		for id in ["LeftDoor","RightDoor"]:
			var leaf := entry.find_child(id,true,false) as Node3D
			assert(leaf != null,id)
			doors.append(leaf)
			bases.append(leaf.position.x)
	add_child(room)
	for i in 6:
		var lamp := OmniLight3D.new()
		lamp.position = Vector3(15 if i%2 else -15,204,-804-i*35)
		lamp.light_color = Color("ffca78") if i%3 != 2 else Color("a3ecfa")
		lamp.light_energy = 3.4
		lamp.omni_range = 64
		lamp.omni_attenuation = 1.22
		room.add_child(lamp)
	var shaft := QuadMesh.new()
	shaft.size = Vector2(38,54)
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://sunlight.gdshader")
	shaft.material = mat
	for z in [-820,-868,-911,-940,-976]:
		var beam := MeshInstance3D.new()
		beam.mesh = shaft
		beam.position = Vector3(0,197,z)
		beam.rotation.z = -.47
		beam.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		room.add_child(beam)
	var motes := GPUParticles3D.new()
	var drift := ParticleProcessMaterial.new()
	drift.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	drift.emission_box_extents = Vector3(44,22,106)
	drift.gravity = Vector3(.06,.045,0)
	drift.scale_min = .35
	drift.scale_max = 1.02
	motes.position = Vector3(0,195,-890)
	motes.visibility_aabb = AABB(Vector3(-55,-30,-120),Vector3(110,60,240))
	motes.process_material = drift
	motes.amount = 1750
	motes.lifetime = 6.
	motes.preprocess = 5.
	var fleck := SphereMesh.new()
	fleck.radial_segments = 5
	fleck.rings = 2
	fleck.height = .19
	fleck.radius = .069
	var dust := StandardMaterial3D.new()
	dust.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	dust.albedo_color = Color(3.8,2.2,.42)
	fleck.material = dust
	motes.draw_pass_1 = fleck
	room.add_child(motes)

func approach(p: Vector3, env: Environment) -> void:
	var depth := -p.z
	var factor := 1.-smoothstep(55.,105.,absf(p.x))
	opening = smoothstep(594.,745.,depth)*(1.-smoothstep(846.,945.,depth))*factor
	for i in doors.size():
		doors[i].position.x = bases[i] + (-29. if i == 0 else 29.)*opening
	room.visible = absf(depth-890.) < 410. and absf(p.x)<215.
	var inside := smoothstep(748.,809.,depth)*(1.-smoothstep(960.,1019.,depth))*factor
	get_parent().fill.light_energy = .73*(1.-inside)
	env.ambient_light_energy = .40+.34*inside
	env.tonemap_exposure = .61+.14*inside

func blocked(p: Vector3) -> bool:
	var depth := -p.z
	if depth < 520. or depth > 1009. or absf(p.x)>94.: return false
	if depth < 778.:
		if depth >= 776. and absf(p.x)+1.5 > opening*29.: return true
		return p.y < minf(175.,16.+(depth-525.)*.65) + (26. if absf(p.x)>25. else 0.)
	var width := 24. if depth <= 797. or depth >= 987. else 42.
	if p.y < 176. or p.y > 216. or absf(p.x) > width: return true
	if p.x >= 29. and depth >= 961. and depth <= 987.: return true
	var radius := 8. if p.y < 179. or p.y > 213. else 6.5
	var at := Vector2(p.x,depth)
	return at.distance_to(Vector2(9,842)) < radius or at.distance_to(Vector2(-9,928)) < radius
