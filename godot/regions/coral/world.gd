extends "res://regions/realm.gd"

const Coast = preload("res://regions/coral/coast.gd")
const MARKET := Vector3(238,0,286)
const CROWN := Vector3(478,0,-45)
const BOATS := [
	Vector4(41,0,-132,-33),Vector4(-48,0,-225,31),Vector4(64,0,-315,131),
	Vector4(-181,0,-650,-66),Vector4(-272,0,-958,74),Vector4(142,0,-955,-45),
	Vector4(591,0,-642,87),Vector4(499,0,-526,-65),Vector4(464,0,-536,43),
	Vector4(402,0,112,79),Vector4(290,0,206,-28),Vector4(218,0,132,-73),
	Vector4(184,0,151,107),Vector4(39,0,190,21),Vector4(-43,0,96,-51)]
# A separate, closed migration path. The rays overtake on the open sea and
# leave the rider behind as the two flight lines divide at the stone window.
const GLIDE := [
	Vector3(103,87,-130),Vector3(156,191,-413),Vector3(113,162,-554),Vector3(-92,136,-682),
	Vector3(-263,103,-725),Vector3(-235,60,-972),Vector3(-71,43,-1024),Vector3(119,95,-971),
	Vector3(311,111,-908),Vector3(415,173,-869),Vector3(610,215,-802),Vector3(624,181,-653),
	Vector3(444,125,-550),Vector3(330,108,-419),Vector3(426,133,-233),Vector3(514,124,-85),
	Vector3(423,98,145),Vector3(254,78,249),Vector3(73,59,235),Vector3(-30,99,102)]
var elapsed := 0.
var rays:Array[Node3D]=[]
var flights:Array[ShaderMaterial]=[]
var vessels:Array[Node3D]=[]
var falls := ShaderMaterial.new()
var solids:Array[Vector4]=[]
var spans:Array[Transform3D]=[]

func _ready() -> void:
	light(preload("res://regions/coral/sky.gdshader"),Vector3(-38,-43,0),Color("ffe2b6"),1.49,Color("9abfee"),Color("7cbbec"),.00056)
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.light_angular_distance=.54
	env.tonemap_exposure=.76
	env.ambient_light_energy=.51
	env.adjustment_saturation=1.19
	env.adjustment_contrast=1.12
	env.fog_sun_scatter=.057
	env.glow_intensity=.21
	fill(Vector3(-19.,156.,0.),Color("8ce6ff"),.25)
	var tides:=load("res://art/coral/tides.png") as Texture2D
	sky_light.set_shader_parameter("tides",tides)
	# On phones the painted seabed and glancing sky replace a second scene draw.
	var full:bool=not handheld and "--phone" not in OS.get_cmdline_user_args() and not get_parent().get("phone")
	lake(preload("res://regions/coral/lagoon.gdshader"),0.,full)
	water.set_shader_parameter("mirrored",full)
	water.set_shader_parameter("tides",tides)
	falls.shader=preload("res://regions/coral/veil.gdshader")
	falls.set_shader_parameter("tides",tides)
	var stone:=ShaderMaterial.new()
	stone.shader=preload("res://regions/coral/limestone.gdshader")
	stone.set_shader_parameter("tides",tides)
	for i in 7:
		var land:=place("coast" if i==0 else "coast-%d"%i)
		for island:MeshInstance3D in land.find_children("*","MeshInstance3D",true,false):
			island.material_override=stone
			if i==6:island.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	place("nautilus",Vector3(0,0,-86))
	place("palace",Vector3(0,0,-410))
	place("window",Vector3(5,0,-996),-90.)
	royal_walk()
	outer_reef()
	port()
	waterfalls()
	for boat in BOATS:
		var boat_node:=place("skiff",Vector3(boat.x,0,boat.z),boat.w)
		vessels.append(boat_node)
		solids.append(Vector4(boat.x,boat.z,3.15,7.8))
	for i in 2:
		var ray:=place("ray",GLIDE.front(),0.,1.21 if not i else .68)
		var silk:=ShaderMaterial.new()
		silk.shader=preload("res://regions/coral/ray.gdshader")
		for fin:MeshInstance3D in ray.find_children("*","MeshInstance3D",true,false):
			fin.material_override=silk
			fin.extra_cull_margin=12.
		rays.append(ray)
		flights.append(silk)
	flush(["garden","antler","pearl_post","jewel","fans"],380. if not full else 490.,9)
	for node in get_children():
		if node is MultiMeshInstance3D:
			var id:String=node.multimesh.mesh.resource_path.get_file().get_slice(".",0)
			if id in ["shelf","spires","window"]:node.material_override=stone
			if not full:
				node.lod_bias=.56
				if id in ["shelf","rotunda","beacon"]:
					node.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			# Keep all landmark silhouettes. Cull small, grouped shell details
			# once individual objects occupy less than a few pixels.
			if id in ["garden","pearl_post","jewel","fans"]:
				node.visibility_range_end=713. if full else 506.
				node.visibility_range_end_margin=48.
	if not full:
		for model:MeshInstance3D in find_children("*","MeshInstance3D",true,false):
			if not model.mesh or not model.mesh.resource_path.contains(".glb"):continue
			if model.mesh.resource_path.contains("skiff.glb"):
				model.visibility_range_end=470.
				model.visibility_range_end_margin=36.
				model.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			if model.mesh.resource_path.contains("palace.glb"):
				model.visibility_range_end=970.
			model.lod_bias=.58
	animate(0.)

