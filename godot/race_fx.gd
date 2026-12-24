extends Node3D

const TRAIL_TIME := .76
var spray: Array[CPUParticles3D] = []
var cannons: Array[CPUParticles3D] = []
var wake := ImmediateMesh.new()
class Crest:
	var origin: Vector3
	var right: Vector3
	var strength: float
	var age := 0.
	func _init(at: Vector3, axis: Vector3, level: float) -> void:
		origin = at
		right = axis
		strength = level

var track: Array[Crest] = []
var completed := 0

func _ready() -> void:
	var streak := MeshInstance3D.new()
	streak.layers = 2
	streak.mesh = wake
	streak.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(streak)
	var foam := pigment()
	foam.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	streak.material_override = foam
	for side in [-1.,1.]:
		var mist := particles(184,.69)
		mist.gravity = Vector3.DOWN*22.
		mist.initial_velocity_min = 5.
		mist.initial_velocity_max = 13.
		mist.scale_amount_min = .26
		mist.scale_amount_max = 1.25
		mist.spread = 27.
		mist.color = Color(.8,1.,1.)
		var bead := SphereMesh.new()
		bead.radius = .085
		bead.height = .27
		bead.radial_segments = 5
		bead.rings = 2
		mist.mesh = bead
		mist.particle_flag_align_y = true
		spray.append(mist)
		var cannon := particles(260,3.8)
		cannon.position = Vector3(side*17.,18.,-10.)
		cannon.one_shot = true
		cannon.direction = Vector3(-side,.65,0.)
		cannon.spread = 58.
		cannon.explosiveness = .76
		cannon.gravity = Vector3.DOWN*7.
		cannon.initial_velocity_min = 5.
		cannon.initial_velocity_max = 16.
		cannon.angular_velocity_min = -430.
		cannon.angular_velocity_max = 430.
		var paper := QuadMesh.new()
		paper.size = Vector2(.17,.42)
		cannon.mesh = paper
		var colors := Gradient.new()
		colors.colors = PackedColorArray([Color("ffe288"),Color("ef5027"),Color("3ee4ce"),Color("fff7b2")])
		colors.offsets = PackedFloat32Array([0.,.32,.63,1.])
		colors.interpolation_mode = Gradient.GRADIENT_INTERPOLATE_CONSTANT
		cannon.color_initial_ramp = colors
		cannons.append(cannon)

func pigment() -> StandardMaterial3D:
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.vertex_color_use_as_albedo = true
	return mat

func particles(count: int, duration: float) -> CPUParticles3D:
	var effect := CPUParticles3D.new()
	effect.emitting = false
	effect.local_coords = false
	effect.amount = count
	effect.lifetime = duration
	effect.material_override = pigment()
	effect.layers = 2
	effect.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(effect)
	return effect

func reset_course(start: Vector3) -> void:
	track.clear()
	wake.clear_surfaces()
	completed = 0
	for jet in spray: jet.emitting = false
	for i in cannons.size():
		cannons[i].emitting = false
		cannons[i].visible = false
		cannons[i].position = start + Vector3((i*2-1)*17.,6.,-10.)

func tick(race, dt: float, flow: float) -> void:
	if race.lap_times.size() > completed:
		completed = race.lap_times.size()
		for emitter in cannons:
			emitter.visible = true
			emitter.restart()
			emitter.emitting = true
	if race.route.spec.get("water",false): water(race.pos,race.direction,dt,race.running and race.countdown == 0.,flow)

func water(p: Vector3, heading: Vector3, dt: float, active: bool, flow: float) -> void:
	var strength := (1.-smoothstep(1.5,7.,p.y)) if active else 0.
	var right := heading.cross(Vector3.UP).normalized()
	for i in 2:
		var jet := spray[i]
		jet.emitting = strength > .015
		if not jet.emitting: continue
		var side := right*(i*2-1)
		jet.position = (p+side*3.2-heading*1.3)*Vector3(1,0,1)+Vector3.UP*.16
		jet.direction = side + Vector3.UP*(.42+.74*strength)
		jet.scale_amount_max = .52+strength*1.65
	# A subtle pressure wake reaches the water before the wings kick up spray.
	if active: strength = maxf(strength,flow*.52*(1.-smoothstep(7.,18.,p.y)))
	if track.is_empty() and strength == 0.: return
	wake.clear_surfaces()
	# Each point keeps its original bank direction. The two crests continue
	# spreading across the lake even after the dragon turns or pulls up.
	for stamp in track: stamp.age += dt
	while not track.is_empty() and track[0].age > TRAIL_TIME: track.pop_front()
	if strength > 0.:
		var origin := Vector3(p.x,.14,p.z)
		if not track.is_empty() and origin.distance_to(track.back().origin) > 5.: track.clear()
		track.append(Crest.new(origin,right,strength))
	if track.size() < 2: return
	for side in [-1.,1.]:
		wake.surface_begin(Mesh.PRIMITIVE_TRIANGLE_STRIP)
		for stamp in track:
			var age := stamp.age
			var radius := 2.6+age*8.5
			var alpha := stamp.strength*(1.-age/TRAIL_TIME)
			for j in 2:
				wake.surface_set_color(Color(.64,.96,1.,alpha*(.9 if j else .02)))
				wake.surface_add_vertex(stamp.origin+stamp.right*side*(radius-2.+j*2.))
		wake.surface_end()
