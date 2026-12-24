extends "res://regions/realm.gd"

const HALL := Vector3(132,0,-170)
const WHALE := Vector3(256,0,-741)
const PIER := Vector3(-413,0,25)
var ground := preload("res://regions/relief.gd").new("res://art/fjord/coast.bin")
var fleet: Array[Node3D] = []
var hulls: Array[Vector4] = []
var cliffs: Array[Vector4] = []
var quay_start := 0
var rng := RandomNumberGenerator.new()
var crossing := Transform3D.IDENTITY
var ravens := Transform3D.IDENTITY
var vapour := SurfaceTool.new()
var waterfalls := SurfaceTool.new()
var breakers := SurfaceTool.new()

func _ready() -> void:
	rng.seed = 1170
	light(preload("res://regions/fjord/borealis.gdshader"),Vector3(-11.8,173.5,0),Color("ffad67"),2.62,Color("8d96e6"),Color("65567e"),.00073)
	env.ambient_light_energy = .48
	env.tonemap_exposure = .715
	env.glow_intensity = .37
	env.adjustment_contrast = 1.12
	env.fog_sun_scatter = .022
	env.adjustment_saturation = 1.19
	fill(Vector3(-31,-43,0),Color("ffdab3"),.92)
	fill(Vector3(48,12,0),Color("91abff"),.40)
	var noise := FastNoiseLite.new()
	noise.seed = 178
	noise.frequency = .019
	noise.fractal_octaves = 5
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	var image := noise.get_seamless_image(512,512)
	image.generate_mipmaps()
	var field := ImageTexture.create_from_image(image)
	sky_light.set_shader_parameter("wisps",field)
	lake(preload("res://regions/fjord/fjord.gdshader"))
	water.set_shader_parameter("swells",field)
	var bed := Image.create_from_data(ground.width,ground.depth,false,Image.FORMAT_RF,ground.h.to_byte_array())
	water.set_shader_parameter("shoal",ImageTexture.create_from_image(bed))
	var wall := ShaderMaterial.new()
	wall.shader = preload("res://regions/fjord/wall.gdshader")
	wall.set_shader_parameter("strata",field)
	var coast := place("coast")
	for part in coast.find_children("*","MeshInstance3D",true,false): part.material_override = wall
	place("horizon")
	place("meadhall",HALL,-56.)
	place("stonewhale",WHALE,90.)
	place("wharf",PIER,180.)
	var at := route.point(1450.)
	var forward := route.tangent(1450.)
	ravens = Transform3D(Basis.looking_at((forward*Vector3(1,0,1)).normalized()),Vector3(at.x,0,at.z))
	place("ravens").transform = ravens
	var spot := route.point(2260.)
	var axis := route.tangent(2260.)
	crossing = Transform3D(Basis.looking_at(Vector3(axis.x,0,axis.z).normalized()),Vector3(spot.x,0,spot.z))
	place("crossing").transform = crossing
	waterfalls.begin(Mesh.PRIMITIVE_TRIANGLES)
	vapour.begin(Mesh.PRIMITIVE_TRIANGLES)
	breakers.begin(Mesh.PRIMITIVE_TRIANGLES)
	arrange_fleet()
	cascades()
	shoreline()
	paint(waterfalls,preload("res://regions/fjord/silver.gdshader"),field)
	paint(vapour,preload("res://regions/fjord/plume.gdshader"),field)
	paint(breakers,preload("res://regions/fjord/foam.gdshader"),field)
	flush(["pine","stack"])

func paint(s:SurfaceTool,shader:Shader,texture:Texture2D) -> void:
	var mat := ShaderMaterial.new()
	mat.shader = shader
	mat.set_shader_parameter("mist",texture)
	var veil := MeshInstance3D.new()
	veil.mesh = s.commit()
	veil.material_override = mat
	veil.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(veil)