# The island crown, side rotundas and branching colonies have matching
# sockets in the Blender model, including on tilted sections of the ridge.
func stack(x:float,z:float,size:float,angle:float,houses:=0) -> void:
	var center:=Vector3(x,0,z)
	var frame:=Basis(Vector3.UP,deg_to_rad(angle))
	inst("spires",center,angle,size)
	solids.append(Vector4(x,z,26.*size,59.*size))
	if houses>0:
		var crown:=center+frame*Vector3(-6,109.85,-7)*size
		inst("beacon" if houses==3 else "rotunda",crown,angle,size*(.56 if houses==3 else .96))
	if houses==2:
		inst("rotunda",center+frame*Vector3(15,69.8,-4)*size,angle+15.,size*.74)
		inst("antler",center+frame*Vector3(-20,54.8,10)*size,angle+19.,size*.81)

func cluster(x:float,z:float,yaw:float,size:float,tree:=0.) -> void:
	var p:=Vector3(x,0,z)
	var frame:=Basis(Vector3.UP,deg_to_rad(yaw))
	inst("shelf",p,yaw,size)
	inst("garden",p+frame*Vector3(-3,5.6,3)*size,yaw,size*1.37)
	if tree>0.:
		inst("antler",p+frame*Vector3(3,5.,-3)*size,yaw+13.,tree)
		inst("garden",p+frame*Vector3(5,2.7,9)*size,yaw-28.,size*.85)
	solids.append(Vector4(x,z,13.*size,6.1*size))

func aqueduct(center:Vector3,angle:float,size:float) -> void:
	var bridge:=place("bridge",center,angle,size)
	spans.append(bridge.transform.affine_inverse())
	for side in [-1.,1.]:
		inst("rotunda",bridge.transform*Vector3(92.*side,36.8,0),angle,1.04*size)

