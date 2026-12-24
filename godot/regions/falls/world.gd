extends "res://regions/realm.gd"

const DOOR := Vector3(4,0,-649)
const GODDESS := Vector3(-187,177,-401)
const MARINA := Vector3(-216,0,-1186)
const CISTERN := Vector3(-126,0,33)
const QUAD := [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]
const LEDGES := [
	[110,-113,87,-252,223,-53,2],
	[101,-295,81,-477,245,-49,-7],
	[-126,-356,-115,-473,120,56,13],
	[-215,-301,-122,-282,89,-5,52],
	[-131,-724,-105,-793,141,35,-20],
	[150,-872,107,-1023,158,-42,14],
	[58,-1233,-67,-1211,148,13,58],
	[-437,-1063,-468,-909,163,55,9],
	[-237,-963,-227,-853,114,-45,6],
	[-467,-731,-563,-707,192,10,58],
	[-692,-492,-716,-331,174,39,11],
	[-502,-330,-475,-252,108,-49,13],
	[-314,-247,-222,-250,91,0,44],
	[-428,121,-415,219,184,61,5],
	[-295,441,-102,409,200,15,-51],
	[137,284,166,114,253,-51,-3],
]
var ground := preload("res://regions/relief.gd").new("res://art/falls/canyon.bin")
var rng := RandomNumberGenerator.new()
var field:ImageTexture
var jugs := Transform3D.IDENTITY
var palace := Transform3D.IDENTITY
var spray:=SurfaceTool.new()
var cataracts:=SurfaceTool.new()
var terraces:Array[Vector4]=[]
var flock:Array[Node3D]=[]
var nests:Array[Vector3]=[]
var skiffs:Array[Node3D]=[]

func _ready() -> void:
	rng.seed=9837
	light(preload("res://regions/falls/noon.gdshader"),Vector3(-46,40,0),Color("ffdda7"),2.54,Color("8bbcf7"),Color("abdcff"),.00088)
	env.ambient_light_energy=.53
	env.tonemap_exposure=.581
	env.adjustment_saturation=1.17
	env.adjustment_contrast=1.092
	env.fog_sun_scatter=.053
	env.glow_intensity=.28
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_max_distance=239.
	sun.directional_shadow_split_1=.35
	sun.light_angular_distance=.73
	fill(Vector3(-21,-139,0),Color("f8e7bf"),.83)
	fill(Vector3(34,177,0),Color("89ecfa"),.38)
	var n:=FastNoiseLite.new()
	n.seed=490
	n.frequency=.024
	n.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	n.fractal_octaves=5
	var img:=n.get_seamless_image(512,512)
	img.generate_mipmaps()
	field=ImageTexture.create_from_image(img)
	sky_light.set_shader_parameter("spray",field)
	lake(preload("res://regions/falls/rapids.gdshader"),0.,false)
	water.set_shader_parameter("spray",field)
	var bed:=Image.create_from_data(ground.width,ground.depth,false,Image.FORMAT_RF,ground.h.to_byte_array())
	water.set_shader_parameter("bed",ImageTexture.create_from_image(bed))
	water.set_shader_parameter("corner",ground.origin-Vector2.ONE*ground.step*.5)
	water.set_shader_parameter("extent",Vector2(ground.width,ground.depth)*ground.step)
	var sed:=ShaderMaterial.new()
	sed.shader=preload("res://regions/falls/sediment.gdshader")
	sed.set_shader_parameter("spray",field)
	for stone:String in ["canyon","rim"]:
		for tile in place(stone).find_children("*","MeshInstance3D",true,false):tile.material_override=sed
	place("launch")
	place("swallow",GODDESS,10.)
	place("marina",MARINA,4.)
	place("ruin",Vector3(0,0,-269))
	place("grotto",DOOR)
	for d in [-82,0,82]:
		var beacon:=OmniLight3D.new()
		beacon.position=DOOR+Vector3(5,43,d)
		beacon.light_color=Color("ffb044") if d else Color("31dffe")
		beacon.light_energy=4.5
		beacon.omni_range=63.
		beacon.omni_attenuation=1.2
		add_child(beacon)
	var gate:=route.point(2230.)
	jugs=Transform3D(Basis(Vector3.UP,deg_to_rad(69.)),Vector3(gate.x,0,gate.z))
	place("amphorae").transform=jugs
	palace=Transform3D(Basis(Vector3.UP,deg_to_rad(-79.)),CISTERN)
	place("cistern").transform=palace
	waterworks()
	promenade()
	gardens()
	flush(["olive","cypress","vine","shard","shrub","tern"],357.)

