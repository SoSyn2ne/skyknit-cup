extends "res://regions/realm.gd"

const LIBRARY := Vector3(326,0,-417)
const GARDEN := Vector3(242,31,64)
const ARCH := Vector3(-284.,8,-791.)
const ARCH_YAW := 40.
const ARCH_WIDTH := 1.19
const DHOW := Vector3(203,104,367)
const COMET := Vector3(242,12,-990)
const MARKET := Vector3(-105,29,-47)
const QUAD := [Vector2(-1,0),Vector2(1,0),Vector2(1,1), Vector2(-1,0),Vector2(1,1),Vector2(-1,1)]
const PLANETS := [
	Vector4(-154,231,-367,.73),Vector4(224,264,-592,.92),
	Vector4(42,143,-889,.77), Vector4(-354,196,-707,1.06),
	Vector4(-104,227,-1090,.68), Vector4(265,181,-1135,.9),
	Vector4(572,248,-741,1.22),Vector4(611,217,122,1.31),
	Vector4(376,268,367,.83),Vector4(-97,147,199,.9)]
# Each massif is placed for a different fly-by. Exposed tips mark turns.
const FINS := [
	Vector4(-172,-266,76,.94),Vector4(174,-212,26,.84),
	Vector4(-407,-405,-30,1.49),Vector4(-104,-787,176,.52),
	Vector4(-369,-726,-112,.94),Vector4(-496,-920,-76,1.56),
	Vector4(-400,-1047,154,.8),Vector4(-264,-1142,18,.73),
	Vector4(-63,-867,-86,.81),Vector4(114,-826,-135,.56),
	Vector4(211,-1179,35,1.27),Vector4(395,-1173,41,.76),
	Vector4(521,-1020,22,.71),Vector4(272,-818,66,.5),
	Vector4(596,-850,72,1.4),Vector4(502,-642,83,.9),
	Vector4(214,-603,83,.72),Vector4(503,-475,14,.84),
	Vector4(134,-268,-68,.42),Vector4(472,-199,-35,.58),
	Vector4(601,-143,-23,.94),Vector4(562,68,131,.89),
	Vector4(417,358,142,1.21),Vector4(321,517,154,.94),
	Vector4(-111,316,-153,.89),Vector4(-269,45,30,1.22)]

var ground := preload("res://regions/relief.gd").new("res://art/dunes/erg.bin")
var rng := RandomNumberGenerator.new()
var grain: ImageTexture
var orbits:Array[Transform3D]=[]
var shells:Array[Vector4]=[]
var lamps:Array[Node3D]=[]
var ship:Node3D
var glints:=SurfaceTool.new()
var strands:=SurfaceTool.new()

func _ready() -> void:
	rng.seed=139747
	light(preload("res://regions/dunes/firmament.gdshader"),Vector3(-8,150,0),Color("ffb362"),3.13,Color("96a3fd"),Color("f78a65"),.00074)
	sun.light_specular=1.16
	sun.light_angular_distance=.69
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance=263.
	sun.directional_shadow_split_1=.33
	env.fog_sun_scatter=.083
	env.ambient_light_energy=.52
	env.adjustment_contrast=1.087
	env.adjustment_saturation=1.12
	env.tonemap_exposure=.83
	env.glow_intensity=.46
	fill(Vector3(-24,-19,0),Color("f4bb9c"),1.22)
	fill(Vector3(28,-116,0),Color("c888f9"),.52)
	var noise:=FastNoiseLite.new()
	noise.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	noise.seed=13475
	noise.fractal_octaves=5
	noise.frequency=.027
	var img:=noise.get_seamless_image(512,512)
	img.generate_mipmaps()
	grain=ImageTexture.create_from_image(img)
	sky_light.set_shader_parameter("field",grain)
	var sand:=ShaderMaterial.new()
	sand.shader=preload("res://regions/dunes/sand.gdshader")
	sand.set_shader_parameter("field",grain)
	sand.set_shader_parameter("toward_sun",sun.basis.z)
	for name0:String in ["erg","sands"]:
		for m:MeshInstance3D in place(name0).find_children("*","MeshInstance3D",true,false):
			m.material_override=sand
			if name0=="sands":m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	place("market",MARKET,21.)
	for side:float in [-1.,1.]:
		place("sphinx",Vector3(side*128.,15.,-419.),-side*52.)
	for i in [1,2]:
		var frame:=Transform3D(route.mark_frame(i),route.mark_position(i))
		place("zodiac" if i==1 else "ecliptic").transform=frame
		orbits.append(frame.affine_inverse())
	place("zenith",Vector3(0,119,-423))
	place("arch",ARCH,ARCH_YAW).scale.x *= ARCH_WIDTH
	ship=place("dhow",DHOW,171.)
	place("comet",COMET,-70.2)
	place("portal",LIBRARY)
	place("library",LIBRARY)
	place("garden",GARDEN,128.)
	vigil()
	caravans()
	wind()
	flush(["fin","stack","palm","grass","ochre","lantern","camel"],360.)

