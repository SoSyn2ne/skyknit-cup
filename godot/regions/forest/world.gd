extends "res://regions/realm.gd"

const HEART := Vector3(-420,0,-485)
const SHRINE := Vector3(-8,0,-755)
const CATHEDRAL := Vector3(12,333,-1125)
const ROOTS := [Vector2(-77,-217),Vector2(81,-340),Vector2(-82,-452)]
const QUAD := [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]
var ground := preload("res://regions/relief.gd").new("res://art/forest/valley.bin")
var rng := RandomNumberGenerator.new()
var field: ImageTexture
var stems: Array[Vector4] = []
var beds: Array[Vector4] = []
var moorings: Array[Vector4] = []
var spans: Array[Transform3D] = []
var kites: Array[Node3D] = []
var heights: Array[float] = []
var flies: Array[Node3D] = []
var lights: Array[Vector3] = []

func _ready() -> void:
	rng.seed = 8383
	light(preload("res://regions/forest/april.gdshader"),Vector3(-42,146,0),Color("ffda80"),2.86,Color("84c6eb"),Color("7cc7c8"),.00084)
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance = 221.
	sun.directional_shadow_split_1 = .31
	sun.light_angular_distance = .52
	env.ambient_light_energy = .39
	env.tonemap_exposure = .556
	env.fog_sun_scatter = .056
	env.adjustment_saturation = 1.17
	env.adjustment_contrast = 1.14
	env.glow_intensity = .23
	fill(Vector3(-32,-48,0),Color("ffe1aa"),.68)
	fill(Vector3(9,45,0),Color("67bdef"),.49)
	var noise := FastNoiseLite.new()
	noise.seed = 746
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.frequency = .023
	noise.fractal_octaves = 5
	var img := noise.get_seamless_image(512,512)
	img.generate_mipmaps()
	field = ImageTexture.create_from_image(img)
	sky_light.set_shader_parameter("clouds",field)
	lake(preload("res://regions/forest/stream.gdshader"),0.,false)
	water.set_shader_parameter("spore",field)
	var bed := Image.create_from_data(ground.width,ground.depth,false,Image.FORMAT_RF,ground.h.to_byte_array())
	water.set_shader_parameter("shoal",ImageTexture.create_from_image(bed))
	water.set_shader_parameter("offset",ground.origin-Vector2.ONE*ground.step*.5)
	water.set_shader_parameter("extent",Vector2(ground.width,ground.depth)*ground.step)
	var earth := ShaderMaterial.new()
	earth.shader = preload("res://regions/forest/loam.gdshader")
	earth.set_shader_parameter("spore",field)
	place("hills")
	var valley := place("valley")
	for part in valley.find_children("*","MeshInstance3D",true,false): part.material_override = earth
	place("foyer",Vector3(0,0,-120))
	place("roots")
	place("mantle")
	place("sanctuary",SHRINE)
	place("cathedral",CATHEDRAL)
	place("heartwood",HEART)
	dwellings()
	woodland()
	bank()
	suspension()
	ribbons_of_light()
	flush(["canopy","grove","fern","foxglove","lily"],340.)
	texture_grove()
	preload("res://regions/forest/understory.gd").new().plant(self)

func home(id:String,x:float,y:float,z:float,angle:float,amount:float) -> void:
	inst(id,Vector3(x,y,z),angle,amount)
	moorings.append(Vector4(x,y,z,amount))

func bridge(a:Vector3,b:Vector3) -> void:
	var flat := (b-a)*Vector3(1,0,1)
	var rot := Basis(Vector3.UP,atan2(-flat.z,flat.x))
	rot = rot * Basis(Vector3.BACK,atan2(b.y-a.y,flat.length()))
	var transform_walk := Transform3D(rot.scaled_local(Vector3(a.distance_to(b)/100.,1.,1.)),a.lerp(b,.5))
	if not props.has("leafwalk"): props["leafwalk"] = []
	props["leafwalk"].append(transform_walk)
	spans.append(transform_walk.affine_inverse())

func elder(x:float,z:float,top:float,angle:float,size:float) -> void:
	var y := ground.at(x,z)-4.
	inst("elder",Vector3(x,y,z),angle,1.,Vector3(size,(top-y)/190.,size))
	stems.append(Vector4(x,z,top-42.,14.*size))