func ship(x:float,z:float,azimuth:float,amount:float,large:=true) -> void:
	var vessel := place("drakkar" if large else "sloop",Vector3(x,0,z),azimuth,amount)
	fleet.append(vessel)
	var a := amount if large else amount*.53
	hulls.append(Vector4(x,z,deg_to_rad(azimuth),a))
	for side in [-1,1]:
		for i in 28:
			for uv:Vector2 in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
				var f := (i+uv.x)/28.
				var wave := sin(f*PI)
				var span := 10.2*pow(wave,.55)+(.13+uv.y*6.)*(.42+wave)
				breakers.set_uv(Vector2(f,uv.y))
				var point := Vector3(side*span,.25,(f-.5)*99.)*a
				breakers.add_vertex(vessel.position+point.rotated(Vector3.UP,hulls[-1].z))

func arrange_fleet() -> void:
	ship(-47,-46,153,1.02)
	ship(64,-64,-48,.59)
	ship(-38,-302,174,1.07)
	ship(39,-313,-6,1.15)
	ship(-77,-506,-43,.89)
	ship(-124,-606,83,.74,false)
	ship(194,-473,-144,.89,false)
	ship(327,-504,87,.84)
	ship(375,-806,151,.67,false)
	ship(-391,-698,-144,.81,false)
	ship(-445,-498,-10,.98)
	ship(-347,-140,124,.67,false)
	ship(-469,124,-34,.82)
	ship(-283,147,157,.79,false)
	ship(-131,272,69,.84)
	ship(64,160,-81,.71,false)

func shoreline() -> void:
	for v in [Vector4(-324,-269,.86,11),Vector4(263,-298,1.49,-35),Vector4(434,-583,1.07,70),
			Vector4(202,-733,1.11,27),Vector4(-327,-867,1.94,86),Vector4(-492,-570,1.19,-18),
			Vector4(-469,-272,1.2,-71),Vector4(-250,-31,.72,34),Vector4(101,86,.85,-11)]:
		var base := Vector3(v.x,maxf(0,ground.at(v.x,v.y)-42.),v.y)
		inst("crag",base,v.w,v.z)
		cliffs.append(Vector4(base.x,base.z,base.y+86.*v.z,25.*v.z))
	quay_start = cliffs.size()
	for spot in [Vector4(-86,-187,1.2,133),Vector4(73,-430,.81,-57),Vector4(325,-424,1.2,48),Vector4(-277,-662,.84,-22),
			Vector4(-131,-558,.96,51),Vector4(-475,158,1.4,76),Vector4(-66,107,.74,-55),Vector4(62,65,.82,-48)]:
		inst("beacon",Vector3(spot.x,0,spot.y),spot.w,spot.z)
		cliffs.append(Vector4(spot.x,spot.y,80.*spot.z,10.*spot.z))
	for dock in [Vector4(188,-71,.89,-68),Vector4(107,-296,.99,-34),Vector4(284,-428,.82,129),
			Vector4(129,-613,.72,27),Vector4(-220,-634,.85,100),Vector4(-189,-76,.81,-80),
			Vector4(-473,184,1.13,67),Vector4(-285,282,1.04,168),Vector4(-191,274,.93,172),
			Vector4(-84,91,.83,52),Vector4(91,132,.94,-54)]:
		inst("fishery",Vector3(dock.x,0,dock.y),dock.w,dock.z)
		cliffs.append(Vector4(dock.x,dock.y,31.*dock.z,18.*dock.z))
	for house in [Vector4(-179,-154,.8,65),Vector4(196,-282,1.,-54),Vector4(293,-193,1.2,-52),
			Vector4(-212,-811,1.38,-74),Vector4(-358,-838,1.2,-27),Vector4(-563,-648,1.5,107),
			Vector4(-303,-419,1.5,43),Vector4(-199,35,.87,84),Vector4(-166,17,.91,44),
			Vector4(141,99,1.1,-61),Vector4(118,285,1.29,-123),Vector4(-291,368,1.5,180)]:
		var y := ground.at(house.x,house.y)
		if y>12.: inst("lodge",Vector3(house.x,y-1.25,house.y),house.w,house.z)
	# Grove density follows the thin ledges and clears the brow of the cliffs.
	for i in 12500:
		var x := rng.randf_range(-707.,716.)
		var z := rng.randf_range(-1282.,408.)
		var y := ground.at(x,z)
		if y < -2.: continue
		if y < 4.:
			if rng.randf() < .19: inst("stack",Vector3(x,-2,z),rng.randf()*360.,rng.randf_range(.37,1.04))
			continue
		if absf(ground.at(x+2.,z+2.)-y)>2. or sin(x*.046)+sin(z*.072)<-.32: continue
		if absf(z+181.)<111. and x>0. and x<212.: continue
		if x> -151. and x< -99. and absf(z+254.)<33.: continue
		var scale_by := rng.randf_range(.63,1.5)
		var p := Vector3(x,y-1.,z)
		if p.distance_to(route.point(route.curve.get_closest_offset(p))) < 56.: continue
		inst("pine",p,rng.randf()*360.,scale_by)

