extends "res://regions/realm.gd"

# Flight one cuts below the ornate main span. Returning over the running
# rails leaves 26 m above the chimney, even as the train crosses the valley.
const RAIL := -362.
const MILL := Vector3(-116,17,-160)
const SILO := Vector3(-32,20,-932)
const CREST := Vector3(301,153,-543)
const CART := Vector3(282,25,239)
const PRESS := Vector3(-220,53,-624)
const GARLAND := Vector3(209,38,143)
const TRI := [Vector2(0,-1),Vector2(1,-1),Vector2(1,1),Vector2(0,-1),Vector2(1,1),Vector2(0,1)]
const CUTS := [
	Vector4(-267,-208,61,1.41),Vector4(-304,-339,69,1.1),
	Vector4(-451,-505,77,.93),Vector4(-512,-651,96,1.32),
	Vector4(-328,-979,-8,.84),Vector4(-249,-1081,23,.91),
	Vector4(78,-1164,-11,1.04),Vector4(491,-891,-113,1.23),
	Vector4(497,-792,-87,1.32),Vector4(193,-639,106,.89),
	Vector4(181,-523,77,.9),Vector4(227,-458,38,1.17),
	Vector4(315,-443,23,1.2),Vector4(185,-325,-52,.9),Vector4(610,-572,-76,1.32),
	Vector4(701,-179,-80,1.55),Vector4(625,105,-95,1.04),
	Vector4(345,362,168,1.35),Vector4(63,333,-178,1.12),
	Vector4(49,247,168,.8),Vector4(-183,178,127,1.05),Vector4(-331,-90,40,1.35)]
const SHEDS := [
	["bakery",Vector3(-81,19,-236),47.,1.],["inn",Vector3(96,26,-215),-38.,1.14],
	["cote",Vector3(89,21,-113),-66.,1.04],["cote",Vector3(-125,27,-289),33.,1.17],
	["cote",Vector3(-301,62,-481),170.,1.52],["cote",Vector3(141,52,41),23.,1.16]]
var ground:=preload("res://regions/relief.gd").new("res://art/meadow/downs.bin")
var rng:=RandomNumberGenerator.new()
var sails:Node3D
var wheel:Node3D
var train:=Node3D.new()
var axles:Array[Node3D]=[]
var kites:Array[Node3D]=[]
var swifts:Array[Node3D]=[]
var steam:MultiMesh
var grain:=ShaderMaterial.new()
var flags:ShaderMaterial
var vortex:=ShaderMaterial.new()
var hazards:Array[Vector4]=[]

func _ready() -> void:
	rng.seed=77531
	light(preload("res://regions/meadow/day.gdshader"),Vector3(-37,-41,0),Color("ffdaa1"),2.02,Color("9eb9ed"),Color("8bb7df"),.00056)
	sun.light_specular=.81
	sun.light_angular_distance=.82
	sun.directional_shadow_max_distance=273.
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1=.38
	env.fog_sun_scatter=.039
	env.ambient_light_energy=.54
	env.adjustment_contrast=1.11
	env.adjustment_saturation=1.083
	env.tonemap_exposure=.83
	env.glow_intensity=.19
	fill(Vector3(-14,148,0),Color("fff1d9"),.40)
	var layers:=FastNoiseLite.new()
	layers.seed=31
	layers.frequency=.023
	layers.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	layers.fractal_octaves=6
	var img:=layers.get_seamless_image(512,512)
	img.generate_mipmaps()
	var noise:=ImageTexture.create_from_image(img)
	sky_light.set_shader_parameter("field",noise)
	var land:=ShaderMaterial.new()
	land.shader=preload("res://regions/meadow/land.gdshader")
	land.set_shader_parameter("field",noise)
	land.set_shader_parameter("toward_sun",sun.basis.z)
	for id:String in ["downs","weald"]:
		for m:MeshInstance3D in place(id).find_children("*","MeshInstance3D",true,false):
			m.material_override=land
			if id=="weald":m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	place("mill",MILL)
	sails=place("sweeps",MILL+Vector3(0,91,37))
	place("viaduct",Vector3(0,0,RAIL))
	place("granary",SILO,-48.)
	place("winch",CREST,145.)
	wheel=place("pinwheel",CREST+Vector3(0,80,20).rotated(Vector3.UP,deg_to_rad(145.)),145.)
	place("float",CART,133.)
	place("press",PRESS,46.)
	place("garland",GARLAND,65.)
	for entry in SHEDS:place(entry[0],entry[1],entry[2],entry[3])
	trainyard()
	skyline()
	orchard()
	festival()
	current()
	crops()
	animate(0.)