func dwellings() -> void:
	home("bud",-69,60,-78,35.,1.19)
	home("bud",79,64,-86,-48.,.98)
	home("bud",69,85,-310,-35.,.78)
	home("lanternhome",-72,82,-364,46.,.68)
	# The switchback climbs the outside of the hanging capital.
	elder(116,-726,247.,19.,.82)
	elder(227,-559,229.,180.,1.17)
	elder(272,-812,310.,-65.,.77)
	elder(427,-658,282.,64.,1.18)
	elder(447,-924,416.,110.,1.56)
	elder(247,-1127,478.,-17.,1.42)
	elder(211,-832,215.,134.,.87)
	elder(12,-1125,313.,79.,1.69)
	elder(-141,-809,475.,38.,1.33)
	elder(-258,-1147,508.,-87.,1.44)
	elder(-318,-827,470.,14.,1.01)
	elder(-532,-1076,468.,52.,1.53)
	elder(-620,-762,345.,71.,1.47)
	home("lanternhome",123,135,-693,9.,1.23)
	home("bud",219,97,-597,178.,1.13)
	home("bud",285,195,-785,16.,1.12)
	home("lanternhome",403,166,-679,-132.,.92)
	home("lanternhome",412,245,-909,-89.,1.11)
	home("lanternhome",279,241,-865,109.,1.03)
	home("bud",265,297,-1094,33.,1.21)
	home("lanternhome",213,251,-1116,-19.,1.21)
	home("lanternhome",-116,292,-862,163.,1.31)
	home("bud",-188,324,-1081,31.,1.45)
	home("lanternhome",-289,267,-1096,-6.,1.08)
	home("bud",-307,288,-890,151.,1.31)
	home("lanternhome",-340,244,-837,-90.,1.02)
	home("lanternhome",-495,314,-1054,61.,1.39)
	home("bud",-581,259,-769,91.,1.20)
	home("bud",-31,336,-894,154.,.94)
	home("lanternhome",-361,317,-1100,27.,1.14)
	home("bud",-236,271,-896,146.,.76)
	bridge(Vector3(-255,352,-1142),Vector3(-143,343,-812))
	bridge(Vector3(-190,321,-1078),Vector3(-359,311,-1101))
	bridge(Vector3(-300,270,-881),Vector3(-119,262,-852))
	bridge(Vector3(116,127,-722),Vector3(263,158,-805))
	bridge(Vector3(266,177,-811),Vector3(429,160,-667))
	bridge(Vector3(260,204,-858),Vector3(431,207,-910))
	bridge(Vector3(249,279,-1123),Vector3(76,302,-1125))
	bridge(Vector3(-63,310,-1128),Vector3(-249,315,-1147))
	bridge(Vector3(-256,269,-1136),Vector3(-136,228,-802))
	bridge(Vector3(-149,239,-802),Vector3(-321,251,-827))
	bridge(Vector3(-320,250,-830),Vector3(-609,243,-761))
	for loc in [Vector4(272,275,-635,.91),Vector4(413,350,-1015,1.35),Vector4(141,374,-918,.91),
			Vector4(-126,398,-1085,1.09),Vector4(-250,326,-917,.83),Vector4(-551,314,-892,.91),
			Vector4(42,200,-460,.76)]:
		var orchid := place("orchid",Vector3(loc.x,loc.y,loc.z),loc.x,loc.w)
		heights.append(loc.y)
		kites.append(orchid)

