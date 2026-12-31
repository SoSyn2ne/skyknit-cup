extends RefCounted

# A wind entry is (course metres, offset right, offset up, aperture radius).
# Flight, the renderer and the test pilot all reference these same planes.
var centers := PackedVector3Array()
var normals := PackedVector3Array()
var chain := 0
var paid := false
var replenished:=0.
var skill := false
var exit_at := -1.
var in_zone := false
var failed := false
var passed := 0
var lift_metres := 0.
var deadline := -1.

func reset(route) -> void:
	chain = 0
	paid = false
	replenished=0.
	skill = false
	exit_at = -1.
	in_zone = false
	failed = false
	passed = 0
	lift_metres = 0.
	deadline = -1.
	centers.clear()
	normals.clear()
	for i in route.spec.wind.size():
		centers.append(route.mark_position(i))
		normals.append(route.mark_frame(i) * Vector3.FORWARD)

func interrupt() -> void:
	if in_zone or (deadline >= 0. and not paid): failed = true
	chain = 0
	exit_at = -1.

func offset(route,s: float) -> Vector3:
	var marks: Array = route.spec.wind
	var margin: float = route.spec.get("approach",77.)
	var tail:float = route.spec.get("runout",0.)
	if s < marks.front().x - margin or s > marks.back().x + margin + tail: return Vector3.ZERO
	var prev: float = marks.front().x - margin
	var from := Vector2.ZERO
	for i in range(marks.size()+1):
		if i == marks.size(): prev += tail
		var mark: Vector4 = marks[i] if i<marks.size() else Vector4(prev+margin,0,0,0)
		var to := Vector2(mark.y,mark.z)
		if s <= mark.x:
			var w := from.lerp(to,smoothstep(prev,mark.x,s))
			var axis: Vector3 = route.tangent(s)
			return axis.cross(Vector3.UP).normalized()*w.x + Vector3.UP*w.y
		from = to
		prev = mark.x
	return Vector3.ZERO

func climb(r,previous:Vector3,thermal:float) -> void:
	var band:Vector3 = r.route.spec.lift
	if r.distance < band.x or r.distance > band.y+65.:
		in_zone = false
		return
	if not in_zone:
		in_zone = true
		lift_metres = 0.
		failed = r.distance > band.x+3.
	if r.boosting: failed = true
	# Weight the forward distance travelled by the actual updraft at the
	# rider's lateral offset. Crossing just the crest cannot earn the star.
	var advance_m:float = (r.pos-previous).dot(r.route.tangent(r.distance))
	lift_metres = maxf(0.,lift_metres+advance_m*thermal)
	if r.crosses(previous,r.pos,centers[2],normals[2],r.route.spec.wind[2].w):
		skill = not failed and lift_metres>=band.z
		failed = not skill
		in_zone = failed

# The challenge starts at the cliff and stays open until the actual
# forward gate crossing, even if the nearest curve point runs ahead.
func clean_gate(route,number:int) -> void:
	var span:Array=route.spec.clean_gates
	if number==span[0]:in_zone=true
	if number==span[1]:
		skill=in_zone and not failed
		in_zone=false

func lane_cue(r) -> String:
	var marks:Array=r.route.spec.wind
	if r.distance<marks.front().x-94. or r.distance>marks.back().x:return ""
	var limits:Vector3=r.route.spec.lane
	var height:float=r.pos.y
	var action:="유지"
	var side:Vector3=r.route.tangent(r.distance).cross(Vector3.UP).normalized()
	var off:float=(r.pos-r.route.point(r.distance)).dot(side)
	if absf(off)>limits.x:action="왼쪽" if off>0. else "오른쪽"
	elif height<limits.y:action="상승"
	elif height>limits.z:action="하강"
	return "고도 %.1f m   ·   %d~%d m  %s"%[height,limits.y,limits.z,action]

func advance(r, previous:Vector3, thermal:=0.) -> void:
	var spec: Dictionary = r.route.spec
	if exit_at>0. and r.distance>=exit_at: skill = true
	if spec.goal=="clean" and r.index<spec.clean_gates[1] and r.distance>=r.route.gates[spec.clean_gates[0]-1]:
		in_zone=true
	if spec.goal == "corridor" and not skill:
		var gallery:AABB = spec.hall
		var end := gallery.end.z
		if previous.z>=end and r.pos.z<end:
			in_zone = gallery.has_point(r.pos)
			failed = false
		if in_zone:
			if r.pos.z<gallery.position.z:
				skill = not failed and previous.z>=gallery.position.z
				in_zone = false
			elif not gallery.has_point(r.pos):
				failed = true
	if spec.goal == "lane" and not skill:
		var start: float = spec.wind.front().x
		var end: float = spec.wind.back().x
		if r.distance >= start and r.distance <= end:
			if not in_zone:
				in_zone = true
				failed = r.distance>start+2.
			var delta: Vector3 = r.pos-r.route.point(r.distance)
			var side: Vector3 = r.route.tangent(r.distance).cross(Vector3.UP).normalized()
			var limits: Vector3 = spec.lane
			if absf(delta.dot(side))>limits.x or r.pos.y<limits.y or r.pos.y>limits.z: failed = true
		elif in_zone:
			skill = r.distance>end and not failed
			in_zone = false
	if spec.goal == "soar" and not skill: climb(r,previous,thermal)
	if paid: return
	if deadline >= 0. and r.elapsed > deadline+.000001: failed = true
	for i in centers.size():
		var m: Vector4 = spec.wind[i]
		if absf(r.distance-m.x)>65.: continue
		if (previous-centers[i]).dot(normals[i]) >= 0. or (r.pos-centers[i]).dot(normals[i]) < 0.: continue
		var hit: bool = r.crosses(previous,r.pos,centers[i],normals[i],m.w)
		if hit:
			passed |= 1<<i
			if spec.goal == "orbits" and (passed & 6) == 6: skill = true
		if hit and (chain==i or i==0):
			chain = i+1
			if spec.goal=="chime" and i==0 and deadline<0.:
				deadline=r.elapsed+spec.window
		else:
			chain = 0
			if spec.goal=="chime":failed=true
		if chain==3:
			paid = true
			replenished=minf(.45,1.-r.charge)
			r.charge+=replenished
			if spec.goal == "chain" or (spec.goal=="chime" and not failed): skill = true
			return

func mask(r) -> int:
	if not r.touring or not r.finished or r.index!=r.route.gates.size() or r.laps!=1: return 0
	return 1 | (2 if skill else 0) | (4 if r.elapsed <= r.route.spec.target else 0)