func surface(s:SurfaceTool,shader:Shader) -> void:
	var m:=MeshInstance3D.new()
	m.mesh=s.commit()
	var mat:=ShaderMaterial.new()
	mat.shader=shader
	mat.set_shader_parameter("spray",field)
	m.material_override=mat
	m.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	m.layers=2
	add_child(m)

func sheet(a:Vector3,b:Vector3,drop:Vector3,swirling:=false) -> void:
	var span:=a.distance_to(b)
	var scale:=clampf(span/42.,.28,5.2)
	var seed:=rng.randf()*12.
	var strips:=maxi(3,ceili(span/4.5))
	var tangent:=drop*Vector3(1,0,1)
	for k in strips:
		for j in 19:
			for uv:Vector2 in QUAD:
				var u:float=(k+uv.x)/strips
				var v:float=(j+uv.y)/19.
				var lobe:=sin(u*span*.43+seed)+.53*cos(u*span*1.31-seed)
				var p:Vector3=a.lerp(b,u)
				p+=tangent*(pow(v,.40) if swirling else pow(v,.65))*(1.+lobe*.064)
				p.y+=drop.y*v*v+minf(1.,span*.03)*lobe*v
				p+=(b-a).normalized()*sin(v*1.2)*lobe*minf(2.3,span*.038)
				cataracts.set_uv(Vector2(u,v))
				cataracts.set_uv2(Vector2(scale,seed))
				cataracts.add_vertex(p)
	for i in range(9+ceili(span*.28)):
		var p:=a.lerp(b,rng.randf())+drop
		p.y=maxf(1.1,p.y)+rng.randf_range(1.,14.)
		p+=Vector3(rng.randf_range(-8.,8.),0,rng.randf_range(-8.,8.))
		var size:=rng.randf_range(11.,32.)*(.6 if span<25. else 1.)
		puff(p,size)

func puff(p:Vector3,size:float) -> void:
	var seed:=rng.randf_range(-80,80)
	for uv:Vector2 in QUAD:
		spray.set_uv(uv)
		spray.set_uv2(Vector2(seed,size))
		spray.add_vertex(p)

func jet(a:Vector3,velocity:Vector3) -> void:
	var duration:float=(velocity.y+sqrt(velocity.y*velocity.y+44.*a.y))/22.
	for j in 26:
		for k in 10:
			for uv:Vector2 in QUAD:
				var u:float=(k+uv.x)/10.
				var v:float=(j+uv.y)/26.
				var t:=duration*v
				var p:Vector3=a+velocity*t-Vector3.UP*11.*t*t
				var theta:=u*TAU
				var rot:=Basis(Vector3.RIGHT,atan2(22.*t-velocity.y,velocity.z))
				p+=rot*Vector3(cos(theta),sin(theta),0)*(1.99+3.7*v)
				cataracts.set_uv(Vector2(u,v))
				cataracts.set_uv2(Vector2(.62,5.))
				cataracts.add_vertex(palace*p)
	for j in 13:
		puff(palace*Vector3(a.x,6.,a.z+duration*velocity.z),rng.randf_range(8.,16.))

