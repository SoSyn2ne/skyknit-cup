extends "res://regions/realm.gd"

# Three bays along the same stream, facing a westbound turn.
const LOTUS:=Vector3(0,0,-138)
const JADE:=Vector3(0,0,-310)
const PALACE:=Vector3(-74,53,-1076)
const PAGODA:=Vector3(348,34,-301)
const CUTS:=[Vector3(-67,0,-602),Vector3(-169,0,-595),Vector3(-270,0,-602)]
const DOCKS:=[Vector3(28,0,-31),Vector3(-23,0,-242),Vector3(70,0,-473),Vector3(-376,0,-636),
	Vector3(-455,0,-678),Vector3(379,0,-701),Vector3(76,0,178),Vector3(174,0,182),Vector3(53,0,96)]
const MOORINGS:=[159.,-8.,48.,187.,-163.,26.,-91.,-70.,134.]
const DAYBOAT:=Vector3(222,0,57)
const BEAST:=Vector3(169,82,265)
const WEIR:=Vector3(112,0,229)
const TEA:=[
	# Scene, x, z, direction to its front, scale
	["tea",-55,-25,90.,1.],["paper",-57,-77,90.,.95],["paper",58,-31,-90.,1.],["tea",56,-79,-90.,.88],
	["paper",56,-211,-90.,.95],["tea",55,-261,-90.,1.],["tea",-56,-207,90.,.87],["paper",-58,-256,90.,.96],
	["tea",173,-410,-47.,1.01],["paper",220,-492,-76.,1.09],
	["paper",-347,-529,177.,1.],["tea",-368,-746,-48.,.94],
	["tea",313,-737,173.,1.1],["paper",461,-771,-66.,1.26],
	["tea",482,-716,-91.,1.06],["paper",498,-667,-106.,.91],
	["tea",327,-543,116.,.91],["paper",198,-559,92.,1.11],
	["tea",399,-74,-76.,1.12],["paper",400,-20,-86.,1.04],["tea",-25,213,157.,.96]]
const ROOFS:=[
	Vector4(-145,43,90.,.96),Vector4(-126,-61,72.,.92),Vector4(-145,-192,72.,1.15),
	Vector4(-155,-311,74.,1.33),Vector4(-91,-376,110.,.92),Vector4(-26,-467,63.,.98),
	Vector4(104,-272,-102.,.81),Vector4(123,-119,-73.,1.15),Vector4(220,-313,-110.,1.18),
	Vector4(-128,-518,181.,1.),Vector4(-221,-516,177.,.88),Vector4(-319,-680,4.,.83),
	Vector4(-230,-704,-12.,1.02),Vector4(-135,-699,6.,.95),Vector4(-38,-711,15.,1.1),
	Vector4(-406,-488,151.,.88),Vector4(-522,-688,82.,1.22),Vector4(-501,-811,67.,1.37),
	Vector4(-375,-913,-23.,1.36),Vector4(-265,-975,13.,1.04),Vector4(-10,-857,183.,1.24),
	Vector4(126,-982,-13.,1.1),Vector4(241,-998,12.,1.12),Vector4(158,-770,-173.,1.14),
	Vector4(231,-708,157.,.83),Vector4(415,-854,-35.,1.38),Vector4(530,-792,-64.,1.13),
	Vector4(546,-654,-112.,1.53),Vector4(467,-576,-141.,1.15),Vector4(393,-528,157.,.88),
	Vector4(197,-657,76.,1.07),Vector4(299,-706,106.,.76),Vector4(187,-403,120.,.93),
	Vector4(534,-358,-88.,1.02),Vector4(569,-228,-116.,1.36),Vector4(493,-142,-147.,.92),
	Vector4(219,-186,98.,.92),Vector4(122,-73,42.,.95),Vector4(404,68,-103.,.97),
	Vector4(368,200,-149.,.89),Vector4(232,293,171.,1.18),Vector4(89,277,189.,1.22),
	Vector4(-47,170,111.,1.04),Vector4(-77,80,84.,.96)]
