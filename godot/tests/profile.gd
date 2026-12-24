extends SceneTree

# Render the racing line from the same baked distances used for flight and timing.
# --resolution 1920x1080 --script tests/profile.gd -- <absolute PNG path> [--course frost]
const Catalog = preload("res://tour/catalog.gd")

func _initialize() -> void:
	var args := OS.get_cmdline_user_args()
	if args.is_empty() or not args[0].is_absolute_path():
		push_error("Expected an absolute output PNG path")
		quit(1)
		return
	root.content_scale_mode = Window.CONTENT_SCALE_MODE_DISABLED
	var chart := Chart.new()
	var id := Catalog.requested(args) if args.size() > 1 else "eldorado"
	chart.route = Chart.Route.new(id)
	root.add_child(chart)
	_save.call_deferred()

func _save() -> void:
	await RenderingServer.frame_post_draw
	var image := root.get_texture().get_image()
	var path := OS.get_cmdline_user_args()[0]
	var err := image.save_png(path)
	print("PROFILE ", image.get_size(), " ", path, " ", error_string(err))
	quit(err)

class Chart extends Node2D:
	const Route = preload("res://route.gd")
	const INK := Color("0b2429")
	const GOLD := Color("ffd181")
	const JADE := Color("5ee3cc")
	const PAPER := Color("fff9e8")
	const MUTED := Color("afcac6")
	const RULE := Color("305057")
	const COUNT := 960
	# Background, low elevation, high elevation. Preserve the original two charts.
	const COLORS := {
		"eldorado": [INK, JADE, GOLD],
		"lava": [Color("201b30"), GOLD, Color("ff7566")],
		"frost": [Color("111f38"), Color("72d9ff"), Color("ffbfc4")],
		"fjord": [Color("111d34"), Color("79dcff"), Color("a2efa4")],
		"forest": [Color("0d2924"), Color("8dead8"), Color("e3f797")],
		"falls": [Color("102638"), Color("6ed9ee"), Color("c8dfab")],
		"dunes": [Color("30202a"), Color("ffab78"), Color("ffed96")],
		"meadow": [Color("122b31"), Color("a6e58d"), Color("ffe197")],
		"lantern": [Color("221a35"), Color("ffa092"), Color("ffe592")],
		"whale": [Color("181e3e"), Color("7ae4fc"), Color("ebbdff")],
	}
	const PLAN_AREA := Rect2(80, 153, 1760, 573)
	# Hand-placed positions from the original prints are preferences, not indices
	# that every new course must have. They undergo the same clearance check.
	const ORIGINAL_SLOTS := {
		"eldorado": [Vector2(0,70), Vector2(-16,-47), Vector2(0,-51), Vector2(0,-47),
			Vector2(0,-47), Vector2(138,0), Vector2(0,54), Vector2(0,54), Vector2(-126,0)],
		"lava": [Vector2(0,70), Vector2(-16,-47), Vector2(0,-51), Vector2(0,-47),
			Vector2(138,0), Vector2(0,52), Vector2(0,54), Vector2(0,54), Vector2(-116,0)]
	}
	var route: Route
	var palette: Array
	var font := SystemFont.new()
	var bold := SystemFont.new()
	var center := Vector2.ZERO
	var unit := 1.0
	var low := INF
	var high := -INF
	var summit := 0.
	var samples := PackedVector3Array()

	func _ready() -> void:
		if route == null: route = Route.new()
		palette = COLORS.get(route.id, COLORS.eldorado)
		for face in [font, bold]:
			face.font_names = PackedStringArray(["Malgun Gothic", "Noto Sans CJK KR", "Apple SD Gothic Neo"])
		bold.font_weight = 700
		var bounds := Rect2(plan(route.point(0)), Vector2.ZERO)
		for i in COUNT + 1:
			var p := route.point(route.length * i / COUNT)
			samples.append(p)
			bounds = bounds.expand(plan(p))
			low = minf(low, p.y)
			if p.y > high:
				high = p.y
				summit = route.length * i / COUNT
		center = bounds.get_center()
		unit = minf(1210.0 / maxf(1.,bounds.size.x), 444.0 / maxf(1.,bounds.size.y))
		print("ROUTE meters=%.2f elevation=%.2f..%.2f" % [route.length, low, high])

	func label(p: Vector2, text: String, px: int, color: Color, strong := false, align := 0.5) -> void:
		var face := bold if strong else font
		p.x -= align * face.get_string_size(text, HORIZONTAL_ALIGNMENT_LEFT, -1, px).x
		p.y += (face.get_ascent(px) - face.get_descent(px)) * .5
		draw_string(face, p.round(), text, HORIZONTAL_ALIGNMENT_LEFT, -1, px, color)

	# Rotate the plan clockwise by 90 degrees without distorting the scale.
	func plan(p: Vector3) -> Vector2:
		return Vector2(-p.z, p.x)

	func project(p: Vector3) -> Vector2:
		return Vector2(960, 427) + (plan(p) - center) * unit

	func tint(y: float) -> Color:
		var base: Color = palette[1]
		return base.lerp(palette[2], smoothstep(low, maxf(low+.01, high), y))

	func _draw() -> void:
		draw_rect(Rect2(0, 0, 1920, 1080), palette[0])
		draw_header()
		draw_plan()
		draw_elevation()

	func draw_header() -> void:
		var sun := Vector2(138, 75)
		draw_circle(sun, 12, GOLD, true, -1, true)
		draw_arc(sun, 19, 0, TAU, 64, GOLD, 2, true)
		for side in [-1, 1]:
			for i in 3:
				var tip := sun + Vector2(side * (64 - i * 12), -12 + i * 13)
				var root := sun + Vector2(side * (24 - i * 8), 3 + i * 12)
				draw_colored_polygon(PackedVector2Array([tip, root, root + Vector2(0, 7), tip + Vector2(-side * 7, 8)]), GOLD)
		label(Vector2(234, 52), "D R A G O N    R A C E", 16, GOLD, true, 0)
		label(Vector2(230, 92), route.title + " 그랑프리", 40, PAPER, true, 0)
		var values := ["%.2f km" % (route.length / 1000.0), "%.0f m" % low, "%.0f m" % high]
		for i in 3:
			var x := 1300 + i * 225
			label(Vector2(x, 52), ["한 바퀴", "최저 고도", "최고 고도"][i], 18, MUTED)
			label(Vector2(x, 92), values[i], 33, [PAPER, tint(low), tint(high)][i], true)
		draw_line(Vector2(80, 140), Vector2(1840, 140), RULE, 2)

	func draw_plan() -> void:
		var spacing := unit * 100
		for i in range(-12, 13):
			for j in range(-4, 5):
				var p := Vector2(960, 427) + Vector2(i, j) * spacing
				if not Rect2(82, 156, 1756, 566).has_point(p): continue
				draw_line(p - Vector2(3, 0), p + Vector2(3, 0), RULE)
				draw_line(p - Vector2(0, 3), p + Vector2(0, 3), RULE)
		var line := PackedVector2Array()
		var colors := PackedColorArray()
		for p in samples:
			line.append(project(p))
			colors.append(tint(p.y))
		var shadow: Color = palette[0].lerp(palette[1],.12)
		draw_polyline(line, shadow, 26, true)
		draw_polyline_colors(line, colors, 11, true)
		var occupied: Array[Rect2] = [
			Rect2(1710, 181, 130, 85), Rect2(80, 658, 200 * unit + 16, 66)
		]
		var markers := PackedVector2Array()
		for s in route.sections:
			var pin := project(route.point(s))
			var at := marker_position(pin, occupied)
			if not pin.is_equal_approx(at):
				draw_line(pin, at, MUTED, 2, true)
			markers.append(at)
			occupied.append(Rect2(at - Vector2(27,27), Vector2(54,54)))
		for i in route.sections.size():
			var start: float = route.sections[i]
			var end: float = route.sections[i + 1] if i + 1 < route.sections.size() else route.length
			var mid := (start + end) * .5
			if (end - start) * unit > 85:
				var c := project(route.point(mid))
				if not free_rect(Rect2(c - Vector2(13,13),Vector2(26,26)), occupied): continue
				var direction := (project(route.point(mid + 2)) - project(route.point(mid - 2))).normalized()
				var left := c - direction * 7
				var wing := direction.orthogonal() * 10
				var arrow := PackedVector2Array([left + wing, c + direction * 5, left - wing])
				draw_polyline(arrow, INK, 8, true)
				draw_polyline(arrow, PAPER, 4, true)
		for i in markers.size():
			var mark := route.point(route.sections[i])
			var at := markers[i]
			var title: String = route.names[i]
			if i == markers.size()-1 and title == route.names[0]: title += " 복귀"
			var span := bold.get_string_size(title,HORIZONTAL_ALIGNMENT_LEFT,-1,24).x
			var size := Vector2(maxf(110.,span) + 12.,64. if i == 0 else 32.)
			var box := label_rect(at, size, occupied, line, i)
			occupied.append(box)
			var contact := at.clamp(box.position, box.end)
			if contact.distance_to(at) > 45.: draw_line(at,contact,MUTED,1.5,true)
			draw_circle(at, 25, INK, true, -1, true)
			draw_circle(at, 21, tint(mark.y), true, -1, true)
			label(at, "%02d" % (i + 1), 20, INK, true)
			var top := Vector2(box.get_center().x,box.position.y+16)
			label(top,title,24,PAPER,true)
			if i == 0:
				label(top + Vector2(0, 32), "출발 · 결승", 18, tint(low), true)
		var origin := Vector2(86, 675)
		draw_line(origin, origin + Vector2(200 * unit, 0), MUTED, 3)
		for i in 3:
			var cross := origin + Vector2(i * 100 * unit, 0)
			draw_line(cross - Vector2(0, 6), cross + Vector2(0, 6), MUTED, 2)
		label(origin + Vector2(unit * 100, 27), "200 m", 17, MUTED)
		var north := Vector2(1760, 224)
		draw_arc(north, 30, 0, TAU, 64, RULE, 2, true)
		draw_colored_polygon(PackedVector2Array([north + Vector2(-34, 0), north + Vector2(0, 9), north + Vector2(0, -9)]), MUTED)
		draw_colored_polygon(PackedVector2Array([north + Vector2(34, 0), north + Vector2(0, 9), north + Vector2(0, -9)]), GOLD)
		label(north + Vector2(54, 0), "N", 19, GOLD, true)

	func free_rect(box: Rect2, occupied: Array[Rect2]) -> bool:
		if not PLAN_AREA.encloses(box): return false
		for other in occupied:
			if box.intersects(other): return false
		return true

	# Sections can share the same horizontal position on a multilevel course.
	func marker_position(pin: Vector2, occupied: Array[Rect2]) -> Vector2:
		for radius in [0, 56, 80, 112, 160, 224]:
			for j in (1 if radius == 0 else 16):
				var at := pin + Vector2.RIGHT.rotated(j * TAU / 16.) * float(radius)
				if free_rect(Rect2(at-Vector2(27,27),Vector2(54,54)),occupied): return at
		push_error("No room for section marker on " + route.id)
		return pin

	func label_rect(at: Vector2, size: Vector2, occupied: Array[Rect2], line: PackedVector2Array, index: int) -> Rect2:
		# Try the near side of the marker first, then move to the nearest free margin.
		var half := size * .5
		var dx := half.x + 36.
		var dy := half.y + 36.
		if (at.y < 427.) != (index == 0): dy *= -1.
		if at.x < 960.: dx *= -1.
		var candidates: Array[Vector2] = [
			Vector2(0,dy),Vector2(0,-dy),Vector2(dx,0),Vector2(-dx,0),
			Vector2(dx,dy),Vector2(-dx,dy),Vector2(dx,-dy),Vector2(-dx,-dy)
		]
		if route.id in ORIGINAL_SLOTS and index < ORIGINAL_SLOTS[route.id].size():
			candidates.push_front(ORIGINAL_SLOTS[route.id][index])
		for offset in candidates:
			var box := Rect2(at+offset-half,size)
			if label_fits(box,occupied,line): return box
		var nearest := INF
		var result := Rect2()
		for x in range(82, int(1840.-size.x), 24):
			for y in range(156, int(726.-size.y), 18):
				var box := Rect2(Vector2(x,y),size)
				var distance := at.distance_squared_to(box.get_center())
				if distance < nearest and label_fits(box,occupied,line):
					nearest = distance
					result = box
		if result.size == Vector2.ZERO: push_error("No room for label on " + route.id)
		return result

	func label_fits(box: Rect2, occupied: Array[Rect2], line: PackedVector2Array) -> bool:
		if not free_rect(box, occupied): return false
		var safe := box.grow(15.)
		for p in line:
			if safe.has_point(p): return false
		return true

	func draw_elevation() -> void:
		const WIDTH := 1660.0
		const BASE := 995.0
		var step := 25 if high <= 100. else 50 if high <= 200. else 100
		while high > 4 * step: step *= 2
		var ceiling := maxf(step, ceilf(high / step) * step)
		draw_line(Vector2(80, 742), Vector2(1840, 742), RULE, 2)
		label(Vector2(80, 779), "비행 고도", 22, PAPER, true, 0)
		label(Vector2(960, 779), "최고점   %s    ·    출발 후 %.0f m" % [
			route.names[route.section(summit)],summit], 18, tint(high), true)
		label(Vector2(1840, 779), "누적 거리  /  m", 17, MUTED, false, 1)
		for height in range(0, int(ceiling) + 1, step):
			var y := BASE - height * 161.0 / ceiling
			label(Vector2(135, y), "%d m" % height, 17, MUTED, false, 1)
			draw_line(Vector2(160, y), Vector2(160 + WIDTH, y), RULE, 1)
		var line := PackedVector2Array()
		var colors := PackedColorArray()
		for i in samples.size():
			line.append(Vector2(160 + i * WIDTH / COUNT, BASE - samples[i].y * 161 / ceiling))
			colors.append(tint(samples[i].y))
		var area := line.duplicate()
		area.append(Vector2(160 + WIDTH, BASE))
		area.append(Vector2(160, BASE))
		draw_colored_polygon(area, palette[0].lerp(palette[1],.2))
		draw_polyline_colors(line, colors, 5, true)
		if route.id in ["lava","eldorado"]:
			var volcanic := route.id == "lava"
			var palace_x := (route.sections[3] + route.sections[4]) * .5 * WIDTH / route.length + 160
			label(Vector2(palace_x, 942), "분화구 상공" if volcanic else "궁전 내부", 17, PAPER, true)
			var drop := route.sections[4 if volcanic else 5]
			var foot := route.gates[9] if volcanic else route.gates[route.gates.bsearch(drop + 1)]
			var fall := route.point(drop).y - route.point(foot).y
			var drop_x := 160 + foot * WIDTH / route.length
			label(Vector2(drop_x, 888), "↓ %.0f m" % fall, 19, GOLD, true)
		var last := 0.
		for i in route.sections.size():
			var s: float = route.sections[i]
			var h := route.point(s).y
			var p := Vector2(160 + s * WIDTH / route.length, BASE - h * 161 / ceiling)
			draw_dashed_line(Vector2(p.x, 835), Vector2(p.x, BASE), MUTED, 1, 4)
			draw_circle(p, 6, tint(h), true, -1, true)
			# Move close labels along the axis, leaving their actual dots in place.
			var room := 160. + WIDTH - 56. * (route.sections.size() - i)
			last = clampf(p.x, last + 56., room)
			if absf(last - p.x) > 2.:
				draw_line(Vector2(p.x,BASE+2),Vector2(last,1010),MUTED,1,true)
				draw_line(Vector2(p.x,834),Vector2(last,825),MUTED,1,true)
			label(Vector2(last, 811), "%02d" % (i + 1), 18, tint(h), true)
			label(Vector2(last, 1025), "%.0f" % s, 18, MUTED)
		label(Vector2(160 + WIDTH, 1025), "%.0f" % route.length, 18, PAPER, true)