func plant(id:String,x:float,z:float,yaw:float,scale_by:float,buried:=0.) -> void:
	inst(id,Vector3(x,ground.at(x,z)-buried,z),yaw,scale_by)

func level_site(x:float,z:float,y:float,size_m:float,tolerance:float) -> bool:
	for q:Vector2 in [Vector2.LEFT,Vector2.UP,Vector2.RIGHT,Vector2.DOWN,
			Vector2(.76,.76),Vector2(-.76,.76),Vector2(-.76,-.76),Vector2(.76,-.76)]:
		if absf(y-ground.at(x+q.x*size_m,z+q.y*size_m))>tolerance:return false
	return true

func skyline() -> void:
	var first:=get_child_count()
	for a:Vector4 in [
			Vector4(-490,403,-2038,1.72),Vector4(1180,430,-1841,1.16),
			Vector4(-1089,582,-1128,.9),Vector4(1649,482,-297,1.56),
			Vector4(1345,486,713,1.76),Vector4(-118,425,1035,1.12),
			Vector4(-1167,398,643,1.43),Vector4(-1283,463,-372,1.06)]:
		inst("cloud",Vector3(a.x,a.y,a.z),rad_to_deg(atan2(-a.x,-a.z-409.)),a.w)
	for a:Vector4 in [
			Vector4(512,424,-1980,1.41),Vector4(1661,373,-1070,1.07),
			Vector4(1267,403,452,1.63),Vector4(317,359,1493,1.58),
			Vector4(-1163,484,1288,1.74),Vector4(-1854,393,-963,1.26)]:
		inst("wisp",Vector3(a.x,a.y,a.z),rad_to_deg(atan2(-a.x,-a.z-409.)),a.w)
	flush(["cloud","wisp"],1100.)
	var air:=ShaderMaterial.new()
	air.shader=preload("res://regions/meadow/skybank.gdshader")
	air.set_shader_parameter("toward_sun",sun.basis.z)
	for i in range(first,get_child_count()):
		var group:=get_child(i) as MultiMeshInstance3D
		group.material_override=air

func field_edges() -> void:
	for line in [
			["fence",Vector2(58,-89),Vector2(64,-187)],["drystone",Vector2(-65,-153),Vector2(-68,-245)],
			["drystone",Vector2(-194,-462),Vector2(-268,-477)],["drystone",Vector2(-300,-572),Vector2(-125,-589)],
			["fence",Vector2(-402,-613),Vector2(-402,-749)],["fence",Vector2(-302,-690),Vector2(-77,-734)],
			["drystone",Vector2(-253,-848),Vector2(-100,-865)],["fence",Vector2(-22,-849),Vector2(74,-935)],
			["drystone",Vector2(132,-879),Vector2(248,-819)],["fence",Vector2(335,-921),Vector2(295,-991)],
			["fence",Vector2(362,-809),Vector2(386,-743)],["fence",Vector2(159,-182),Vector2(228,-244)],
			["fence",Vector2(228,-244),Vector2(303,-183)],["drystone",Vector2(490,5),Vector2(450,166)],
			["fence",Vector2(363,-19),Vector2(340,71)],["fence",Vector2(311,88),Vector2(230,74)],
			["fence",Vector2(113,196),Vector2(44,161)],["drystone",Vector2(102,17),Vector2(-16,7)]]:
		var a:Vector2=line[1]
		var b:Vector2=line[2]
		var dir:Vector2=b-a
		var stride:=16. if line[0]=="fence" else 14.
		var n:=maxi(1,roundi(dir.length()/stride))
		for i in n:
			var p0:=a.lerp(b,float(i)/n)
			var p1:=a.lerp(b,float(i+1)/n)
			var y0:=ground.at(p0.x,p0.y)
			var y1:=ground.at(p1.x,p1.y)
			var p:Vector2=(p0+p1)*.5
			if absf(y1-y0)>7. or absf(ground.at(p.x,p.y)-(y1+y0)*.5)>1.41:continue
			var yaw:=Basis(Vector3.UP,-dir.angle())
			var slope:=Basis(Vector3.BACK,atan2(y1-y0,dir.length()/n))
			var body:=yaw*slope.scaled_local(Vector3(Vector2(dir.length()/n,y1-y0).length()/stride,1.,1.))
			if line[0] not in props:props[line[0]]=[]
			props[line[0]].append(Transform3D(body,Vector3(p.x,(y0+y1)*.5-.24,p.y)))
	for p:Vector3 in [
			Vector3(-51,43,-248),Vector3(-283,90,-491),Vector3(-128,153,-592),
			Vector3(-354,-110,-693),Vector3(19,134,-805),Vector3(93,-136,-931),
			Vector3(223,68,-182),Vector3(361,107,68),Vector3(257,162,214),Vector3(114,124,62)]:
		plant("farmcart",p.x,p.z,p.y,1.17,.38)
	for p:Vector3 in [Vector3(-277,39,-614),Vector3(-107,83,-633),Vector3(-306,-111,-673)]:
		plant("ladder",p.x,p.z,p.y,1.,.3)

