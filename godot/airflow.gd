extends Node2D

# A few sunlit threads moving from the flight vector past the camera.
# Distance, rather than a wall clock, keeps them attached to the race on pause.
const COUNT := 32
var travel := 0.
var strength := 0.
var focus := Vector2(.5,.5)
var edges := PackedVector2Array()
var seeds := PackedVector3Array()

func _ready() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 3081
	for i in COUNT:
		var left := i%2 == 0
		var edge := Vector2(0. if left else 1., rng.randf_range(.25,.79 if left else .94))
		if i%8 < 2:
			edge = Vector2(rng.randf_range(.23,.36) if left else rng.randf_range(.64,.83),1.)
		edges.append(edge)
		seeds.append(Vector3(fposmod(i*.618034,1.),rng.randf_range(.56,1.),rng.randi_range(17,25)))
	visible = false

func advance(meters: float, amount: float, heading: Vector2) -> void:
	strength = clampf(amount,0.,1.)
	visible = strength > .012
	if not visible:
		travel = 0.
		return
	# The true vanishing point shifts toward the turn. Clamp it on hairpins
	# so even a reversed heading cannot cast a line across the next marker.
	focus = heading.clamp(Vector2(.4,.36),Vector2(.6,.58))
	travel += meters
	queue_redraw()

func _draw() -> void:
	var extent := get_viewport_rect().size
	var tint := Color(.79,.96,1.).lerp(Color(1.,.89,.64),smoothstep(.51,1.,strength))
	for i in COUNT:
		var visibility := 1. if i%3 == 0 else smoothstep(.28,.92,strength)
		if visibility <= 0.: continue
		var seed := seeds[i]
		var age := fposmod(travel/seed.z+seed.x,1.)
		# Project a constant depth step. Near wisps expand faster than far ones.
		var depth := 1.64-.82*age
		var ray := edges[i]-focus
		var a := (focus+ray/depth)*extent
		var b := (focus+ray/(depth-(.054+.19*strength)*seed.y))*extent
		var width := (b-a).orthogonal().normalized()*extent.y*(.00072+.00138*strength)*seed.y
		var tip := a.lerp(b,.77)
		var alpha := visibility*smoothstep(0.,.24,age)*(1.-smoothstep(.79,1.,age))
		var glow := Color(tint,alpha*(.18+.43*strength)*seed.y)
		var clear := Color(tint,0.)
		draw_primitive(PackedVector2Array([a,tip-width,b,tip+width]),
			PackedColorArray([clear,glow,clear,glow]),PackedVector2Array())