func woodland() -> void:
	elder(-139,-234,206.,30.,.98)
	elder(123,-220,205.,83.,1.17)
	elder(117,-460,176.,-25.,.77)
	elder(-141,-540,239.,-36.,1.26)
	elder(-185,-135,166.,-115.,.76)
	elder(-402,-63,224.,16.,1.12)
	elder(-190,22,210.,-63.,.97)
	elder(-367,238,269.,75.,1.19)
	elder(-92,91,201.,125.,1.17)
	elder(-5,307,239.,31.,1.26)
	elder(126,145,257.,10.,1.5)
	elder(-267,341,223.,-56.,.99)
	home("bud",-163,75,-128,115.,.84)
	home("lanternhome",-378,78,-78,129.,1.39)
	home("lanternhome",-110,110,114,-54.,1.27)
	home("bud",-60,72,87,96.,1.14)
	home("lanternhome",100,61,127,-128.,.81)
	home("lanternhome",-17,123,282,-146.,.81)
	bridge(Vector3(-404,83,-68),Vector3(-170,79,-124))
	bridge(Vector3(-190,109,28),Vector3(-354,137,237))
	bridge(Vector3(-90,99,89),Vector3(111,93,141))
	bridge(Vector3(-89,134,90),Vector3(-15,131,294))
	for spec in [Vector4(-395,-167,1.12,45),Vector4(-243,-221,.83,-36),Vector4(-187,-87,1.23,3),
			Vector4(-371,-3,1.5,144),Vector4(-224,51,1.06,-97),Vector4(-344,110,.90,81),
			Vector4(-332,146,.58,76),Vector4(-224,265,.94,180),Vector4(-138,127,.75,-49),
			Vector4(-35,242,.62,-71),Vector4(113,31,.97,-43),Vector4(-96,15,.68,55)]:
		var y := ground.at(spec.x,spec.y)
		inst("agaric",Vector3(spec.x,y-1.,spec.y),spec.w,spec.z)
		beds.append(Vector4(spec.x,spec.y,y,spec.z))
	# Positions are fixed for a lap. Clear the flight volume and keep the
	# entire rim of the valley visible above the crowns in the distance.
	for i in 1460:
		var x:=rng.randf_range(-1000.,909.)
		var z:=rng.randf_range(-1570.,674.)
		var y:=ground.at(x,z)
		var size:=rng.randf_range(.55,1.23)
		if y < 3. or y>345.: continue
		if x> -625. and x<564. and z> -1246. and z<346.:
			if absf(x)<134. and z<66. and z> -509.: continue
			if Vector2(x+420,z+485).length()<173. or Vector2(x+8,z+755).length()<134.: continue
			if z< -617. and x> -526. and x<460.:
				if rng.randf()<.39 or y>168.: continue
				var high:=minf(y+158.*size,179.)
				var test := Vector3(x,high,z)
				if test.distance_to(route.point(route.curve.get_closest_offset(test)))<99.:continue
				var factor:=rng.randf_range(.64,1.24)
				inst("grove",Vector3(x,y-9,z),rng.randf_range(0.,360.),1.,Vector3(factor,(high-y+9.)/178.,factor))
				if i%3==0: inst("canopy",test-Vector3.UP*19.,rng.randf_range(0.,360.),factor)
				continue
			var spot:=Vector3(x,y+42.*size,z)
			var line:=route.point(route.curve.get_closest_offset(spot))
			if line.distance_to(spot)<80.: continue
			var type:="beech" if rng.randf()<.75 else "ginkgo"
			inst(type,Vector3(x,y-2.,z),rng.randf_range(0.,360.),size)
		else:
			inst("grove",Vector3(x,y-8.,z),rng.randf_range(0.,360.),size)

func suspension() -> void:
	var trunks := stems.duplicate()
	trunks.append_array([Vector4(-111,-120,190,27),Vector4(110,-120,194,27),
			Vector4(81,-340,165,18),Vector4(-82,-452,165,18)])
	var vines := SurfaceTool.new()
	vines.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v:Vector4 in moorings:
		var p := Vector3(v.x,v.y,v.z)
		var anchor := Vector3.ZERO
		var closest := INF
		for trunk:Vector4 in trunks:
			var d := Vector2(v.x-trunk.x,v.z-trunk.y).length_squared()
			if d>closest:continue
			closest=d
			anchor = Vector3(trunk.x,minf(trunk.z,p.y+64.*v.w),trunk.y)
		var across := (anchor-p).cross(Vector3.UP).normalized()
		var end := p+Vector3.UP*(v.w*22.)
		var knuckle := end+Vector3.UP*(v.w*21.)+(anchor-end)*Vector3(.17,0,.17)
		var start := anchor
		for i in 18:
			var t := (i+1.)/18.
			var curve := anchor.lerp(knuckle,t).lerp(knuckle.lerp(end,t),t)
			var tip := curve if i<17 else end
			var beam := tip-start
			var normal := beam.cross(across).normalized()
			var r := (1.-smoothstep(.0,.76,t))*3.7+.6
			var rr := (1.-smoothstep(.0,.76,t-1./18.))*3.7+.6
			for k in 8:
				for uv:Vector2 in QUAD:
					var theta := TAU*(k+uv.x)/8.
					var radial := across*cos(theta)+normal*sin(theta)
					vines.set_normal(radial)
					vines.set_color(Color("9f6324") if i<14 else Color("ffd575"))
					vines.add_vertex(start+beam*uv.y+radial*lerpf(rr,r,uv.y))
			start=tip
	var m:=MeshInstance3D.new()
	m.mesh=vines.commit()
	var mat:=StandardMaterial3D.new()
	mat.cull_mode=BaseMaterial3D.CULL_DISABLED
	mat.vertex_color_use_as_albedo=true
	m.material_override=mat
	add_child(m)