func orchard() -> void:
	for cliff:Vector4 in CUTS:
		var y:=ground.at(cliff.x,cliff.y)
		var base:=maxf(-15.,y-49.*cliff.w)
		inst("chalk",Vector3(cliff.x,base,cliff.y),cliff.z,cliff.w)
		hazards.append(Vector4(cliff.x,base+84.*cliff.w,cliff.y,23.*cliff.w))
	# Lanes of apple trees lean in opposite directions over the shearing shed.
	for site:Vector4 in [
			Vector4(158,-247,-3,.97),Vector4(153,-257,50,1.16),
			Vector4(208,-326,-26,.92),Vector4(229,-309,61,.91),
			Vector4(61,-51,35,1.22),Vector4(-81,-112,34,1.03),
			Vector4(-126,-481,31,1.08),Vector4(-107,-449,31,.96),
			Vector4(-314,-735,8,1.14),Vector4(-317,-712,8,1.23),
			Vector4(468,-573,1,1.42),Vector4(451,-576,1,1.12),
			Vector4(151,67,3,1.11),Vector4(153,58,3,1.15),
			Vector4(325,258,32,1.25),Vector4(339,264,32,1.11)]:
		plant("cypress",site.x,site.y,site.z,site.w,1.2)
	for row in 5:
		for col in 10:
			var x:float=-84.-col*24.-row*4.
			var z:float=-658.+row*23.-11.*cos(col*.34)
			if ground.at(x,z)>route.point(667.).y-15. and row>=3:continue
			if Vector2(x-PRESS.x,z-PRESS.z).length()<52.:continue
			plant("apple",x,z,rng.randf_range(0,358),rng.randf_range(.78,1.29),.7)
	for spec:Vector4 in [
			Vector4(-61,-126,14,-20),Vector4(56,-133,12,-20),Vector4(-61,-257,4,-9),
			Vector4(51,-306,9,-9),Vector4(-386,-696,14,6),Vector4(-111,-720,17,5),
			Vector4(71,-1019,6,7),Vector4(169,-763,9,-4),Vector4(291,-293,16,6),
			Vector4(480,117,10,11),Vector4(202,49,16,-5)]:
		for i in 4:
			var x:=spec.x+spec.z*i
			var z:=spec.y+spec.w*i
			if absf(x)<41.:continue
			plant("cypress",x,z,rng.randf_range(0,358),rng.randf_range(.84,1.47),1.3)
	for edge in [
			[Vector2(-48,-67),Vector2(-44,-272)],[Vector2(44,-89),Vector2(47,-244)],
			[Vector2(-392,-493),Vector2(-103,-395)],[Vector2(-322,-801),Vector2(-94,-875)],
			[Vector2(305,-176),Vector2(512,-66)],[Vector2(218,209),Vector2(397,248)]]:
		var a:Vector2=edge[0]
		var b:Vector2=edge[1]
		var dir:Vector2=b-a
		var n:=maxi(1,ceili(dir.length()/15.))
		for i in n:
			var p:Vector2=a.lerp(b,(i+.5)/float(n))
			if level_site(p.x,p.y,ground.at(p.x,p.y),7.8,2.5):
				plant("hedge",p.x,p.y,-rad_to_deg(dir.angle()),1.04,1.53)
	# Distant woods and shrub margins belong to the plateaux, clear of the rider.
	for i in 790:
		var x:=rng.randf_range(-755,955)
		var z:=rng.randf_range(-1375,523)
		var y:=ground.at(x,z)
		var s:=route.curve.get_closest_offset(Vector3(x,y+22,z))
		if Vector3(x,y+22,z).distance_to(route.point(s))<111. or absf(z-RAIL)<41.:continue
		if absf(x)<168. and z> -355. and z<58.:continue
		if sin(x*.025)+cos(z*.023)<-.1 or not level_site(x,z,y,24.,4.8):continue
		plant("copse",x,z,rng.randf_range(0,360),rng.randf_range(.66,1.26),4.)
	# Sheep pen above the return turn. Vary facing and scale in small family groups.
	for flock:Vector3 in [Vector3(199,13,-227),Vector3(218,12,-195),Vector3(468,8,64),Vector3(260,7,211)]:
		for i in int(flock.y):
			var f:=Vector2.from_angle(i*2.399963)*sqrt(i+1.)*6.
			plant("sheep",flock.x+f.x,flock.z+f.y,33.+rng.randf_range(-90,151),rng.randf_range(.8,1.53),.43)
	place("shepherd",Vector3(213,ground.at(213,-215),-215),-66.,1.86)
	for p:Vector2 in [Vector2(49,-176),Vector2(-51,-208),Vector2(-97,-92),Vector2(-191,-823),
			Vector2(-48,-879),Vector2(24,-854),Vector2(121,-927),Vector2(151,-288),
			Vector2(242,-63),Vector2(397,-9),Vector2(288,92),Vector2(359,213),Vector2(325,231)]:
		plant("hay",p.x,p.y,rng.randf_range(-180,179),rng.randf_range(1.03,1.65),1.3)
	field_edges()
	flush(["hay","copse","hedge","fence","drystone"],176.)

