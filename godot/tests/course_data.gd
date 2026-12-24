extends SceneTree

# Record the exact data the shipped simulator used: XYZ metres, forward
# normals and radii, elevations, gate order, and conditions beyond the marks.
const Course = preload("res://course.gd")
const Book = preload("res://tour/catalog.gd")

func plain(v:Variant) -> Variant:
	if v is Vector2:return [v.x,v.y]
	if v is Vector3:return [v.x,v.y,v.z]
	if v is Vector4:return [v.x,v.y,v.z,v.w]
	if v is AABB:return {"min":plain(v.position),"max":plain(v.end)}
	if v is Array:
		var all:=[]
		for item in v:all.append(plain(item))
		return all
	return v

func _initialize() -> void:
	var report:=[]
	for id in Book.ids():
		var r:=Course.new(id)
		var route:=r.route
		var spec:Dictionary=route.spec
		var rules:={}
		for key:String in spec:
			if key not in ["title","world","path","music","pitch","water","horizon","radius","wind"]:
				rules[key]=plain(spec[key])
		var winds:=[]
		for i in 3:
			var mark:Vector4=spec.wind[i]
			var axis:Vector3=r.goals.normals[i]
			if not axis.is_normalized() or mark.w<1. or mark.x<=0. or mark.x>route.length:
				push_error("FAILED invalid marking on "+id)
				quit(1)
				return
			winds.append({"at_m":mark.x,"right_m":mark.y,"up_m":mark.z,"radius_m":mark.w,
					"center_m":plain(r.goals.centers[i]),"normal":plain(axis)})
		var gates:=[]
		for i in route.gates.size():
			var at:float=route.gates[i]
			var radius:float=(19. if i<6 else 35.) if id=="eldorado" else float(spec.get("radius",28.))
			var gate:={"index":i+1,"at_m":at,"position_m":plain(route.point(at)),"radius_m":radius}
			if id=="eldorado" and i in Course.CUTS:
				gate["alternative_m"]=plain(Course.CUTS[i])
				gate["alternative_radius_m"]=6. if i==1 else 10.
			gates.append(gate)
		var low:=INF
		var high:=-INF
		for point in route.curve.get_baked_points():
			low=minf(low,point.y)
			high=maxf(high,point.y)
		var data:={"id":id,"name":route.title,"music":route.music_path,"length_m":route.length,
			"gates":gates,"zone_names":route.names,"zone_start_m":Array(route.sections),
			"altitude_m":[low,high],"challenge":rules,"wind":winds}
		report.append(data)
	var file:=FileAccess.open(OS.get_cmdline_user_args()[0].path_join("course-data.json"),FileAccess.WRITE)
	if not file:
		quit(1)
		return
	file.store_string(JSON.stringify(report,"  "))
	file.close()
	print("PASS course metadata ",report.size()," locations")
	quit()
