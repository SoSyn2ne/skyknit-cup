extends RefCounted

# Forehead fitting in HeadRig space (height, depth, lens scale, pitch).
const BROW := {
	"sunrise-dragon": Vector4(1.49,-1.105,1.,.77),
	"ember-phoenix": Vector4(1.39,-1.23,.88,.72),
	"storm-white-tiger": Vector4(1.51,-1.12,.97,.74),
	"azure-dragon": Vector4(1.42,-1.16,.91,.72),
}
const GOLD := Color("ffc351")
const LIGHT := Color("fff1b3")
const BRASS := Color("a75122")
const LEATHER := Color("472134")
const SCARLET := Color("dc153c")
const WINE := Color("821b39")
const SILK := """
shader_type spatial;
render_mode cull_disabled;
void vertex() {
	float t = UV.x;
	VERTEX.y += (.19*sin(t*9.-TIME*5.+UV.y)+.05*sin(t*12.-TIME*7.))*t;
	VERTEX.x += .13*t*sin(t*6.-TIME*4.+UV.y);
}
void fragment() {
	ALBEDO = COLOR.rgb;
	ROUGHNESS = .5;
	EMISSION = COLOR.rgb*.13;
}
"""

# Called once per fresh guardian. Mesh resources in the GLB remain untouched.
static func dress(model: Node3D, guardian_id: String, gear: int) -> void:
	if gear & 1:
		var head := model.find_child("HeadRig",true,false) as Node3D
		if head:
			var fit: Vector4 = BROW[guardian_id]
			var goggles := _goggles()
			goggles.position = Vector3(0,fit.x,fit.y)
			goggles.scale = Vector3.ONE*fit.z
			goggles.rotation.x = fit.w
			head.add_child(goggles)
	if gear & 2:
		var bow := _ribbon()
		var back := model.find_child("AccessorySocket_Back",true,false) as Node3D
		if back:
			back.add_child(bow)
		else:
			model.add_child(bow)
			bow.position = Vector3(0,1.24,.58)
			for i in 2:
				var scarf := model.find_child("Scarf_"+str(i),true,false) as Node3D
				if scarf: scarf.visible = false
	if gear & 4:
		var stars := ShaderMaterial.new()
		stars.shader = preload("res://tour/starwings.gdshader")
		var span := 1. if guardian_id == "sunrise-dragon" else 1.28
		stars.set_shader_parameter("breadth",span)
		for side in ["L","R"]:
			var wing := model.find_child("WingRig_"+side,true,false) as MeshInstance3D
			if wing: wing.material_override = stars

static func _face(st: SurfaceTool,a: Vector3,b: Vector3,c: Vector3,d: Vector3,color: Color) -> void:
	st.set_color(color.srgb_to_linear())
	for v in [a,b,c,a,c,d]: st.add_vertex(v)

static func _finish(st: SurfaceTool, title: String, mat: Material) -> MeshInstance3D:
	var item := MeshInstance3D.new()
	item.name = title
	st.generate_normals()
	st.index()
	item.mesh = st.commit()
	item.material_override = mat
	item.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	return item

static func _brooch(st: SurfaceTool, at: Vector3, r: float, normal: Vector3) -> void:
	for i in 8:
		var a := Vector3(cos(i*PI/4),sin(i*PI/4),0)*r
		var b := Vector3(cos((i+1)*PI/4),sin((i+1)*PI/4),0)*r
		_face(st,at+a-normal*r,at+b-normal*r,at+b,at+a,BRASS)
		_face(st,at+a,at+b,at+b*.65,at+a*.65,LIGHT if i < 4 else GOLD)
		st.set_color((Color("16cdc9") if i < 4 else Color("006677")).srgb_to_linear())
		for v in [a*.65,b*.65,normal*r*.435]: st.add_vertex(at+v)