func texture_grove() -> void:
	var mat:=ShaderMaterial.new()
	mat.shader=preload("res://regions/forest/leaflight.gdshader")
	mat.set_shader_parameter("spore",field)
	for batch:MultiMeshInstance3D in find_children("*","MultiMeshInstance3D",false,false):
		var file:=batch.multimesh.mesh.resource_path.get_file().get_slice(".",0)
		if file in ["elder","beech","ginkgo","grove","canopy"]:batch.material_override=mat

func bank() -> void:
	for side:float in [-1.,1.]:
		for i in 380:
			var s:=rng.randf_range(-922.,623.)
			var axis:=route.tangent(s).cross(Vector3.UP).normalized()*side
			var first:=route.point(s)
			var p:=first
			var distance:=8.
			while distance<73. and ground.at(p.x,p.z)<1.5:
				distance+=2.
				p=first+distance*axis
			distance=maxf(distance,19.)
			var size:=rng.randf_range(.56,1.33)
			var kind:="fern"
			if i%7==0: kind="foxglove"
			elif i%6==0: kind="gillcap"
			elif i%3==0 or i%4==0:kind=""
			# Breaks in the planting leave the low slate and the water visible.
			p=first+axis*(distance+(rng.randf_range(1,27) if kind else rng.randf_range(-5,2)))
			p.y=ground.at(p.x,p.z)-.38
			var angle:=rng.randf()*360.
			if kind:inst(kind,p,angle,size*(.82 if kind!="gillcap" else .91))
			if i%2==0:
				var plant:="fern" if i%3==0 else "foxglove"
				var spot:=p+Vector3(rng.randf_range(-5,5),0,rng.randf_range(-6,6))
				spot.y=ground.at(spot.x,spot.z)-.5
				var turn:=rng.randf()*360.
				if spot.y>-.53:inst(plant,spot,turn,size*.51)
			if i%9==0 and distance<49.:
				var pad:=first+(distance-11.)*axis
				if ground.at(pad.x,pad.z)<-.6:
					pad.y=0.
					inst("lily",pad,rng.randf()*360.,size)
	for spot in [Vector3(-22,5,-22),Vector3(33,9,-48),Vector3(-26,12,-79),
			Vector3(-10,8,-147),Vector3(30,22,-249),Vector3(-34,18,-410),
			Vector3(-410,51,-338),Vector3(-262,34,-130),Vector3(-288,15,72),
			Vector3(-109,26,221),Vector3(24,13,49),Vector3(-405,141,-496)]:
		var fly:=place("fae",spot,rng.randf_range(-56,56),rng.randf_range(1.18,2.23))
		flies.append(fly)
		lights.append(spot)
	for i in 136:
		var s:=rng.randf()*route.length
		var p:=route.point(s)+route.tangent(s).cross(Vector3.UP).normalized()*(1. if i%2 else -1.)*rng.randf_range(19,65)
		p.y+=rng.randf_range(-14.,33.)
		inst("fae",p,rng.randf()*360.,rng.randf_range(.61,2.11))

func veil(s:SurfaceTool,shader:Shader,noise:=true) -> void:
	var sheet:=MeshInstance3D.new()
	sheet.mesh=s.commit()
	var mat:=ShaderMaterial.new()
	mat.shader=shader
	if noise: mat.set_shader_parameter("spore",field)
	sheet.material_override=mat
	sheet.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sheet.layers=2
	add_child(sheet)