func rolling_stock(id:String,dx:float) -> Node3D:
	var component:=asset(id).instantiate() as Node3D
	train.add_child(component)
	component.position=Vector3(dx,0,0)
	return component

func trainyard() -> void:
	add_child(train)
	rolling_stock("engine",0.)
	for q:float in [-6.,-13.2,-20.4,-27.6,-34.8,-42.,-52.2,-59.7,-67.6]:
		axles.append(rolling_stock("axle",q))
	for j in 4:
		var x:float=-75.-51.*j
		rolling_stock("coach",x)
		for q:float in [-5.75,-13.1,-37.9,-45.25]:
			axles.append(rolling_stock("axle",x+q))
	for axle in axles:axle.position.y=3.25
	var puff:=SphereMesh.new()
	puff.radius=1.
	puff.height=2.
	puff.radial_segments=11
	puff.rings=5
	var chalk:=StandardMaterial3D.new()
	chalk.albedo_color=Color("fff9ef")
	chalk.roughness=1.
	chalk.emission_enabled=true
	chalk.emission=Color(.47,.51,.56)
	puff.material=chalk
	steam=MultiMesh.new()
	steam.transform_format=MultiMesh.TRANSFORM_3D
	steam.mesh=puff
	steam.instance_count=37
	var exhaust:=MultiMeshInstance3D.new()
	exhaust.multimesh=steam
	exhaust.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(exhaust)