var ground:=preload("res://regions/relief.gd").new("res://art/lantern/basin.bin")
var rng:=RandomNumberGenerator.new()
var houses:Array[Transform3D]=[]
var hulls:Array[Node3D]=[]
var cranes:Transform3D
var koi:Transform3D
var parade:Node3D
var drift:Array[Node3D]=[]

func _ready() -> void:
	rng.seed=929135
	light(preload("res://regions/lantern/moon.gdshader"),Vector3(-24.6,-147,0),Color("759dff"),1.11,Color("677fc7"),Color("4e568a"),.00153)
	env.ambient_light_energy=.58
	env.tonemap_exposure=.835
	env.glow_intensity=.50
	env.glow_bloom=.019
	env.glow_hdr_threshold=1.02
	env.fog_sun_scatter=.012
	env.adjustment_saturation=1.18
	fill(Vector3(-25,10,0),Color("ffc080"),.47)
	fill(Vector3(41,93,0),Color("889ff5"),.23)
	var noise:=FastNoiseLite.new()
	noise.seed=187
	noise.frequency=.031
	noise.fractal_octaves=5
	noise.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	var texture:=noise.get_seamless_image(384,384)
	texture.generate_mipmaps()
	var field:=ImageTexture.create_from_image(texture)
	sky_light.set_shader_parameter("field",field)
	lake(preload("res://regions/lantern/canal.gdshader"))
	water.set_shader_parameter("field",field)
	var relief:=Image.create_from_data(ground.width,ground.depth,false,Image.FORMAT_RF,ground.h.to_byte_array())
	water.set_shader_parameter("bed",ImageTexture.create_from_image(relief))
	water.set_shader_parameter("corner",ground.origin-Vector2.ONE*ground.step*.5)
	water.set_shader_parameter("extent",Vector2(ground.width,ground.depth)*ground.step)
	var stone:=ShaderMaterial.new()
	stone.shader=preload("res://regions/lantern/waterfront.gdshader")
	stone.set_shader_parameter("field",field)
	var basin:=place("basin")
	for part in basin.find_children("*","MeshInstance3D",true,false):part.material_override=stone
	place("karst")
	place("hall",LOTUS,0.,.952)
	place("jade",JADE)
	place("palace",PALACE)
	place("pagoda",PAGODA,76.)
	var axis:=route.tangent(2690.)*Vector3(1,0,1)
	cranes=Transform3D(Basis.looking_at(axis.normalized()),route.point(2690.)*Vector3(1,0,1))
	place("cranes").transform=cranes
	var align:=route.tangent(2103.)*Vector3(1,0,1)
	koi=Transform3D(Basis.looking_at(align.normalized()),route.point(2103.)*Vector3(1,0,1))
	place("koi").transform=koi
	place("weir",WEIR,180.)
	place("stair",Vector3(-27,0,-671),15.)
	for side in [-1,1]:
		lantern(koi*Vector3(side*38.,38.,23.),Color("ff8c39"),47.,2.9)
		lantern(WEIR+Vector3(55*side,19,-18),Color("ff9051"),39.,2.9)
	for i in 3:
		place(["blossom","drum","silk"][i],CUTS[i],90.)
		lantern(CUTS[i]+Vector3(5,18,0),Color("ff934b"),27.,3.1)
		for side in [-1,1]:
			inst("lamp",CUTS[i]+Vector3(23,0,side*24),13.,1.3)
			inst("wish",CUTS[i]+Vector3(24,17,side*15),-42.,1.85)
	for side in [-1,1]:
		lantern(LOTUS+Vector3(34*side,23,26),Color("ff973f"),49.,4.9)
		lantern(LOTUS+Vector3(33*side,18,-24),Color("ffb35b"),43.,3.6)
		lantern(JADE+Vector3(47*side,27,18),Color("76d8ea"),53.,3.2)
		lantern(Vector3(side*34,18,-25),Color("ffb66a"),38.,2.41)
	houses_and_docks()
	gardens()
	stone_gardens()
	festival()
	flush(["grove","plum","row","guild","wish","lotus","lamp","float","bank"],225.)

