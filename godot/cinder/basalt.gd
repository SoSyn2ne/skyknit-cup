extends Node3D

# Distance down the course, bank offset, height above ground, group size.
# The stair clusters focus the line into the saddle. The scattered leaning
# columns along the final hairpin form the silhouette of the Needle Forest.
const COLUMNS := [
	Vector4(35,-37,6,12), Vector4(95,39,7,14),Vector4(121,-43,11,11),
	Vector4(184,42,15,9),Vector4(244,-44,9,14),Vector4(280,43,12,12),
	Vector4(316,-45,24,15),Vector4(379,45,27,13),Vector4(410,57,42,14),
	Vector4(451,-61,33,23),Vector4(493,-52,18,17),Vector4(544,60,49,24),
	Vector4(609,47,19,15),Vector4(652,-64,46,15),Vector4(710,-57,48,21),
	Vector4(756,73,55,24),Vector4(828,62,32,17),Vector4(855,-65,58,25),
	Vector4(937,-57,38,19),Vector4(1020,59,77,26),Vector4(1060,-66,61,15),
	Vector4(1160,80,54,19),Vector4(1197,-89,61,22),Vector4(1274,82,36,16),
	Vector4(1388,-92,83,22),Vector4(1476,72,48,25),Vector4(1539,-68,76,19),
	Vector4(1642,83,51,18),Vector4(1761,-68,67,23),Vector4(1796,67,37,13),
	Vector4(1856,71,61,18),Vector4(1939,72,57,25),Vector4(1990,-53,41,24),
	Vector4(2037,-65,53,16),Vector4(2134,-49,26,17),Vector4(2224,70,33,15),
	Vector4(2315,64,22,16),Vector4(2396,66,31,21),Vector4(2410,-69,37,23),
	Vector4(2584,-58,34,17),Vector4(2640,62,53,19),Vector4(2681,-46,27,17),
	Vector4(2745,-62,75,19),Vector4(2770,51,39,16),Vector4(2846,56,68,23),
	Vector4(2885,-55,42,19),Vector4(2920,-74,82,25),Vector4(2950,54,28,15),
	Vector4(2987,69,66,22),Vector4(3082,-51,48,17),Vector4(3126,-64,79,14),
	Vector4(3149,52,26,13),Vector4(3222,53,35,18),Vector4(3325,-58,21,15),
	Vector4(3404,-43,18,14),Vector4(3455,53,31,15),Vector4(3507,44,12,15),
	Vector4(3570,-54,28,23),Vector4(3660,57,24,14),Vector4(3711,-44,16,17),
	Vector4(3810,43,12,11),Vector4(3897,-38,7,9)
]

var rng := RandomNumberGenerator.new()
var cells: Dictionary[Vector2i,Array] = {}
var instances: Array[Transform3D] = []

static func cell(p: Vector3) -> Vector2i:
	return Vector2i(floori(p.x/48.),floori(p.z/48.))

func build(site) -> void:
	rng.seed = 51828
	for group: Vector4 in COLUMNS:
		var side: Vector3 = site.route.tangent(group.x).cross(Vector3.UP).normalized()
		var line: Vector3 = site.route.point(group.x)
		var axis := side * signf(group.y)
		var slope := rng.randf_range(-.18,.32)
		var big := group.x > 2660. and group.x < 3200.
		if big: slope = rng.randf_range(-.23,.47)
		var width := clampf(group.z*.115,2.65,7.8)
		for i in int(group.w):
			var step := sqrt(float(i))
			var radius := width*rng.randf_range(.62,1.28)
			var spoke := axis.rotated(Vector3.UP,i*2.4)
			var pos: Vector3 = line+side*group.y+spoke*width*step*1.05
			var off := (pos-line).dot(axis)
			if off-radius < 30.: continue
			pos.y = site.ground_at(pos.x,pos.z)
			var h := group.z*(1.-step*.16)*rng.randf_range(.58,1.2)
			if not i: h = group.z
			var lean := axis*slope + spoke*rng.randf_range(-.03,.12)
			if off + lean.dot(axis)*h < 34.: lean = spoke*.023
			stack(pos,radius,h,lean)
	submit(column_mesh(),site.currents,false)
	# Small loose fragments at the lava margins give near-field parallax.
	for i in 1840:
		var s := rng.randf_range(0.,site.route.length)
		var right: Vector3 = site.route.tangent(s).cross(Vector3.UP).normalized()
		var d := rng.randf_range(15.,44.) * (-1 if i%2 else 1)
		var at: Vector3 = site.route.point(s)+right*d
		at.y = site.ground_at(at.x,at.z)
		var r := pow(rng.randf(),2.4)*3.4+.37
		var b := Basis(Vector3.UP,rng.randf()*TAU).rotated(right,rng.randf_range(-.55,.55))
		instances.append(Transform3D(b.scaled_local(Vector3(r,r*.88,r*.91)),at-Vector3.UP*r*.31))
	submit(column_mesh(),site.currents,true)