func festival() -> void:
	# Silk kites turn about the spar and ride above field, crest and last corner.
	for p:Vector4 in [
			Vector4(126,169,-188,-37),Vector4(91,149,-205,-52),Vector4(257,219,-288,-61),
			Vector4(-344,213,-779,96),Vector4(-273,177,-798,37),
			Vector4(228,168,-782,-137),Vector4(303,243,-584,-169),Vector4(357,302,-558,-151),
			Vector4(416,309,-483,-130),Vector4(536,304,-426,-105),
			Vector4(118,277,-411,79),Vector4(38,264,-332,62),Vector4(325,153,168,134),
			Vector4(386,183,199,152),Vector4(290,161,91,71),Vector4(124,153,35,40)]:
		var k:=place("ray" if kites.size()%2 else "kite",Vector3(p.x,p.y,p.z),p.w,1.11)
		k.set_meta("origin",k.position)
		kites.append(k)
	# Trails share a single mesh. The upper edge is tied to the spar.
	var streamers:=SurfaceTool.new()
	streamers.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in kites.size():
		var k:=kites[i]
		var basis:=k.basis
		for side in [-1.,1.]:
			var tint:=Color("e83e4c") if side>0. else Color("ffd136")
			if i%2:tint=Color("21acce") if side>0. else Color("fb8529")
			for j in 18:
				for q:Vector2 in TRI:
					var t:float=(j+q.x)/18.
					var flutter:=sin(12.*t+i+.42*side)
					var f:=Vector3(side*(3.2+8.*t)+flutter*t*4.+q.y*.94,-8.-18.*t+3.*t*flutter,-t*26.)
					streamers.set_color(tint)
					streamers.set_uv(Vector2(t,i))
					streamers.add_vertex(k.position+basis*f)
	# Folds in multicolour strings of pennants along the eastern slope.
	for pair in [[Vector3(148,122,-530),Vector3(274,194,-575)],
			[Vector3(292,194,-559),Vector3(416,202,-501)],[Vector3(416,202,-501),Vector3(555,219,-535)],
			[Vector3(-144,69,-278),Vector3(-83,66,-238)],[Vector3(45,124,-283),Vector3(113,88,-216)],
			[Vector3(279,85,62),Vector3(346,64,4)],[Vector3(85,89,27),Vector3(156,92,24)]]:
		var a:Vector3=pair[0]
		var b:Vector3=pair[1]
		for point:Vector3 in [a,b]:
			var base_y:=ground.at(point.x,point.z)-2.4
			if point.y<=base_y:continue
			for slice in 6:
				for q:Vector2 in TRI:
					var ang:=TAU*(slice+q.x)/6.
					var tip:=q.y>0.
					var r:float=.46 if tip else 1.26
					var y:float=point.y+3. if tip else base_y
					streamers.set_color(Color("a46833") if slice%2 else Color("83461f"))
					streamers.set_uv(Vector2(0,40))
					streamers.add_vertex(Vector3(point.x+r*cos(ang),y,point.z+r*sin(ang)))
			for cap:Vector3 in [point+Vector3.UP*3.,point+Vector3(-10.,4.,-3.),point+Vector3(-.46,10.,0.)]:
				streamers.set_color(Color("ec3e3b"))
				streamers.set_uv(Vector2(0,40))
				streamers.add_vertex(cap)
		var prev:=a
		for i in 14:
			var t:float=(i+1)/14.
			var tip:=a.lerp(b,t)-Vector3.UP*14.*sin(t*PI)
			for uv:Vector2 in TRI:
				streamers.set_color(Color("f4e2b2"))
				streamers.set_uv(Vector2(0,40))
				streamers.add_vertex(prev.lerp(tip,uv.x)+Vector3.UP*uv.y*.19)
			for point:Vector3 in [prev,tip,(prev+tip)*.5-Vector3(0,7,1.4)]:
				streamers.set_color([Color("d72952"),Color("148cdb"),Color("ffd94a"),Color("21b489")][i%4])
				streamers.set_uv(Vector2(0.,40.))
				streamers.add_vertex(point)
			prev=tip
	var tails:=MeshInstance3D.new()
	tails.mesh=streamers.commit()
	var silk:=ShaderMaterial.new()
	silk.shader=preload("res://regions/meadow/silk.gdshader")
	tails.material_override=silk
	tails.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(tails)
	flags=silk
	for p:Vector3 in [Vector3(-31,99,-90),Vector3(-45,85,-123),Vector3(26,94,-170),
			Vector3(-199,155,-608),Vector3(-246,162,-623),Vector3(195,86,-921),
			Vector3(266,107,-806),Vector3(367,218,-697),Vector3(394,223,-704),
			Vector3(446,270,-619),Vector3(200,239,-392),Vector3(247,256,-386),
			Vector3(334,109,110),Vector3(162,139,137)]:
		var bird:=place("swallow",p,75.,rng.randf_range(1.54,2.86))
		bird.set_meta("origin",p)
		swifts.append(bird)