func royal_walk() -> void:
	# Near field silhouettes frame the first pearl without crossing the centre.
	cluster(-42,-26,17,1.17,1.67)
	cluster(47,-34,-18,1.14,1.28)
	inst("fans",Vector3(42,5,-26),-34.,1.32)
	inst("fans",Vector3(-38,4,-26),29.,1.08)
	inst("fans",Vector3(65,9,-102),-46.,1.38)
	inst("fans",Vector3(-50,6,-129),34.,.94)
	inst("fans",Vector3(-83,32.5,-174),26.,1.55)
	cluster(62,-56,-43,1.1)
	cluster(-66,-70,54,1.52,1.24)
	cluster(61,-105,-37,1.36,1.29)
	cluster(-52,-133,43,1.06,.96)
	cluster(65,-161,-11,.93)
	stack(-102,-119,.94,12,2)
	stack(124,-151,.85,-38,1)
	stack(-131,-303,1.17,36,2)
	stack(193,-320,1.25,-35,2)
	aqueduct(Vector3(102,0,-220),95.,.96)
	aqueduct(Vector3(-111,15,-228),-86.,.94)
	for loc:Vector3 in [Vector3(140,45.9,-107),Vector3(-149,83.9,-134),Vector3(-90,32.9,-173),Vector3(98,25.9,-277),Vector3(-144,68.9,-246)]:
		inst("rotunda",loc,17.,1.18)
	for side in [-1.,1.]:
		inst("pearl_post",Vector3(side*35.,-1,-71),side*33.,1.31)
		for j in 4:
			inst("pearl_post",Vector3(side*43.,-1,-245.-33.*j),side*-15.,.91+.124*j)
		inst("jewel",Vector3(side*28.,.0,-387),side*-29.,1.17)
		inst("jewel",Vector3(side*27.,.0,-242),side*-25.,.96)
		cluster(side*57.,-306,side*-29.,.88,1.05)
		cluster(side*55.,-505,side*-48.,.95,1.07)
	stack(-124,-552,.74,149,1)
	stack(81,-643,1.23,178,2)
	inst("beacon",Vector3(-232,90.9,-603),115.,.77)

func outer_reef() -> void:
	# Climb past the rear cascade, bank into the tide channel and dive
	# between the fossil ribs before the thermal carries us over the city.
	stack(-353,-746,1.19,92,3)
	stack(-354,-923,.93,109)
	stack(-209,-860,.58,-37)
	stack(-48,-875,1.26,-116,2)
	stack(-65,-1138,1.08,25,1)
	cluster(-114,-754,132,1.47,2.82)
	inst("fans",Vector3(-107,8,-748),149.,1.29)
	inst("fans",Vector3(-314,4,-925),87.,1.82)
	inst("fans",Vector3(57,5,-949),-111.,1.18)
	cluster(-225,-672,152,1.86,2.49)
	cluster(-301,-921,97,1.91,1.96)
	cluster(-184,-922,-38,1.2,1.6)
	cluster(-143,-1047,40,.86)
	cluster(-72,-954,-81,1.19,1.59)
	cluster(-45,-1041,-37,1.31,1.67)
	cluster(52,-1049,46,1.12,.95)
	cluster(64,-946,-53,.97,1.46)
	cluster(177,-920,-124,1.34,1.53)
	inst("rotunda",Vector3(5,70,-996),-90.,.84)
	for side in [-1.,1.]:
		inst("jewel",Vector3(-18,0,-996+side*32),-90.,1.12)
	stack(234,-1090,1.28,29,2)
	stack(365,-1044,1.72,84,2)
	stack(258,-812,1.12,157,2)
	stack(446,-973,.86,13)
	stack(628,-970,1.35,-19,1)
	stack(766,-817,1.56,-82,2)
	stack(631,-717,.63,6,1)
	inst("beacon",Vector3(461,72.95,-761),-64.,1.42)
	solids.append(Vector4(461,-761,18.,166.))
	inst("beacon",Vector3(550,167.9,-1106),21.,1.34)
	aqueduct(Vector3(588,0,-896),-19.,1.54)
	aqueduct(Vector3(324,0,-739),22.,1.22)
	for loc:Vector3 in [Vector3(299,82.9,-767),Vector3(412,117.9,-1050),Vector3(616,97.9,-1032),Vector3(121,75.9,-668)]:
		inst("rotunda",loc,134.,1.84)