func waterworks() -> void:
	cataracts.begin(Mesh.PRIMITIVE_TRIANGLES)
	spray.begin(Mesh.PRIMITIVE_TRIANGLES)
	for shelf:Array in LEDGES:
		sheet(Vector3(shelf[0],shelf[4],shelf[1]),Vector3(shelf[2],shelf[4],shelf[3]),Vector3(shelf[5],-shelf[4]-3.,shelf[6]))
	# A narrow open channel left of the hidden vaulted passage. Seven lit
	# openings are visible from the main river through a translucent curtain.
	sheet(Vector3(-17,211,-547),Vector3(-17,211,-751),Vector3(-12,-215,1))
	sheet(Vector3(-19,212,-548),Vector3(-9,212,-548),Vector3(-4,-215,18))
	sheet(Vector3(19,208,-548),Vector3(63,208,-548),Vector3(2,-212,32))
	sheet(Vector3(-13,210,-751),Vector3(24,210,-751),Vector3(-4,-213,-32))
	for side:float in [-1.,1.]:
		var lip:float=-64. if side<0. else -78.
		var channel:=MeshInstance3D.new()
		var floor_mesh:=PlaneMesh.new()
		floor_mesh.size=Vector2(12.,194.-lip)
		channel.mesh=floor_mesh
		channel.position=Vector3(side*41.,226.,(lip+194.)*.5)
		channel.material_override=water
		add_child(channel)
		sheet(Vector3(side*41.-6.,226,lip),Vector3(side*41.+6.,226,lip),Vector3(side*9.,-229,-46))
		var l:=jugs*Vector3(62.*side,256,34)
		var v:=jugs.basis.x*5.9
		sheet(l-v,l+v,jugs.basis*Vector3(-side*7.,-261.,32),true)
		jet(Vector3(side*31.,102.,65.),Vector3(0,18,32))
	for i in 42:
		puff(Vector3(rng.randf_range(-133.,107.),rng.randf_range(4.,39.),rng.randf_range(-426.,-228.)),rng.randf_range(14.,44.))
	surface(cataracts,preload("res://regions/falls/curtain.gdshader"))
	surface(spray,preload("res://regions/falls/mist.gdshader"))
	var bow:=SurfaceTool.new()
	bow.begin(Mesh.PRIMITIVE_TRIANGLES)
	for k in 42:
		for uv:Vector2 in QUAD:
			var t:float=(k+uv.x)/42.
			var a:float=lerpf(.14,3.,t)
			var radius:float=181.+uv.y*16.
			bow.set_uv(Vector2(t,uv.y))
			bow.add_vertex(Vector3(-38.+radius*cos(a),-63.+radius*sin(a),-425.+32.*t))
	surface(bow,preload("res://regions/falls/prism.gdshader"))

func house(id:String,x:float,z:float,angle:float,scale_by:=1.) -> void:
	var base:=ground.at(x,z)-.65
	if id=="jetty": base=0.
	var radius:float={"villa":32.,"belfry":20.,"jetty":15.,"well":7.5,"belvedere":12.}[id]
	var h:float={"villa":56.,"belfry":86.,"jetty":22.,"well":66.,"belvedere":28.}[id]
	inst(id,Vector3(x,base,z),angle,scale_by)
	terraces.append(Vector4(x,z,base+h*scale_by,radius*scale_by))

