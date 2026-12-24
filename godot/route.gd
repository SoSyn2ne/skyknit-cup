extends RefCounted

const NAMES := ["황금 항구","재규어 수로교","궁전 대계단","태양의 왕좌","공중 정원","태양 절벽","황금 유적","수상 시장","황금 항구"]
const NODES := [
	Vector3(0,12,0),Vector3(0,14,-90),Vector3(0,16,-174),
	Vector3(-36,25,-316),Vector3(8,28,-497),Vector3(0,48,-546),
	Vector3(0,183,-750),Vector3(0,196,-782),Vector3(-18,196,-842),
	Vector3(18,196,-928),Vector3(0,196,-1000),Vector3(0,215,-1110),
	Vector3(100,245,-1240),Vector3(280,260,-1290),Vector3(470,250,-1240),
	Vector3(590,230,-1090),Vector3(580,105,-900),Vector3(485,70,-705),
	Vector3(410,38,-500),Vector3(515,22,-350),Vector3(440,16,-180),
	Vector3(470,17,40),Vector3(335,15,190),Vector3(165,14,210),
	Vector3(36,12,150),Vector3(0,12,90)
]
const TIMING := [2,3,4,6,8,9,11,13,15,16,17,18,19,20,21,22,24,0]
const ZONES := [0,2,4,7,10,15,17,20,24]
const Catalog = preload("res://tour/catalog.gd")
const STRAIGHT := {0:Vector3.FORWARD, 3:Vector3.FORWARD, 7:Vector3.FORWARD, 8:Vector3.FORWARD, 9:Vector3.FORWARD, 10:Vector3.FORWARD}
var id: String
var spec: Dictionary
var title: String
var world_path: String
var music_path: String
var bounds: Rect2
var names: Array
var curve := Curve3D.new()
var sections := PackedFloat32Array()
var gates := PackedFloat32Array()
var length: float

func _init(course_id := "eldorado") -> void:
	id = course_id
	spec = Catalog.BOOK[id]
	title = spec.title
	world_path = spec.world
	music_path = spec.music
	var shape = spec.get("path")
	names = shape.NAMES if shape else NAMES
	var nodes: Array = shape.NODES if shape else NODES
	var straight: Dictionary = shape.STRAIGHT if shape else STRAIGHT
	curve.bake_interval = 1.8
	for i in nodes.size():
		var a: Vector3 = nodes[i] - nodes[i-1]
		var b: Vector3 = nodes[(i+1)%nodes.size()] - nodes[i]
		var t := (a.normalized()+b.normalized()).normalized()
		if i in straight: t = straight[i]
		curve.add_point(nodes[i], -t*a.length()*.34,t*b.length()*.34)
	curve.closed = true
	length = curve.get_baked_length()
	var first: Vector3 = nodes[0]
	bounds = Rect2(Vector2(-first.z,first.x),Vector2.ZERO)
	for c in curve.get_baked_points(): bounds = bounds.expand(Vector2(-c.z,c.x))
	for i in (shape.ZONES if shape else ZONES):
		sections.append(curve.get_closest_offset(nodes[i]) if i else 0.)
	for i in (shape.TIMING if shape else TIMING):
		gates.append(curve.get_closest_offset(nodes[i]) if i else length)

func point(s: float) -> Vector3:
	return curve.sample_baked(fposmod(s,length),true)

func tangent(s: float) -> Vector3:
	return (point(s+2.)-point(s-2.)).normalized()

func mark_position(i:int) -> Vector3:
	var m:Vector4 = spec.wind[i]
	return point(m.x)+tangent(m.x).cross(Vector3.UP).normalized()*m.y+Vector3.UP*m.z

func mark_frame(i:int) -> Basis:
	if i>0 and spec.has("tilt"):
		return Basis.from_euler(spec.tilt[i-1]*PI/180.)
	return Basis.looking_at(tangent(spec.wind[i].x),Vector3.UP)

func section(s: float) -> int:
	return maxi(0, sections.bsearch(s,false)-1)

func thermal(s: float) -> float:
	for band: Vector4 in spec.get("thermals",[]):
		if s >= band.x and s <= band.w:
			return smoothstep(band.x,band.y,s)*(1.-smoothstep(band.z,band.w,s))
	return 0.

func progress(p: Vector3, previous: float, index: int) -> float:
	var s := curve.get_closest_offset(p)
	if s > length-60. and index == 0: s -= length
	if s < 60. and index == gates.size()-1: s += length
	if id in ["eldorado","lava"] or absf(s-previous)<32.: return s
	# When the bridge passes over the start, stay on the current branch of the circuit.
	var lo := previous-9.
	var hi := previous+9.
	for j in 10:
		var a := lerpf(lo,hi,1./3.)
		var b := lerpf(lo,hi,2./3.)
		if p.distance_squared_to(point(a)) < p.distance_squared_to(point(b)): hi = b
		else: lo = a
	return (hi+lo)*.5