func ribbons_of_light() -> void:
	var mist:=SurfaceTool.new()
	mist.begin(Mesh.PRIMITIVE_TRIANGLES)
	var above:=sun.basis.z
	# Narrow fans of light through the broad gaps between the tree crowns.
	for pos:Vector3 in [Vector3(-34,0,-62),Vector3(-16,0,-180),Vector3(-57,0,-263),Vector3(-18,0,-408),
			Vector3(25,0,-553),Vector3(-374,6,-254),Vector3(-273,0,-62),Vector3(-310,0,125),
			Vector3(-28,0,73),Vector3(-163,0,169),Vector3(156,70,-691),Vector3(-64,243,-936)]:
		for i in 4:
			var width:=rng.randf_range(7.,38.)
			var angle:=rng.randf_range(-.96,1.2)
			var base:=pos+Vector3(rng.randf_range(-43.,34.),-9.,rng.randf_range(-41,24))
			var side:=Vector3(cos(angle),0,sin(angle))
			var params:=Vector2(rng.randf()*10.,rng.randf_range(.035,.13))
			for uv:Vector2 in QUAD:
				mist.set_uv(uv)
				mist.set_uv2(params)
				mist.add_vertex(base+above*uv.y*287.+side*(uv.x-.5)*2.*width*(1.43-.94*uv.y))
	veil(mist,preload("res://regions/forest/dapple.gdshader"))
	var pollen:=SurfaceTool.new()
	pollen.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 1630:
		var s:=rng.randf()*route.length
		var p:=route.point(s)+route.tangent(s).cross(Vector3.UP).normalized()*rng.randf_range(-54.,54.)
		p.y+=rng.randf_range(-28.,42.)
		var size:=Vector2(i*.35,rng.randf_range(.9,4.2))
		for uv:Vector2 in QUAD:
			pollen.set_uv(uv)
			pollen.set_uv2(size)
			pollen.add_vertex(p)
	veil(pollen,preload("res://regions/forest/seed.gdshader"),false)
	var falls:=SurfaceTool.new()
	falls.begin(Mesh.PRIMITIVE_TRIANGLES)
	for step in [Vector4(95.7,48,69,65),Vector4(69.7,64,43,86),Vector4(43.7,85,17,105),Vector4(17.7,104,0,119)]:
		for k in 15:
			for uv:Vector2 in QUAD:
				var t:float=(k+uv.y)/15.
				var x:=lerpf(21.,11.,step.x*.01)*(.5-uv.x)
				falls.set_uv(Vector2(uv.x,t))
				falls.add_vertex(SHRINE+Vector3(x,lerpf(step.x,step.z-.7,t*t),lerpf(step.y,step.w,pow(t,.65))))
	veil(falls,preload("res://regions/forest/mirrorfalls.gdshader"))

func blocked(p:Vector3) -> bool:
	if p.y<ground.at(p.x,p.z)+1.2: return true
	var x:=absf(p.x)
	if absf(p.z+120.)<13. and x<99. and p.y>minf(63.,69.-35.*pow(x/85.,2.95)) and p.y<81.: return true
	if absf(x-110.)<34. and absf(p.z+120.)<34. and p.y<185.: return true
	for root:Vector2 in ROOTS:
		if absf(p.z-root.y)<15. and x<82. and p.y<86.:
			if x>42. or p.y>=52.-4.*pow(x/35.,2.): return true
		if Vector2(p.x,p.z).distance_squared_to(root)<361. and p.y<169.: return true
	var in_tree:=p-HEART
	if absf(in_tree.z)<121. and Vector2(in_tree.x,in_tree.z).length()<138. and p.y<356.:
		var h:=151.-.81*in_tree.z+.0003*in_tree.z*in_tree.z
		if pow(in_tree.x/60.,2.)+pow((p.y-h)/75.,2.)>1.:return true
	var terrace:=p-SHRINE
	if Vector2(terrace.x,terrace.z).length()<clampf(116.-p.y*.64,38.,111.) and p.y<246.: return true
	var rose:=(p-CATHEDRAL).abs()
	if rose.z<53. and rose.x<88. and rose.y<117.: return true
	for tree:Vector4 in stems:
		if p.y<tree.z and Vector2(tree.x-p.x,tree.y-p.z).length_squared()<tree.w*tree.w: return true
	for m:Vector4 in beds:
		var h:=(p.y-m.z)/m.w
		var r:=11. if h<30. else 30.*sqrt(maxf(0.,1.-pow((h-37.)/22.,2.)))
		if Vector2(p.x-m.x,p.z-m.y).length_squared()<r*r*m.w*m.w: return true
	for v:Vector4 in moorings:
		var relative:=(p-Vector3(v.x,v.y,v.z))/v.w
		if Vector2(relative.x,relative.z).length()<17. and absf(relative.y)<18.:return true
	for span in spans:
		var spot:=span*p
		if absf(spot.x)<51. and absf(spot.z)<5. and absf(spot.y+5.*(1.-pow(spot.x/50.,2.)))<4.: return true
	return false

func animate(seconds:float) -> void:
	for i in kites.size():
		var pod:=kites[i]
		pod.position.y=heights[i]+sin(seconds*.46+i*3.)*3.
		pod.rotation.z=.05*sin(seconds*.94+i*2.9)
	for i in flies.size():
		flies[i].position=lights[i]+Vector3(sin(seconds*1.11+i*2.31)*4.,sin(seconds*1.7+i)*2.32,cos(seconds*1.15+i)*3.)
		flies[i].rotation.z=.13*sin(seconds*13.-i*7.)