func promenade() -> void:
	house("villa",184,-201,-57.)
	house("belfry",170,-367,-46.,1.01)
	house("villa",152,-571,-25.,1.08)
	house("well",172,-774,-59.,1.28)
	house("villa",-249,-308,79.,1.1)
	house("belfry",-154,-704,68.,.93)
	house("villa",-207,-915,37.,.91)
	house("villa",33,-1312,-8.,1.02)
	house("belfry",-153,-1245,-18.,.91)
	house("villa",-361,-1150,62.,.83)
	house("well",-456,-876,83.,1.04)
	house("villa",-483,-861,63.,.81)
	house("well",-342,-980,-119.,.97)
	house("belfry",-543,-940,105.,1.05)
	house("well",-671,-800,66.,1.15)
	house("villa",-759,-347,116.,.84)
	house("belfry",-741,-125,93.,1.25)
	house("villa",-478,-28,138.,.83)
	house("villa",-430,203,127.,1.11)
	house("belfry",-397,264,128.,.97)
	house("well",-182,217,-80.,1.03)
	house("belvedere",141,310,-141.,1.53)
	house("belfry",-239,506,183.,1.14)
	house("villa",107,403,-138.,1.06)
	for v in [Vector4(211,-118,-54,1.13),Vector4(166,-286,-38,1.16),Vector4(225,-411,-34,1.27),
			Vector4(-213,-438,14,1.03),Vector4(-133,-532,65,.92),Vector4(-281,-1285,5,1.23),
			Vector4(-456,-760,41,1.02),Vector4(-440,-307,28,1.28),Vector4(-437,284,197,.93)]:
		if ground.at(v.x,v.y)>32.: house("well",v.x,v.y,v.z,v.w)
	for v in [Vector4(113,-151,-54,.97),Vector4(117,-243,-33,.9),Vector4(131,-454,-66,.81),
			Vector4(-103,-170,53,.93),Vector4(-131,-493,63,.88),Vector4(-174,-781,16,.89),
			Vector4(-150,-997,145,1.14),Vector4(99,-963,-129,1.31),Vector4(-275,-1225,47,.91),
			Vector4(-520,-837,112,1.32),Vector4(-445,-307,199,.87),Vector4(-760,-264,8,1.14),
			Vector4(-584,-13,91,1.25),Vector4(-422,151,125,.81),Vector4(-168,204,180,.86)]:
		if ground.at(v.x,v.y)>29.: house("belvedere",v.x,v.y,v.z,v.w)
	for v in [Vector4(-74,-495,76,.71),Vector4(63,-1022,-103,1.25),Vector4(-276,-1040,161,.96),
			Vector4(-406,-1134,57,1.14),Vector4(-321,-926,232,.81),Vector4(-404,-740,118,1.17),
			Vector4(-679,-278,117,1.04),Vector4(-634,-193,85,1.06),Vector4(-343,5,84,.92),
			Vector4(-218,60,97,1.1),Vector4(-147,335,-174,.78)]:
		if ground.at(v.x,v.y)<0.:house("jetty",v.x,v.y,v.z,v.w)
	for v in [Vector4(22,-500,-12,1.03),Vector4(-91,-844,136,1.12),
			Vector4(-53,-959,93,.91),Vector4(48,-931,-35,.92),Vector4(-125,-1074,-63,1.08),
			Vector4(-235,-1092,-72,.93),Vector4(-398,-998,57,1.),Vector4(-338,-858,-13,.78),
			Vector4(-546,-308,34,.83),Vector4(-572,-171,100,.91),Vector4(-330,-130,43,.92),
			Vector4(-328,20,-74,.85),Vector4(-245,148,-93,1.02)]:
		var clear:=true
		for bow:float in [-15.,-6.,6.,15.]:
			var p:=Vector3(v.x,0,v.y)+Vector3(0,0,bow*v.w).rotated(Vector3.UP,deg_to_rad(v.z))
			if ground.at(p.x,p.z)>0. or p.distance_to(route.point(route.curve.get_closest_offset(p)))<36.:clear=false
		if clear:
			skiffs.append(place("felucca",Vector3(v.x,0,v.y),v.z,v.w))
			terraces.append(Vector4(v.x,v.y,24.*v.w,4.*v.w))
	for kite:Vector3 in [Vector3(-75,236,-257),Vector3(111,183,-409),Vector3(-37,128,-467),
			Vector3(-144,111,-961),Vector3(-279,155,-861),Vector3(-517,282,-569),
			Vector3(-523,166,-327),Vector3(-242,136,138),Vector3(-108,314,279)]:
		for i in 5:
			var p:=kite+Vector3(rng.randf_range(-18,18),rng.randf_range(-10,15),rng.randf_range(-26,25))
			nests.append(p)
			flock.append(place("tern",p,rng.randf_range(0,360.),rng.randf_range(.79,1.76)))