func current() -> void:
	# Strong threads on either side of the updraft outline its path at a distance.
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for thread in 11:
		var phase:=TAU*thread/11.
		for j in 89:
			for q:Vector2 in TRI:
				var u:float=(j+q.x)/89.
				var s:=1651.+u*433.
				var a:=phase+u*6.6
				var normal:=route.tangent(s)
				var right:=normal.cross(Vector3.UP).normalized()
				var top:=right.cross(normal)
				var radius:=29.+4.*cos(4.*u+phase)
				var outside:Vector3=right*cos(a)+top*sin(a)
				var center:=route.point(s)+outside*radius
				var width:Vector3=normal.cross(outside)
				tool.set_uv(Vector2(u,q.y))
				tool.set_color(Color(.09 if thread%3 else .86,0.,thread*.074,1))
				tool.add_vertex(center+width*(.66*q.y))
	vortex.shader=preload("res://regions/meadow/currents.gdshader")
	var lift:=MeshInstance3D.new()
	lift.mesh=tool.commit()
	lift.material_override=vortex
	lift.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(lift)

func crops() -> void:
	# Plant dense stems down the skim line and broad brush-shaped clusters at
	# field edges. The two densities are always present, with no LOD pop.
	var start:=get_child_count()
	for patch:Vector4 in [
			Vector4(0,-131,53,138),Vector4(-209,-778,113,57),
			Vector4(231,-919,114,70),Vector4(366,163,84,51)]:
		var home:bool=patch.x==0.
		var flowers:bool=patch.x<0.
		var n:=1019 if home else 532
		for i in n:
			var a:=Vector2.from_angle(rng.randf_range(0.,TAU))*sqrt(rng.randf())
			var x:=patch.x+patch.z*a.x
			var z:=patch.y+patch.w*a.y
			var head:="straw"
			if home and absf(x)<26.:head="corn"
			if flowers and i%2==1:head="yellow"
			if i%9==3:head="bloom"
			if not home and not level_site(x,z,ground.at(x,z),4.,2.9):continue
			plant(head,x,z,rng.randf_range(-180.,180.) if not flowers else rng.randf_range(-103.,-45.),rng.randf_range(.88,1.42),.46)
		if home:
			for side in [-1.,1.]:
				for i in 74:
					var z:float=-61.-i*2.41
					var x:float=side*(16.+cos(z*.058)*3.7+rng.randf_range(-2.5,2.5))
					plant("bloom",x,z,z*1.64,rng.randf_range(1.06,1.56),.42)
	for patch:Vector4 in [
			Vector4(-91,-498,67,31),Vector4(-341,-666,55,92),Vector4(85,-997,78,24),
			Vector4(287,-769,44,85),Vector4(265,-176,96,65),Vector4(131,107,67,43),
			Vector4(17,75,71,111),Vector4(350,19,61,66)]:
		for i in 101:
			var a:=Vector2.from_angle(rng.randf_range(0.,TAU))*sqrt(rng.randf())
			var x:=patch.x+patch.z*a.x
			var z:=patch.y+patch.w*a.y
			if level_site(x,z,ground.at(x,z),4.,2.6):
				plant("bloom" if i%3 or patch.y>0. else "straw",x,z,i*38.,rng.randf_range(1.3,2.3),.71)
	flush(["corn","bloom","yellow","straw"],72.)
	grain.shader=preload("res://regions/meadow/ears.gdshader")
	for i in range(start,get_child_count()):
		var patch:=get_child(i) as MultiMeshInstance3D
		patch.material_override=grain