func lantern(at:Vector3,tint:Color,reach:float,energy:float) -> void:
	var glow:=OmniLight3D.new()
	glow.position=at
	glow.omni_range=reach
	glow.light_color=tint
	glow.light_energy=energy
	glow.omni_attenuation=.76
	glow.light_specular=.39
	glow.distance_fade_enabled=true
	glow.distance_fade_begin=199.
	glow.distance_fade_length=148.
	add_child(glow)

func rooted(x:float,z:float) -> Vector3:
	return Vector3(x,ground.at(x,z)-.22,z)

func roof(id:String,x:float,z:float,angle:float,size_by:float) -> void:
	var p:=rooted(x,z)
	p.y=maxf(4.91,p.y)
	inst(id,p,angle,size_by)
	var ext:=Vector3(46.,39.,15.) if id in ["row","guild"] else Vector3(22.,36.,13.)
	var frame:=Transform3D(Basis(Vector3.UP,deg_to_rad(angle)).scaled_local(ext*size_by),p)
	houses.append(frame.affine_inverse())

func houses_and_docks() -> void:
	for design in TEA:roof(design[0],design[1],design[2],design[3],design[4])
	for i in ROOFS.size():
		var line:Vector4=ROOFS[i]
		roof("guild" if i in [1,2,5,7,10,11,13,16,18,20,21,24,27,28,32,33,37,38,40,42,43] else "row",line.x,line.y,line.z,line.w)
	for side in [-1,1]:
		for d in [-259,-209,-79,-29,21]:
			inst("quay" if (d==-29 or d==-209) == (side==1) else "embankment",Vector3(34*side,0,d),-90.*side)
		for d in range(-250,0,45):
			if absi(d+138)<46:continue
			inst("lamp",Vector3(side*37,6,d),4.,.74)
	for wall:Vector3 in [Vector3(-407,-723,-66),Vector3(-486,-705,91),Vector3(-488,-655,92),
		Vector3(464,-728,-90),Vector3(469,-679,-108),Vector3(441,-619,-139),
		Vector3(362,-100,-71),Vector3(377,-53,-86),Vector3(376,-3,-92),
		Vector3(-25,188,161),Vector3(-54,118,83),Vector3(197,-421,-79)]:
		inst("embankment" if wall.z<0 else "quay",Vector3(wall.x,0,wall.y),wall.z)
	for i in DOCKS.size():
		var boat:=place("punt",DOCKS[i],MOORINGS[i],1. if i==0 else .85)
		hulls.append(boat)
		if i in [0,3,6]:
			lantern(boat.position+boat.basis*Vector3(0,6,9),Color("ff993d"),17.,2.7)
	hulls.append(place("turtle",DAYBOAT,-67.))
	lantern(DAYBOAT+Vector3(-45,25,14),Color("ffb066"),39.,2.83)
	parade=place("dragon",BEAST,111.,1.05)