func port() -> void:
	stack(728,-629,1.1,-79,2)
	stack(571,-485,.72,148,3)
	stack(386,-644,.89,116,1)
	stack(264,-459,.92,100,2)
	stack(437,-430,.83,167)
	cluster(669,-535,17,1.9,2.14)
	cluster(512,-624,-86,1.44,1.5)
	cluster(433,-515,69,1.04,.85)
	cluster(352,-589,11,.97,1.22)
	cluster(306,-480,42,1.17,1.52)
	cluster(421,-363,107,1.05,2.)
	inst("fans",Vector3(568,66,-467),154.,2.04)
	inst("fans",Vector3(493,3,-629),-43.,1.36)
	inst("fans",Vector3(301,6,-465),63.,1.36)
	# Penultimate crossing runs above the pearl aqueduct. A tower relays
	# the rising line of the eastern harbour to a much lower sail village.
	aqueduct(Vector3(439,0,-190),-13.,1.21)
	stack(327,-226,.67,47,1)
	stack(570,-159,.86,-79,2)
	stack(603,-44,1.28,-124,3)
	stack(340,-11,.77,133,2)
	inst("beacon",Vector3(418,42.9,350),129.,1.29)
	place("market",MARKET,164.)
	place("crown",CROWN,158.)
	stack(71,305,.85,126,2)
	stack(352,392,1.44,163,2)
	inst("rotunda",Vector3(259,79.9,402),142.,1.55)
	stack(-87,174,.82,34,3)
	cluster(496,99,-109,1.64,2.2)
	cluster(335,66,-4,1.37,1.64)
	inst("fans",Vector3(501,8,102),-118.,1.44)
	inst("fans",Vector3(345,6,59),12.,1.19)
	cluster(138,111,124,1.28,1.32)
	cluster(81,234,67,1.71,1.78)
	cluster(-38,126,-14,1.12,.98)
	cluster(48,66,-28,.86,.72)
	for loc:Vector3 in [Vector3(499,0,-512),Vector3(159,0,91),Vector3(45,0,216),Vector3(-61,0,64)]:
		inst("rotunda",loc,82.,1.02)
		for i in 3:inst("pearl_post",loc+Vector3(8+i*11,0,12),43.,.64)

# A segmented lip, a free-falling sheet and a horizontal, widening pool
# are one continuous mesh. The vertex order follows the direction of flow.
func cascade(lip:Vector3,out:Vector3,width:float) -> void:
	var side:=out.cross(Vector3.UP)
	var s:=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	var profile:=[Vector3(-12,lip.y,.92),Vector3(-4,lip.y+.3,1.),Vector3(2,lip.y-1.,1.),Vector3(5,lip.y-5.3,.92),Vector3(9,lip.y*.61,.85),Vector3(12,3.,1.13),Vector3(14,.62,1.41),Vector3(29,.26,2.2)]
	for i in range(profile.size()-1):
		for uv:Vector2 in [Vector2.ZERO,Vector2.RIGHT,Vector2.ONE,Vector2.ZERO,Vector2.ONE,Vector2.DOWN]:
			var at:Vector3=profile[i+int(uv.y)]
			var p:=Vector3(lip.x,at.y,lip.z)+out*at.x+side*((uv.x-.5)*width*at.z)
			s.set_uv(Vector2(uv.x,(i+uv.y)/7.))
			s.add_vertex(p)
	var sheet:=MeshInstance3D.new()
	sheet.mesh=s.commit()
	sheet.material_override=falls
	sheet.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(sheet)