func vigil() -> void:
	for z in [-148,-101,0,98,145]:
		var lamp:=OmniLight3D.new()
		lamp.position=LIBRARY+Vector3(0,50,z)
		lamp.light_color=Color("68cafa") if z==0 else Color("ff9a45")
		lamp.light_energy=(8.2 if z==0 else 4.7)
		lamp.omni_range=126. if z==0 else 85.
		lamp.omni_attenuation=1.16
		add_child(lamp)
	var shaft:=SurfaceTool.new()
	shaft.begin(Mesh.PRIMITIVE_TRIANGLES)
	for layer in 3:
		for i in 60:
			for uv:Vector2 in QUAD:
				var u:float=(i+(uv.x+1.)*.5)/60.
				var theta:=TAU*u
				var width:=21.+uv.y*34.-layer*6.
				shaft.set_uv(Vector2(u+.23*layer,uv.y))
				shaft.add_vertex(LIBRARY+Vector3(cos(theta)*width+12.*uv.y,132.-133.*uv.y,sin(theta)*width))
	field_mesh(shaft,preload("res://regions/dunes/zenith.gdshader"),true)
	for v:Vector4 in PLANETS:
		lamps.append(place("balloon",Vector3(v.x,v.y,v.z),v.x,v.w))

func field_mesh(s:SurfaceTool,program:Shader,bind_tex:=false) -> void:
	var m:=MeshInstance3D.new()
	m.mesh=s.commit()
	var mat:=ShaderMaterial.new()
	mat.shader=program
	if bind_tex:mat.set_shader_parameter("field",grain)
	m.material_override=mat
	m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.layers=2
	add_child(m)

func rooted(model:String,x:float,z:float,yaw:float,k:=1.,bury:=0.) -> Vector3:
	var p:=Vector3(x,ground.at(x,z)-bury,z)
	inst(model,p,yaw,k)
	return p

func dwelling(model:String,x:float,z:float,yaw:float,k:=1.) -> void:
	var p:=rooted(model,x,z,yaw,k)
	var h:float={"tent":12.,"caravan":36.,"windtower":64.}[model]
	shells.append(Vector4(x,p.y+k*h,z,k*(12. if model=="tent" else 17.)))