func gardens() -> void:
	# The city gives way to a willow reach, then a continuous grove of plums.
	for p:Vector4 in [
		Vector4(-42,11,-33,1.),Vector4(48,14,25,1.1),Vector4(-91,-245,115,1.31),
		Vector4(102,-309,34,1.39),Vector4(-31,-387,97,1.),Vector4(173,-350,3,1.29),
		Vector4(-367,-674,144,1.31),Vector4(-369,-714,102,1.13),Vector4(-482,-617,57,1.52),
		Vector4(-503,-659,73,1.44),Vector4(-502,-738,102,1.61),Vector4(-473,-795,13,1.22),
		Vector4(459,-591,-77,1.06),Vector4(317,-512,12,1.15),
		Vector4(414,119,18,1.42),Vector4(-63,125,75,1.08)]:
		inst("willow",rooted(p.x,p.y),p.z,p.w)
	for p:Vector2 in [Vector2(79,-261),Vector2(-81,-31),Vector2(-71,-217),Vector2(-36,-362),
		Vector2(26,-483),Vector2(19,-532),Vector2(-111,-548),Vector2(-260,-549),
		Vector2(-385,-549),Vector2(-367,-753),Vector2(-323,-787),Vector2(-310,-909),
		Vector2(-211,-913),Vector2(-217,-804),Vector2(-151,-814),Vector2(-92,-810),
		Vector2(89,-986),Vector2(163,-911),Vector2(194,-773),Vector2(230,-903),
		Vector2(324,-874),Vector2(353,-882),Vector2(464,-744),Vector2(485,-634),
		Vector2(203,-476),Vector2(182,-523),Vector2(428,-483),Vector2(453,-432),
		Vector2(339,-383),Vector2(251,-289),Vector2(479,-208),Vector2(394,-117),
		Vector2(211,-166),Vector2(97,-27),Vector2(330,226),Vector2(280,267),
		Vector2(275,297),Vector2(-95,4)]:
		inst("plum",rooted(p.x,p.y),rng.randf_range(0.,360.),rng.randf_range(1.14,1.73))
	for group:Vector3 in [Vector3(-220,-392,167),Vector3(-305,-89,175),Vector3(165,-252,84),
		Vector3(-351,-925,159),Vector3(-259,-779,94),Vector3(-160,-1173,135),
		Vector3(403,-998,161),Vector3(654,-641,175),Vector3(681,-194,144),
		Vector3(383,301,224),Vector3(-256,230,192)]:
		for i in 13:
			var spot:=rooted(group.x+group.z*rng.randf_range(-1.,1.),group.y+group.z*rng.randf_range(-1.,1.))
			if spot.y<8. or spot.y>135.:continue
			var angle:=rng.randf_range(0.,TAU)
			var size_by:=rng.randf_range(.92,1.6)
			var base:=spot.y
			for t:Vector2 in [Vector2(-27,-2),Vector2(-18,7),Vector2(-11,-9),Vector2(2,-2),
				Vector2(8,9),Vector2(17,-8),Vector2(25,4)]:
				var foot:=spot+Vector3(t.x,0,t.y).rotated(Vector3.UP,angle)*size_by
				base=minf(base,ground.at(foot.x,foot.z))
			if base<spot.y-size_by*12.:continue
			spot.y=base-1.
			inst("grove",spot,rad_to_deg(angle),size_by)
	for pool:Vector2 in [Vector2(-25,-28),Vector2(24,-75),Vector2(-21,-92),Vector2(-23,-172),
		Vector2(26,-196),Vector2(29,-263),Vector2(-19,-284),Vector2(58,-384),
		Vector2(-454,-670),Vector2(-411,-722),Vector2(-404,-640),Vector2(447,-703),
		Vector2(398,-659),Vector2(215,96),Vector2(92,182),Vector2(40,111),Vector2(25,38)]:
		for i in 7:
			var a:=rng.randf_range(0.,TAU)
			var rad:=rng.randf_range(1.,12.)
			var spot:=Vector3(pool.x+rad*cos(a),0,pool.y+rad*sin(a))
			if ground.at(spot.x,spot.z)<-.2:inst("lotus",spot,a*50.,rng.randf_range(.62,1.31))