func stack(at: Vector3, radius: float, height: float, lean: Vector3) -> void:
	var bury := maxf(radius*2.2,6.)
	var basis := Basis(Vector3.UP,rng.randf_range(-.18,.18)+.29)
	basis.x *= radius
	basis.z *= radius*rng.randf_range(.79,1.03)
	basis.y = (Vector3.UP+lean)*(height+bury)
	instances.append(Transform3D(basis,at-(Vector3.UP+lean)*bury))
	# Collision follows the leaning trunk, not its broad bounding rectangle.
	if height < 4.: return
	var end := at+lean*height
	var lo := cell(at.min(end)-Vector3.ONE*(radius+1.))
	var hi := cell(at.max(end)+Vector3.ONE*(radius+1.))
	for x in range(lo.x,hi.x+1):
		for z in range(lo.y,hi.y+1):
			var k := Vector2i(x,z)
			if not cells.has(k): cells[k] = []
			cells[k].append([at,lean,height,radius])

func blocked(p: Vector3) -> bool:
	for part: Array in cells.get(cell(p),[]):
		var at: Vector3 = part[0]
		var h: float = part[2]
		if p.y < at.y-2. or p.y > at.y+h+1.: continue
		var spot: Vector3 = at+part[1]*(p.y-at.y)
		var radius: float = part[3]*(.98-.26*clampf((p.y-at.y)/h,0.,1.))+.6
		if Vector2(p.x-spot.x,p.z-spot.z).length_squared() < radius*radius: return true
	return false

func submit(mesh: Mesh, texture: Texture2D, rubble: bool) -> void:
	var batch := MultiMesh.new()
	batch.mesh = mesh
	batch.transform_format = MultiMesh.TRANSFORM_3D
	batch.use_custom_data = true
	batch.instance_count = instances.size()
	for i in instances.size():
		batch.set_instance_transform(i,instances[i])
		batch.set_instance_custom_data(i,Color(rng.randf(),rng.randf(),rng.randf(),1. if rubble else 0.))
	var view := MultiMeshInstance3D.new()
	view.multimesh = batch
	var mat := ShaderMaterial.new()
	mat.shader = preload("res://cinder/basalt.gdshader")
	mat.set_shader_parameter("currents",texture)
	view.material_override = mat
	if rubble: view.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(view)
	instances.clear()

func column_mesh() -> ArrayMesh:
	var surface := SurfaceTool.new()
	surface.begin(Mesh.PRIMITIVE_TRIANGLES)
	surface.set_smooth_group(-1)
	# A broad foot, a fracture plane below the head and a bevel on the cap.
	var rings: Array[PackedVector3Array] = []
	for section: Vector2 in [Vector2(1.23,-.12),Vector2(.94,.46),Vector2(.89,.76),Vector2(.83,.78),Vector2(.81,.97),Vector2(.67,1.)]:
		var ring := PackedVector3Array()
		for j in 6:
			var a := j*PI/3.
			var tilt := (.052*sin(a)+.04*cos(a-.33))*section.y
			var p := Vector3(cos(a)*section.x,section.y+tilt,sin(a)*section.x)
			ring.append(p)
		rings.append(ring)
	for i in rings.size()-1:
		for j in 6:
			var a := rings[i][j-1]
			var b := rings[i][j]
			var c := rings[i+1][j]
			var d := rings[i+1][j-1]
			for p in [a,b,c,a,c,d]: surface.add_vertex(p)
	for i in range(1,5):
		for j in [0,i,i+1]: surface.add_vertex(rings[-1][j])
	surface.generate_normals()
	surface.index()
	return surface.commit()