func caravans() -> void:
	for i in FINS.size():
		var v:Vector4=FINS[i]
		var model:="fin" if i%5 in [0,1,3] else "stack"
		var p:=rooted(model,v.x,v.y,v.z,v.w,6.)
		var h:float=(173. if model=="fin" else 234.)*v.w
		shells.append(Vector4(v.x,p.y+h,v.y,(30. if model=="fin" else 44.)*v.w))
	# Long sunlit skyline; no distance-based cuts to the tabletop silhouettes.
	for i in range(39):
		var a:=TAU*i/39.
		var r:=1177.+195.*sin(a*7.)
		var pos:=Vector3(112.+cos(a)*r,-27.,-416.+sin(a)*r)
		inst("stack" if i%4 else "fin",pos,rad_to_deg(a)+71.,rng.randf_range(.61,1.94),Vector3(1.72,1,1.24))
	dwelling("caravan",86,-74,-28.,1.08)
	dwelling("windtower",141,-102,-57.,1.27)
	dwelling("caravan",-115,-141,71.,.86)
	dwelling("windtower",-225,-318,55.,.93)
	dwelling("tent",-86,-280,61.,1.25)
	dwelling("tent",85,-288,-38.,.87)
	dwelling("tent",-116,-600,94.,.91)
	dwelling("caravan",-180,-634,143.,1.23)
	dwelling("windtower",-228,-620,140.,.81)
	dwelling("tent",-343,-923,51.,1.2)
	dwelling("caravan",43,-1139,13.,1.34)
	dwelling("windtower",92,-1093,-32.,1.44)
	dwelling("tent",106,-830,-160.,1.17)
	dwelling("tent",48,-837,-165.,.88)
	dwelling("windtower",539,-778,-95.,.94)
	dwelling("caravan",224,-706,61.,1.17)
	dwelling("caravan",183,-119,62.,1.4)
	dwelling("windtower",123,79,82.,1.13)
	dwelling("caravan",99,109,102.,.85)
	dwelling("caravan",-105,160,66.,1.1)
	dwelling("windtower",8,309,176.,1.45)
	dwelling("tent",69,312,134.,1.32)
	dwelling("tent",142,311,-176.,.97)
	dwelling("tent",235,332,162.,1.1)
	dwelling("tent",284,340,-173.,1.43)
	dwelling("caravan",343,313,-138.,.88)
	dwelling("windtower",457,270,-136.,1.41)
	dwelling("tent",466,208,-112.,.93)
	for i in range(14):
		var theta:float=lerpf(-.29,1.24,i/13.)
		rooted("camel",117.+191.*sin(theta),132.+162.*cos(theta),theta* -57.-79.,rng.randf_range(1.03,1.42))
	for v:Vector2 in [Vector2(-53,-76),Vector2(81,-103),Vector2(-122,-172),Vector2(164,-83),
			Vector2(-81,-356), Vector2(81,-351),Vector2(-132,-616),Vector2(-25,-858),Vector2(74,-1096),
			Vector2(-366,-891),Vector2(100,-833),Vector2(488,-649),Vector2(173,-92),Vector2(345,-8),
			Vector2(117,128),Vector2(-76,116),Vector2(45,327),Vector2(242,338),Vector2(351,314)]:
		for i in range(rng.randi_range(4,13)):
			var q:=v+Vector2.RIGHT.rotated(rng.randf()*TAU)*rng.randf_range(3.,30.)
			rooted("palm",q.x,q.y,rng.randf_range(0.,360.),rng.randf_range(.87,2.12),.84)
	for i in 1450:
		var x:=rng.randf_range(-590.,719.)
		var z:=rng.randf_range(-1214.,412.)
		if absf(x-326)<150. and absf(z+417.)<214.:continue
		if sin(x*.041)+cos(z*.037+x*.009)<.04:continue
		var size:=rng.randf_range(.32,1.28)
		if i%6==0:
			var p:=Vector3(x,ground.at(x,z)+12.,z)
			if p.distance_to(route.point(route.curve.get_closest_offset(p)))<53.:continue
			rooted("ochre",x,z,z*.34,size,4.7)
		else:rooted("grass",x,z,z*11.,size*1.85)
	for s in [79,163,282,639,824,1088,1282,1550,2018,2194,2913,3249,3471,3651,3734]:
		for side:float in [-1.,1.]:
			var p:=route.point(s)+route.tangent(s).cross(Vector3.UP).normalized()*43.*side
			rooted("lantern",p.x,p.z,p.z,1.27)

func star(p:Vector3,r:float) -> void:
	var k:=rng.randf_range(-120.,120.)
	for uv:Vector2 in QUAD:
		glints.set_uv(Vector2(uv.x,2.*uv.y-1.))
		glints.set_uv2(Vector2(k,r))
		glints.add_vertex(p)