func cascades() -> void:
	waterfall(Vector3(-171,108,-238),Vector3(-137,108,-283),Vector3(32,-62,24))
	waterfall(Vector3(-135,46,-228),Vector3(-112,46,-260),Vector3(33,-46,23))
	waterfall(Vector3(-370,199,-739),Vector3(-330,199,-705),Vector3(-47,-199,54))
	waterfall(Vector3(470,155,-625),Vector3(455,155,-675),Vector3(-47,-155,13))
	waterfall(Vector3(-318,108,-464),Vector3(-351,108,-436),Vector3(-26,-108,-42))

func waterfall(a:Vector3,b:Vector3,fall:Vector3) -> void:
	for i in range(-3,24):
		for uv:Vector2 in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
			var t := (i+uv.y)/24.
			var start := a.lerp(b,uv.x)
			var curve := signf(t)*pow(absf(t),.65)
			var p := start+fall*Vector3(curve,t*maxf(t,0.),curve)
			p.y -= smoothstep(.93,1.,t)*2.
			waterfalls.set_uv(Vector2(uv.x,t))
			waterfalls.add_vertex(p)
	for i in 19:
		var spot := a.lerp(b,rng.randf())+fall
		spot.y += rng.randf_range(1.,17.)
		spot += Vector3(rng.randf_range(-7,7),0,rng.randf_range(-8,8))
		var size := rng.randf_range(8.,24.)
		for uv:Vector2 in [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]:
			vapour.set_uv(uv)
			vapour.set_uv2(Vector2(i,size))
			vapour.add_vertex(spot)

func blocked(p:Vector3) -> bool:
	if p.y<ground.at(p.x,p.z)+1.5: return true
	var hall := (p-HALL).rotated(Vector3.UP,deg_to_rad(56.)).abs()
	if hall.x<78. and hall.z<43. and hall.y<103.: return true
	if Vector2(p.x-WHALE.x,p.z-WHALE.z).length()<44. and p.y<137.: return true
	var raven := (ravens.affine_inverse()*p).abs()
	if raven.x>50. and raven.x<185. and raven.z<44. and raven.y<289.: return true
	var span := (crossing.affine_inverse()*p).abs()
	if span.z<14. and span.x<99.:
		if (span.x>70. and span.y<201.) or (span.y>=126.5 and span.y<143.): return true
	var gate := (p-PIER).abs()
	if gate.z<65. and gate.x<111. and gate.y<114.:
		if gate.x>39. or gate.y>74. and gate.z<18.: return true
	for v in hulls:
		if p.y>70.*v.w: continue
		var spot := (p-Vector3(v.x,0,v.y)).rotated(Vector3.UP,-v.z).abs()/v.w
		if spot.z<47. and spot.x<9. and spot.y<16.: return true
		if spot.z<7. and spot.x<20. and spot.y>13. and spot.y<64.: return true
	for c in cliffs:
		if p.y<c.z and Vector2(p.x-c.x,p.z-c.y).length_squared()<c.w*c.w: return true
	return false

func animate(seconds:float) -> void:
	for i in fleet.size():
		fleet[i].position.y = sin(seconds*1.22+.83*i)*.28
		fleet[i].rotation.z = sin(seconds*.97+i*2.)*.017