func gardens() -> void:
	for i in 10600:
		var x:=rng.randf_range(-847.,399.)
		var z:=rng.randf_range(-1360.,477.)
		var y:=ground.at(x,z)
		if y<1.1:continue
		var high:=0.
		var facing:=0.
		for a:float in [0.,90.,180.,270.]:
			var diff:=y-ground.at(x+sin(deg_to_rad(a))*6.,z+cos(deg_to_rad(a))*6.)
			if diff>high:
				high=diff
				facing=a
		var size:=rng.randf_range(.56,1.46)
		var yaw:=rng.randf()*360.
		var pos:=Vector3(x,y-.77,z)
		if high>17.:
			if rng.randf()<.19:
				inst("vine",pos+Vector3(0,1.,1.5).rotated(Vector3.UP,deg_to_rad(facing)),facing,size)
			continue
		if high>3.5:continue
		var density:=sin(x*.067)+sin(z*.024)+cos(x*.014-z*.041)
		if density<-.4:continue
		var plant:="shrub"
		if i%4==0:plant="cypress"
		elif i%6==0:plant="olive"
		elif i%13==0:plant="shard"
		if plant!="shrub":
			var peak:=pos+Vector3.UP*14.
			if peak.distance_to(route.point(route.curve.get_closest_offset(peak)))<51.: continue
		inst(plant,pos,yaw,size)
	for loc in [Vector4(-94,-380,56,1.48),Vector4(80,-450,-36,1.23),Vector4(70,-855,-81,1.29),
			Vector4(111,-992,-145,2.26),Vector4(-88,-1195,82,1.74),Vector4(-287,-953,-21,1.91),
			Vector4(-448,-863,-57,1.87),Vector4(-529,-455,36,1.32),Vector4(-490,-262,26,1.17),
			Vector4(-394,-85,151,1.65),Vector4(-209,174,-55,2.45),Vector4(-73,358,-133,1.84)]:
		inst("shard",Vector3(loc.x,maxf(-3.,ground.at(loc.x,loc.y)-4.),loc.y),loc.z,loc.w)
	for i in 167:
		var x:=rng.randf_range(-796,439)
		var z:=rng.randf_range(-1219,465)
		inst("tern",Vector3(x,maxf(238.,ground.at(x,z)+49.)+rng.randf_range(-15.,121.),z),x+z,rng.randf_range(.78,1.65))

func blocked(p:Vector3) -> bool:
	if p.y<ground.at(p.x,p.z)+1.4:return true
	var x:=absf(p.x)
	if x>29. and x<53. and p.z> -75. and p.z<194. and p.y>195. and p.y<231.: return true
	if x>=29. and x<=65. and p.y>225. and p.y<283. and absf(p.z+38.)<9.:return true
	if absf(p.z+269.)<12. and x<219.:
		if x>56. and ((p.y>129. and p.y<182.) or (p.y>223. and p.y<271.)):return true
		for a in [-204.25,-150.25,-96.25,100.25,157.25,214.25]:
			if absf(p.x-a)<9. and p.y<251.:return true
	var statue:=(p-GODDESS).rotated(Vector3.UP,deg_to_rad(-10.)).abs()
	if statue.z<48. and statue.x<83. and statue.y<204.:return true
	var pier:=(p-MARINA).rotated(Vector3.UP,deg_to_rad(-4.))
	if absf(pier.x)<60. and absf(pier.z)<21. and p.y<42.:return true
	var vault:=p-DOOR
	if absf(vault.z)<107. and vault.x> -25. and vault.x<92. and p.y<210.:
		if absf(vault.x)>18.7 or p.y>65.:return true
	var urn:=(jugs.affine_inverse()*p).abs()
	if urn.x<110. and urn.z<30. and urn.y<334.:
		if urn.x>47. or urn.y<126. or urn.y>290.:return true
	var pool:=palace.affine_inverse()*p
	var r:=Vector2(pool.x,pool.z+7.).length()
	if r<64. and p.y<248.:
		if p.y<52. or (r<51. and p.y<97.) or (r<40. and p.y<167.) or r<21.:return true
		if Vector2(absf(pool.x)-54.,pool.z+10.8).length()<14. and p.y<151.:return true
	for v:Vector4 in terraces:
		if p.y<v.z and Vector2(v.x-p.x,v.y-p.z).length_squared()<v.w*v.w:return true
	return false

func animate(seconds:float) -> void:
	for i in flock.size():
		var bird:=flock[i]
		var t:=seconds*.51+i*1.21
		bird.position=nests[i]+Vector3(cos(t)*23.,sin(2.*t+float(i)) * 7.,sin(t)*16.)
		bird.rotation=Vector3(.13*sin(3.*t),PI-t,.3+.19*cos(t*2.))
	for i in skiffs.size():
		skiffs[i].position.y=.17*sin(seconds*1.86+i)
		skiffs[i].rotation.z=.035*sin(seconds*1.21+i*3.)