func waterfalls() -> void:
	cascade(Vector3(-65,33.15,-167),Vector3.RIGHT,21.)
	cascade(Vector3(109,75.2,-225),Vector3.LEFT,28.)
	cascade(Vector3(-95,69.1,-268),Vector3.RIGHT,26.)
	cascade(Vector3(73,76.2,-665),Vector3.LEFT,28.)
	cascade(Vector3(20,101.3,-725),Vector3.BACK,39.)
	cascade(Vector3(-241,91.1,-630),Vector3.FORWARD,32.)
	cascade(Vector3(-61,73.1,-1101),Vector3.BACK,34.)
	cascade(Vector3(343,118.15,-1047),Vector3.LEFT,32.)
	cascade(Vector3(570,168.1,-1000),Vector3.BACK,53.)
	cascade(Vector3(773,161.16,-826),Vector3.LEFT,62.)
	cascade(Vector3(550,68.12,-489),Vector3.FORWARD,41.)
	cascade(Vector3(300,60.2,23),Vector3.BACK,28.)
	cascade(Vector3(232,80.1,358),Vector3.FORWARD,38.)

func animate(t:float) -> void:
	elapsed=t
	water.set_shader_parameter("seconds",t)
	falls.set_shader_parameter("seconds",t)
	for i in vessels.size():
		var phase:=.88*t+2.42*i
		vessels[i].position.y=.06+.24*sin(phase)
		vessels[i].rotation.z=.061*cos(phase*.75)
		vessels[i].rotation.x=.024*sin(phase*.86)
	for i in flights.size():flights[i].set_shader_parameter("seconds",t+i*.93)

func migration(u:float) -> Vector3:
	var k:=floori(u)
	var n:=GLIDE.size()
	var p:Vector3=GLIDE[posmod(k,n)]
	return p.cubic_interpolate(GLIDE[posmod(k+1,n)],GLIDE[posmod(k-1,n)],GLIDE[posmod(k+2,n)],u-k)

func frame_view(camera:Camera3D,race) -> void:
	super.frame_view(camera,race)
	for i in rays.size():
		var s:float=race.distance/float(route.length)*GLIDE.size()-.31*i
		var p:=migration(s)
		var axis:=(migration(s+.04)-p).normalized()
		var bank:=(migration(s+.13)-p).normalized().cross(axis).y
		var ray:=rays[i]
		ray.position=p+Vector3(21.*i,4.1*sin(.71*elapsed+i)+23.*i,4.*i)
		ray.basis=Basis.looking_at(axis,Vector3.UP)
		ray.rotate_object_local(Vector3.BACK,clampf(bank*3.2,-.54,.54)+.083*sin(.62*elapsed+i))

func blocked(p:Vector3) -> bool:
	if Coast.blocked(p):return true
	var x:=absf(p.x)
	if absf(p.z+86.)<9. and x<67.:
		if x>37. and p.y<22.:return true
		var under:=32.-maxf(0.,x-19.)*.63
		if p.y>=under and p.y<43.-.17*x:return true
	if absf(p.z+410.)<55. and x<211.:
		if x>=40. and p.y<66.:return true
		if x<65. and p.y>=69. and p.y<=174.:return true
	var side:=absf(p.z+996.)
	if absf(p.x-5.)<14. and side<81. and p.y<(84.-.52*side):
		if side>35. or p.y>49.:return true
	var coral:=(p-CROWN).rotated(Vector3.UP,deg_to_rad(-158.))
	if absf(coral.z)<13. and absf(coral.x)<89.:
		if absf(coral.x)>53. and p.y<108.:return true
		if p.y>115. and p.y<131.:return true
	var market:=(p-MARKET).rotated(Vector3.UP,deg_to_rad(-164.))
	if absf(market.x)<85. and absf(market.z)<29. and p.y<23.:return true
	for transform_to_span in spans:
		var q:=transform_to_span*p
		if absf(q.z)<5. and absf(q.x)<99.:
			if q.y>30. and q.y<38.:return true
			if q.y<=30. and absf(fposmod(q.x,40.)-20.)<3.4:return true
	for rock in solids:
		if p.y<rock.w and Vector2(p.x-rock.x,p.z-rock.y).length_squared()<rock.z*rock.z:return true
	return false