func stone_gardens() -> void:
	for ledge:Vector4 in [
		Vector4(-167,-435,-87,1.),Vector4(-277,-391,143,2.),Vector4(-313,-158,140,1.82),
		Vector4(-122,142,-41,1.26),Vector4(-431,-551,119,1.31),Vector4(-552,-601,28,1.59),
		Vector4(-678,-722,87,1.82),Vector4(-535,-885,94,1.29),Vector4(-437,-983,74,1.41),
		Vector4(-250,-1153,16,1.63),Vector4(146,-1156,29,1.83),Vector4(261,-1104,-64,1.33),
		Vector4(303,-1035,8,1.06),Vector4(479,-982,-17,1.63),Vector4(593,-731,107,1.59),
		Vector4(550,-482,-117,1.11),Vector4(635,-437,84,1.83),Vector4(687,-262,109,1.61),
		Vector4(587,-105,119,1.36),Vector4(688,91,-21,1.82),Vector4(419,317,17,1.87),
		Vector4(122,383,-81,1.63),Vector4(-62,302,-65,1.24),Vector4(119,-206,88,.79),
		Vector4(272,-266,72,.85),Vector4(132,-406,124,.61),Vector4(-214,-758,152,.84)]:
		var p:=rooted(ledge.x,ledge.y)
		p.y-=13.*ledge.w
		inst("crag",p,ledge.z,ledge.w)
	for bank:Vector4 in [
		Vector4(-38,-139,89,1.36),Vector4(38,-137,-86,1.3),Vector4(-4,-387,128,.82),
		Vector4(18,-451,128,.95),Vector4(133,-373,-51,1.19),Vector4(167,-530,-64,1.28),
		Vector4(-46,-648,14,1.),Vector4(-63,-558,183,1.13),Vector4(-146,-554,177,.96),
		Vector4(-127,-641,13,1.),Vector4(-212,-642,-9,1.17),Vector4(-241,-550,174,1.18),
		Vector4(-299,-648,16,1.1),Vector4(-311,-562,183,1.18),Vector4(-404,-588,143,1.12),
		Vector4(-456,-617,131,1.),Vector4(-488,-752,69,1.28),Vector4(-384,-766,-45,1.2),
		Vector4(-327,-794,-18,1.1),Vector4(-226,-801,-23,1.),Vector4(-182,-897,-31,1.),
		Vector4(167,-802,193,.7),Vector4(289,-790,158,.89),Vector4(325,-759,155,.99),
		Vector4(387,-820,-49,1.),Vector4(380,-696,95,.76),Vector4(289,-663,154,1.33),
		Vector4(200,-538,75,1.08),Vector4(218,-462,73,1.14),Vector4(321,-340,-49,1.38),
		Vector4(352,-110,-53,.79),Vector4(214,-147,41,1.14),Vector4(218,-50,63,1.29),
		Vector4(382,51,-73,1.2),Vector4(346,149,-127,1.14),Vector4(244,224,156,1.3),
		Vector4(-30,139,119,.87),Vector4(-58,52,65,.99)]:
		var p:=Vector3(bank.x,clampf(ground.at(bank.x,bank.y)-1.6,-.72,13.),bank.y)
		inst("bank",p,bank.z,bank.w)
	for islet:Vector3 in [Vector3(-380,-686,127),Vector3(334,-672,-54),Vector3(227,-99,13),
		Vector3(42,61,97),Vector3(64,-506,19),Vector3(276,202,124)]:
		var at:=Vector3(islet.x,0,islet.y)
		inst("isle",at,islet.z)
		inst("willow" if islet.x!=64 else "plum",at+Vector3.UP*2.,islet.z+67.,.98)
	for trail:Vector3 in [Vector3(-19,-52,11),Vector3(23,-222,13),Vector3(129,-451,25),
		Vector3(-421,-697,35),Vector3(411,-682,31),Vector3(283,-101,14),
		Vector3(273,44,32),Vector3(220,108,35),Vector3(178,136,38),Vector3(104,153,31),Vector3(35,117,23)]:
		for i in int(trail.z):
			var p:=Vector3(trail.x+rng.randf_range(-28.,28.),0,trail.y+rng.randf_range(-32.,32.))
			if ground.at(p.x,p.z)<-1.:inst("float",p,rng.randf_range(0.,180.),rng.randf_range(.69,1.45))

func festival() -> void:
	# The lifted lights describe individual arcs so the next gate retains a dark centre.
	for arc:Vector4 in [Vector4(-192,80,-207,1.),Vector4(202,114,-241,1.2),Vector4(-35,68,-516,.66),
		Vector4(-160,86,-552,1.),Vector4(-429,99,-851,1.),Vector4(88,172,-1003,1.43),
		Vector4(373,66,-875,.77),Vector4(451,63,-647,.64),Vector4(242,75,-370,.8),
		Vector4(540,140,-273,1.42),Vector4(220,106,-65,1.),Vector4(256,70,199,1.04),
		Vector4(37,53,183,.68),Vector4(-72,54,99,.61)]:
		for i in 23:
			var u:=float(i)/22.
			var p:=Vector3(arc.x,arc.y,arc.z)+arc.w*Vector3(78.*sin(u*2.7)-42.,u*113.,u*81.-42.)
			p+=Vector3(rng.randf_range(-29.,29.),rng.randf_range(-21.,26.),rng.randf_range(-16.,16.))
			inst("wish",p,rng.randf_range(-80.,125.),rng.randf_range(.77,1.56))
	# The few closest lanterns are loose, tethered paper drifting above the canal.
	for p:Vector3 in [Vector3(-30,35,-66),Vector3(-27,42,-79),Vector3(23,25,-184),Vector3(19,31,-190),
		Vector3(-29,32,-259),Vector3(-373,52,-696),Vector3(347,38,-659),Vector3(431,49,-649),
		Vector3(352,35,33),Vector3(362,38,41),Vector3(159,49,190),Vector3(118,49,85),Vector3(45,47,111)]:
		var lamp:=place("wish",p,23.,1.1)
		lamp.set_meta("mooring",p)
		drift.append(lamp)