func animate(seconds:float) -> void:
	sails.rotation.z=-seconds*.357
	wheel.rotation.z=seconds*.833
	grain.set_shader_parameter("seconds",seconds)
	vortex.set_shader_parameter("seconds",seconds)
	flags.set_shader_parameter("seconds",seconds)
	var motion:=seconds*30.4
	train.position=Vector3(fposmod(758.+motion,1710.)-710.,170.,RAIL)
	for a in axles:a.rotation.z=-motion/3.25
	for i in steam.instance_count:
		var age:float=fposmod(i*.111+seconds,4.107)
		var u:=age/4.107
		var center:Vector3=train.position+Vector3(-10.-21.*age,21.9+13.*sqrt(age)+age*8.+sin(i*3.1)*2.4*u,8.*u+sin(i*1.86)*1.8*u)
		var radius:=maxf(.08,(1.69+u*11.)*(1.-smoothstep(.68,1.,u)))
		var shape:=Vector3(1.21,.85+cos(i*2.3)*.18,1.)*radius
		steam.set_instance_transform(i,Transform3D(Basis.from_scale(shape),center))
	for i in kites.size():
		var k:=kites[i]
		var p:Vector3=k.get_meta("origin")
		k.position=p+Vector3(2.8*sin(seconds*.59+i),2.6*cos(seconds*.83+i),0.)
		k.rotation.z=.12*sin(seconds*.9+i)
		k.rotation.x=-.11+.086*cos(seconds*.53+i)
	for i in swifts.size():
		var bird:=swifts[i]
		var t:=float(i)+seconds*(.45+.08*(i%3))
		var p:Vector3=bird.get_meta("origin")
		bird.position=p+Vector3(27.*sin(t),4.1*sin(t*2.),17.*cos(t))
		bird.rotation=Vector3(.13*sin(t*2.),t+PI*.5,-.23+.31*sin(t))

func bridge_hit(p:Vector3) -> bool:
	var x:=absf(p.x)
	var z:=absf(p.z-RAIL)
	if z>26.3 or x>632. or p.y>=180.:return false
	for pillar in [135.,300.,465.,614.]:
		var w:float=19. if p.y<76. else 13.8
		if absf(x-pillar)<w and z<w+6.:return true
	if p.y>=171.:return false
	if x<10. and p.y>121. and z<19.:return true
	if absf(x-107.)<5. and absf(z-19.)<5. and p.y>97.:return true
	if z>15.5:return false
	if x<123.:return p.y>130.-61.*(1.-sqrt(1.-pow(x/132.,2.)))/.637
	for span:Vector2 in [Vector2(217.5,72.5),Vector2(382.5,72.5),Vector2(539.5,64.5)]:
		var u:float=absf(x-span.x)/span.y
		if u<=1.:return p.y>94.+36.*sqrt(1.-u*u)
	return p.y>97.

func blocked(p:Vector3) -> bool:
	if p.y<=ground.at(p.x,p.z)+1.4 or bridge_hit(p):return true
	var delta:=p-MILL
	if delta.y<128. and Vector2(delta.x,delta.z).length_squared()<31.*31.:return true
	var q:=(p-SILO).rotated(Vector3.UP,deg_to_rad(48.)).abs()
	if q.z<36. and q.x<119. and (q.x>53. and q.y<149. or q.z<16. and q.y>=110. and q.y<=134.):return true
	var base:=(p-CREST).rotated(Vector3.UP,deg_to_rad(-145.))
	if absf(base.z)<21. and absf(base.x)<24. and base.y<89.:return true
	var wagon:=(p-CART).rotated(Vector3.UP,deg_to_rad(-133.)).abs()
	if wagon.x<40. and wagon.z<22. and wagon.y<74.:return true
	var apple:=(p-PRESS).rotated(Vector3.UP,deg_to_rad(-46.)).abs()
	if apple.x<45. and apple.z<31. and apple.y<97.:return true
	var petals:=(p-GARLAND).rotated(Vector3.UP,deg_to_rad(-65.))
	if absf(petals.z)<14. and absf(petals.x)<84. and petals.y<152.:
		if absf(petals.x)>52. or petals.y>114.-.0052*petals.x*petals.x:return true
	for entry in SHEDS:
		var local:Vector3=(p-entry[1]).rotated(Vector3.UP,deg_to_rad(-entry[2])).abs()/entry[3]
		if entry[0]=="cote":
			if local.x<14. and local.z<11. and local.y<31.:return true
		elif local.x<26. and local.z<18. and local.y<43.:return true
	for v:Vector4 in hazards:
		if p.y<v.y and Vector2(p.x-v.x,p.z-v.z).length_squared()<v.w*v.w:return true
	return false