# Sweep a shaped bezel from the leather pad to the centre of the curved glass.
static func _goggles() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profile := [Vector2(.42,.18),Vector2(.46,.065),Vector2(.46,-.015),
		Vector2(.427,-.072),Vector2(.36,-.081),Vector2(.338,-.063),
		Vector2(.306,-.103),Vector2(.157,-.175),Vector2(.006,-.19)]
	var colors := [LEATHER,LEATHER,BRASS,GOLD,LIGHT,LEATHER,GOLD,LEATHER,LEATHER]
	for side in [-1.,1.]:
		var frame := Transform3D(Basis(Vector3.UP,-side*.292),Vector3(side*.5,0,0))
		var last := PackedVector3Array()
		for i in profile.size():
			var row := PackedVector3Array()
			var p: Vector2 = profile[i]
			for j in 32:
				var a := j*TAU/32.
				row.append(frame*Vector3(p.x*cos(a),.895*p.x*sin(a),p.y))
			if i:
				for j in 32:
					var shade: Color = colors[i]
					if i >= 7:
						var sky := .5+.5*sin((j-.5)*TAU/32.)
						shade = Color("58ede1").lerp(Color("142451"),sky)
						if i == 7 and j >= 10 and j <= 13: shade = Color("edfffe")
					_face(st,last[j-1],last[j],row[j],row[j-1],shade)
			last = row
		st.set_color(Color("2b7091").srgb_to_linear())
		for j in 32:
			for v in [last[j-1],last[j],frame*Vector3(0,0,-.191)]: st.add_vertex(v)
		# Buckled temple straps curl round the sides of the brow.
		var edge := Vector3(side*.88,0,.095)
		for k in 9:
			var t := k/8.
			var end := Vector3(side*(.88+.38*sin(t*1.85)),.065+.47*t,.122+.74*t)
			var y := Vector3.UP*.133
			_face(st,edge-y,edge+y,end+y,end-y,GOLD if k in [1,3] else LEATHER)
			edge = end
		var corner := Vector3(.21*side,0,-.167)
		var upper := Vector3.UP*.079
		var middle := Vector3(0,0,-.26)
		_face(st,corner-upper,corner+upper,middle+upper,middle-upper,GOLD)
	_brooch(st,Vector3(0,0,-.294),.135,Vector3.FORWARD)
	var mat := StandardMaterial3D.new()
	mat.vertex_color_use_as_albedo = true
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.metallic = .19
	mat.roughness = .29
	return _finish(st,"WindGoggles",mat)

static func _ribbon() -> MeshInstance3D:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	st.set_uv(Vector2.ZERO)
	# Pinched loops, rolled edges and a faceted clasp.
	for side in [-1.,1.]:
		var old := Vector3.ZERO
		var width := Vector3.ZERO
		for j in 25:
			var angle := j*TAU/24.
			var rise := .5-.5*cos(angle)
			var c := Vector3(side*(.06+.91*rise),.16+rise*.39+sin(angle)*.14,sin(angle)*.32+rise*.12)
			var v := Vector3(-side*.125*rise,.115+rise*.216,.08*rise)
			if j:
				_face(st,old-width,old+width,c+v,c-v,WINE if j < 6 else SCARLET)
				_face(st,old+width,old+width*1.19,c+v*1.19,c+v,GOLD)
				_face(st,old-width,old-width*1.19,c-v*1.19,c-v,GOLD)
			old = c
			width = v
		var last := PackedVector3Array()
		for j in 23:
			var t := j/22.
			var c := Vector3(side*(.16+t*1.53+.25*sin(PI*t)),.19+t*.32+.26*sin(t*TAU+side*.47),.04+t*(3.33+side*.27))
			var across := Vector3.RIGHT.rotated(Vector3.BACK,side*(.34+t*.93))*.253
			var row := PackedVector3Array()
			for u in [-1.,-.74,0.,.74,1.]:
				var dart := .33 if j == 22 and u == 0. else 0.
				row.append(c+across*u+Vector3(0,.046*absf(u),-dart))
			if j:
				for k in 4:
					var paint := GOLD if k == 0 or k == 3 or j in [18,19] else SCARLET
					st.set_color(paint.srgb_to_linear())
					for i in [0,1,2,0,2,3]:
						st.set_uv(Vector2(t if i >= 2 else (j-1)/22.,side))
						st.add_vertex([last[k],last[k+1],row[k+1],row[k]][i])
			last = row
		st.set_uv(Vector2.ZERO)
	_brooch(st,Vector3(0,.28,.211),.283,Vector3.BACK)
	var mat := ShaderMaterial.new()
	mat.shader = Shader.new()
	mat.shader.code = SILK
	return _finish(st,"FestivalSilk",mat)