func blocked(p:Vector3) -> bool:
	if p.y<ground.at(p.x,p.z)+1.45:return true
	var a:=(p-LOTUS).abs()
	if a.x<101. and a.x>39. and a.z<34. and a.y<71.:return true
	if a.x<65. and a.z<39. and a.y>43.3 and a.y<90.:return true
	var ring:=p-JADE
	var r:=Vector2(ring.x,ring.y-38.).length()
	if absf(ring.z)<7.8 and r>43. and r<56.:return true
	if absf(ring.z)<17.4 and absf(ring.x)<76. and absf(ring.x)>31.+.51*ring.y and ring.y<15.:return true
	for at:Vector3 in CUTS:
		var gate:=(p-at).abs()
		if gate.x<22.7 and gate.z<49. and gate.y<41. and (gate.y>25.8 or gate.z>19.25):return true
	var wall:=(p-Vector3(-27,0,-671)).rotated(Vector3.UP,deg_to_rad(-15.))
	if absf(wall.x)<56. and wall.z>-21. and wall.z<3. and wall.y<46.:return true
	var court:=(p-PALACE).abs()
	if court.x<120. and court.z<62. and court.y<118.:return true
	var tower:=p-PAGODA
	if tower.y<274. and tower.x*tower.x+tower.z*tower.z<pow(56.-clampf(.11*tower.y,0.,27.),2.):return true
	var portal:=(koi.affine_inverse()*p).abs()
	if portal.z<17. and portal.x<95. and portal.y<105. and (portal.x>39. or portal.y>75.):return true
	var dam:=(p-WEIR).abs()
	if dam.x<93. and dam.z<14. and (dam.y<16. or (dam.y<60. and (dam.x<31. or dam.x>68.))):return true
	var bridge:=(cranes.affine_inverse()*p).abs()
	if bridge.z<21. and bridge.x<101.:
		if bridge.y<29. or (bridge.x>44. and bridge.y<134.):return true
	var ship:=hulls[-1].transform.affine_inverse()*p
	if absf(ship.z)<46. and absf(ship.x)<16. and ship.y<25.:return true
	if minf(absf(ship.z-15.),absf(ship.z+13.))<4. and absf(ship.x)<17. and ship.y<72.:return true
	if p.y<79.:
		for house in houses:
			var q:Vector3=house*p
			if q.y<1. and absf(q.x)<1. and absf(q.z)<1.:return true
	return false

func animate(t:float) -> void:
	for i in hulls.size():
		var wave:=.89*t+i*4.1
		hulls[i].position.y=.23*sin(wave)
		hulls[i].rotation.z=.016*sin(wave*1.58)
	parade.position=BEAST+Vector3(4.*sin(.26*t),7.*sin(t*.61),3.*cos(t*.38))
	parade.rotation.z=sin(t*.73)*.064
	for i in drift.size():
		var anchor:Vector3=drift[i].get_meta("mooring")
		var wave:=i*6.7+t*.61
		drift[i].position=anchor+Vector3(cos(wave*.81),2.4*sin(wave),.94*sin(2.2*wave))
		drift[i].rotation.z=.13*sin(wave*1.37)

func frame_view(camera:Camera3D,race) -> void:
	super.frame_view(camera,race)
	water.set_shader_parameter("rider",race.pos)
	water.set_shader_parameter("heading",Vector2(race.direction.x,race.direction.z).normalized())
	var breeze:=smoothstep(17.,51.,race.speed)*(1.-smoothstep(7.,22.,race.pos.y))
	water.set_shader_parameter("air",breeze if race.running else 0.)