func wind() -> void:
	glints.begin(Mesh.PRIMITIVE_TRIANGLES)
	strands.begin(Mesh.PRIMITIVE_TRIANGLES)
	for group:Vector3 in [
			Vector3(-24,-356,82),Vector3(93,-206,66),Vector3(-97,-627,117),
			Vector3(-204,-706,148),Vector3(-72,-1079,186),Vector3(94,-957,118),
			Vector3(415,-904,129),Vector3(384,-716,117),Vector3(301,-132,79),
			Vector3(334,223,158),Vector3(51,213,151),Vector3(-103,34,76)]:
		for j in range(125):
			var p:=Vector3(group.x+rng.randfn(0.,group.z*.39),0.,group.y+rng.randfn(0.,group.z*.25))
			p.y=ground.at(p.x,p.z)+rng.randf_range(.31,5.1)
			star(p,rng.randf_range(.27,1.31))
	for i in 246:
		var p:=LIBRARY+Vector3(rng.randf_range(-45.,45.),rng.randf_range(7.,110.),rng.randf_range(-87.,87.))
		star(p,rng.randf_range(.067,.48))
	# Sparks braid into small intermittent threads in dune troughs, far below
	# the gates. The sky track itself remains open and free in all directions.
	for section:Vector2 in [Vector2(38,351),Vector2(492,853),Vector2(1212,1596),
			Vector2(1770,2239),Vector2(2771,3133),Vector2(3278,3784)]:
		var divisions:=ceili(section.y-section.x)
		for strand in 2:
			var shift:=float(strand)*9.13
			var chain:=[PackedVector3Array(),PackedVector3Array()]
			for i in range(divisions+1):
				var s:=section.x+i
				var right:=route.tangent(s).cross(Vector3.UP).normalized()
				var lateral:=13.*sin(s*.024)+sin(s*.031+shift)*3.3+strand*6.-6.8
				for side in 2:
					var p:=route.point(s)+right*(lateral+(1. if side else -1.)*1.24)
					p.y=ground.at(p.x,p.z)+.45
					chain[side].append(p)
					if side==1 and rng.randf()<.1:star(p,rng.randf_range(.42,1.16))
			for i in divisions:
				for uv:Vector2 in QUAD:
					var j:=i+int(uv.y)
					strands.set_uv(Vector2(uv.x,j))
					strands.set_uv2(Vector2(shift,float(j)/divisions))
					strands.add_vertex(chain[int(uv.x>0.)][j])
	field_mesh(glints,preload("res://regions/dunes/sparks.gdshader"))
	field_mesh(strands,preload("res://regions/dunes/stardust.gdshader"))

func animate(seconds:float) -> void:
	var swell:=seconds*.37
	ship.position=DHOW+Vector3(9.*sin(swell*.32),4.2*sin(swell),3.*cos(swell*.51))
	ship.rotation=Vector3(.042*sin(swell+.9),deg_to_rad(171.)+.043*cos(swell*.72),-.051*cos(swell))
	for i in lamps.size():
		var data:Vector4=PLANETS[i]
		var t:=seconds*.23+1.12*i
		lamps[i].position=Vector3(data.x,data.y,data.z)+Vector3(18.*sin(t*.46),7.1*sin(t),8.*cos(t*.69))
		lamps[i].rotation.z=.061*sin(1.32*t)
		lamps[i].rotation.y=2.*i+.08*t

func blocked(p:Vector3) -> bool:
	if p.y<ground.at(p.x,p.z)+1.45:return true
	for inv:Transform3D in orbits:
		var q:=inv*p
		if absf(q.z)>8.6:continue
		if Vector2(q.x/92.,q.y/62.).length_squared()>=1. and Vector2(q.x/117.,q.y/83.).length_squared()<=1.:return true
	var pair:=(Vector3(absf(p.x),p.y,p.z)-Vector3(128,15,-419)).abs()
	if pair.x<45. and pair.z<40. and pair.y<83.:return true
	var vault:=(p-LIBRARY).abs()
	if vault.z<186. and vault.x<120. and p.y<198.:
		if vault.z<82.:
			var radius:=Vector2(vault.x,vault.z).length()
			if (p.y>105. and radius>32.) or (vault.x>38. and radius>76.):return true
		elif vault.x>42. or p.y>91.:return true
	var hull:=(p-DHOW).rotated(Vector3.UP,deg_to_rad(-171.)).abs()
	if hull.x<69. and hull.z<21. and hull.y<23.:return true
	var cut:=(p-ARCH).rotated(Vector3.UP,deg_to_rad(-ARCH_YAW)).abs()
	cut.x/=ARCH_WIDTH
	if cut.x<128. and cut.z<37. and cut.y<181. and (cut.x>47. or cut.y>113.):return true
	var gate:=(p-COMET).rotated(Vector3.UP,deg_to_rad(70.2)).abs()
	if gate.x<145. and gate.z<39. and gate.y<202. and (gate.x>58. or gate.y>141.):return true
	var stall:=(p-MARKET).rotated(Vector3.UP,deg_to_rad(-21.)).abs()
	if stall.x<61. and stall.z<51. and stall.y<70.:return true
	if Vector2(p.x-GARDEN.x,p.z-GARDEN.z).length_squared()<81.*81. and p.y<224.:return true
	for v:Vector4 in shells:
		if p.y<v.y and Vector2(p.x-v.x,p.z-v.z).length_squared()<v.w*v.w:return true
	return false
