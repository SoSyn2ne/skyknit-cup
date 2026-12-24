extends "res://regions/realm.gd"

const Isles = preload("res://regions/whale/isles.gd")
const Air = preload("res://regions/whale/firmament.gd")
const BELLS := Vector3(218,197,118)
const WINGS := Vector3(0,258,-432)
const HULLS := [
	Vector4(89,311,-328,-51),Vector4(-431,230,-685,163),
	Vector4(-51,248,-1029,123),Vector4(101,204,-721,-108),
	Vector4(467,143,-121,-48),Vector4(301,273,268,-107)]
const GROVES := [
	# Island, local x/z, rotation, crown size. Preserve the long view
	# through the bridge, across the conch and up the launch spires.
	[0,-56,41,15,.94],[0,-7,63,66,1.13],[0,35,51,158,.68],[0,-65,-32,-76,.91],
	[1,-68,27,85,.61],[1,109,21,65,.64],[1,-123,9,112,.93],
	[2,6,-32,-104,1.15],[2,-44,-15,64,1.01],[2,26,27,111,.89],
	[3,-25,19,-36,.78],[4,0,18,30,1.27],[4,34,-11,-60,.64],[5,25,16,144,.81],
	[6,-77,32,12,.75],[6,89,26,-22,.76],[7,-43,12,5,1.24],[7,17,-19,-94,.69],
	[9,74,52,127,1.02],[9,-114,14,133,.97],
	[10,-5,-25,12,.86],[10,34,16,34,1.2],[11,-19,-32,71,.84],
	[12,24,27,-77,.78],[14,-13,26,5,.91],[15,19,12,82,.74],
	[16,-22,18,-51,.84],[17,-38,54,29,.68],[17,19,76,66,.8],[18,33,-16,130,.96],
	[18,12,25,63,.8],[19,25,18,-51,1.26],[19,-47,2,-74,.89],
	[21,-14,-1,48,.81],
	[22,-9,10,-33,1.02],[23,23,19,57,1.35],[24,11,-14,129,1.05],
	[26,5,-9,-7,.79],[27,22,11,-14,1.1],[29,15,-17,88,.92],
	[32,-11,23,-49,.84],[34,15,23,4,1.04],[35,-33,8,77,1.08],
	[36,-32,5,-41,.73],[37,-15,18,-38,.68]]
var giant:Node3D
var shells:Array[ShaderMaterial]=[]
var vapour:Array[ShaderMaterial]=[]
var vessels:Array[Node3D]=[]
var clappers:Array[Node3D]=[]
var weather:=Air.new()
var elapsed:=0.
var cave_frame:Transform3D
var belfry_frame:Transform3D
var spires:Array[Vector3]=[]

func _ready() -> void:
	light(preload("res://regions/whale/sky.gdshader"),Vector3(-21,-149,0),Color("ffdfae"),2.16,Color("aac9ee"),Color("92c3df"),.00052)
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	sun.directional_shadow_split_1=.31
	sun.directional_shadow_max_distance=313.
	sun.light_angular_distance=.94
	env.tonemap_exposure=.722
	env.ambient_light_energy=.521
	env.fog_sun_scatter=.044
	env.adjustment_contrast=1.153
	env.adjustment_saturation=1.066
	env.glow_intensity=.236
	fill(Vector3(-17.,23.,0.),Color("ffdec3"),.628)
	fill(Vector3(46.,-14.,0.),Color("86c9ec"),.31)
	var layers:=FastNoiseLite.new()
	layers.noise_type=FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	layers.seed=418
	layers.frequency=.021
	layers.fractal_octaves=5
	var image:=layers.get_seamless_image(448,448)
	image.generate_mipmaps()
	var field:=ImageTexture.create_from_image(image)
	sky_light.set_shader_parameter("field",field)
	leviathan(field)
	ports(field)
	canopies()
	add_child(weather)
	weather.build(self,field)
	flush(["bird","bank","cumulus","billow","squall","flowers","fallvine"],214.)
	shade_banks(field)

func shade_banks(field:Texture2D) -> void:
	for storm in [false,true]:
		var m:=ShaderMaterial.new()
		m.shader=preload("res://regions/whale/breeze.gdshader")
		m.set_shader_parameter("field",field)
		m.set_shader_parameter("toward_sun",sun.basis.z)
		m.set_shader_parameter("squall",storm)
		vapour.append(m)
	for piece in get_children():
		if piece is MultiMeshInstance3D:
			var id:String=piece.multimesh.mesh.resource_path.get_file().get_slice(".",0)
			if id in ["cumulus","billow","bank","squall"]:piece.material_override=vapour[int(id=="squall")]

func leviathan(field:Texture2D) -> void:
	giant=place("whale",Vector3(-124,210,-22))
	for m:MeshInstance3D in giant.find_children("*","MeshInstance3D",true,false):
		m.extra_cull_margin=48.
		for j in m.mesh.get_surface_count():
			var mat:=ShaderMaterial.new()
			mat.shader=preload("res://regions/whale/aster.gdshader")
			mat.set_shader_parameter("field",field)
			mat.set_shader_parameter("layer",j)
			m.set_surface_override_material(j,mat)
			shells.append(mat)
	var saddle:=asset("garden").instantiate() as Node3D
	saddle.position=Vector3(0,72,-47)
	saddle.scale=Vector3(1.23,1.21,1.23)
	giant.add_child(saddle)

func ports(field:Texture2D) -> void:
	var ground:=place("isles")
	var stone:=ShaderMaterial.new()
	stone.shader=preload("res://regions/whale/geode.gdshader")
	stone.set_shader_parameter("field",field)
	for piece:MeshInstance3D in ground.find_children("*","MeshInstance3D",true,false):
		piece.set_surface_override_material(0,stone)
	place("harp",Isles.center(0),-38.)
	place("bridge")
	place("wings",WINGS)
	place("bluffs")
	place("aquifer",WINGS)
	place("pools",Isles.center(8),31.)
	place("quay",Isles.center(20))
	var link:=place("link",Vector3(-218,179,-585),-59.,.97)
	link.rotate_object_local(Vector3.BACK,-.142)
	cave_frame=place("cavern",route.point(971.),28.6).transform.affine_inverse()
	place("shrine",Isles.center(6),15.)
	place("citadel",Isles.center(9),-6.)
	place("link",Vector3(343,212,-1011),13.)
	place("harbor",Isles.center(17),-70.)
	var tower:=place("bells",BELLS,105.)
	belfry_frame=tower.transform.affine_inverse()
	for side:float in [-1.,1.]:
		var striker:=asset("pendulum").instantiate() as Node3D
		striker.position=Vector3(side*76.,70.,4.)
		tower.add_child(striker)
		clappers.append(striker)
	for i in HULLS.size():
		var h:Vector4=HULLS[i]
		var ship:=place("skycat",Vector3(h.x,h.y,h.z),h.w,[.61,.74,.89,.73,1.,.67][i])
		vessels.append(ship)
	# A jagged line of weather vanes brackets the banking line. Their
	# bearings follow the curved ascent and lean in towards the summit.
	for v:Vector4 in [Vector4(1941,-85,-8,.91),Vector4(2096,93,10,1.08),Vector4(2225,-81,8,.97),
			Vector4(2356,95,6,.86),Vector4(2465,-92,-5,.94),Vector4(2593,89,-16,.71)]:
		var n:=route.tangent(v.x)
		var p:=route.point(v.x)+n.cross(Vector3.UP).normalized()*v.y+Vector3.UP*v.z
		var post:=place("needle" if v.z<0. or v.z>9. else "thunder",p,rad_to_deg(atan2(-n.x,-n.z)),v.w)
		post.rotate_object_local(Vector3.BACK,signf(v.y)*.184)
		spires.append(p)
	for i:int in [2,3,4,5,7,10,11,12,13,14,15,18,19,21,23,24,27,28,29,30,31,32,33,34,35]:
		var turn:=i*47.37
		var pos:=Isles.center(i)
		if i%4==0 or i in [3,11,29,35]:
			inst("mooring",pos,turn,1.28 if i in [3,29,35] else .86)
		else:
			inst("vane",pos,turn,.82+float(i%5)*.08)
	for v:Vector4 in [Vector4(0,-34,68,-43),Vector4(0,10,77,-35),Vector4(2,23,38,-25),
			Vector4(2,-14,43,-34),Vector4(7,12,-38,202),Vector4(11,-8,40,-16),Vector4(18,-44,-18,-62),
			Vector4(19,-21,-37,180),Vector4(21,0,14,-48)]:
		inst("rail",Isles.surface(int(v.x),v.y,v.z),v.w,1.04)
	for v:Vector4 in [Vector4(0,-67,14,-77),Vector4(1,49,25,8),Vector4(2,-27,19,48),
			Vector4(6,68,40,23),Vector4(9,-56,59,-47),Vector4(18,-41,12,63),
			Vector4(19,-22,-28,66),Vector4(36,-28,13,104),Vector4(37,5,-22,99)]:
		inst("vane",Isles.surface(int(v.x),v.y,v.z),v.w,.87)
	for v:Vector4 in [Vector4(-44,262,-270,17),Vector4(-177,283,-612,39),Vector4(-300,201,-835,-128),
			Vector4(105,282,-891,-72),Vector4(301,347,-676,-64),Vector4(309,164,-167,147),Vector4(113,273,47,67)]:
		for k in 7:
			var offset:=Vector3(8.2*(k-3),sin(1.46*k)*3.7,absf(k-3)*6.1+cos(k*2.53)*4.)
			inst("bird",Vector3(v.x,v.y,v.z)+offset.rotated(Vector3.UP,deg_to_rad(v.w)),v.w+17.*sin(k),.72+.28*cos(k*4.3))

func canopies() -> void:
	for i in GROVES.size():
		var v:Array=GROVES[i]
		var p:=Isles.surface(v[0],v[1],v[2],-.65)
		inst(["rose","orange","citrus","orange","rose"][i%5],p,v[3],v[4])
		for j in 3:
			var a:=i*.78+j*2.09
			inst("flowers",p+Vector3(cos(a)*9.,.75,sin(a)*8.),rad_to_deg(a),.89+.28*cos(i*17.2+j))
	# Orchard skirts cluster on the lit edges. All coordinates are
	# relative to a chosen island. No distant grass carpet or fading LOD.
	for border:Vector4 in [Vector4(0,-63,32,19),Vector4(0,26,56,19),Vector4(1,-96,26,26),
			Vector4(2,24,29,17),Vector4(6,-71,32,19),Vector4(7,-23,-34,32),
			Vector4(10,-22,-32,28),Vector4(18,-26,-36,35),Vector4(19,18,-43,31)]:
		var i:=int(border.x)
		for k in 8:
			var f:=k/7.*2.-1.
			var x:=border.y+f*border.w
			var z:=border.z+cos(k*4.9+i)*2.2
			inst("flowers",Isles.surface(i,x,z,.09),127.*k,1.42-.24*cos(i+k))
			if k%5==0:
				inst("citrus",Isles.surface(i,x,z-6.,-.46),k*7.,.61+.14*sin(i*3.1+k))
	for i in Isles.ISLES.size():
		var b:Array=Isles.ISLES[i]
		for k in (7 if b[3]>83 else 4):
			var a:=i*1.86+k*2.4
			inst("fallvine",Isles.surface(i,b[3]*.934*sin(a),b[4]*.934*cos(a),-.52),b[8]+rad_to_deg(a),.66+.41*absf(sin(a*1.49)))

func animate(t:float) -> void:
	elapsed=t
	for material in shells:material.set_shader_parameter("seconds",t)
	weather.wind(t)
	for material in vapour:material.set_shader_parameter("seconds",t)
	for i in clappers.size():
		var side:=1. if i==1 else -1.
		clappers[i].rotation.z=side*.25*sin(2.8*t+side*.46)
	for i in vessels.size():
		var u:=t*.5+i*2.189
		vessels[i].position.y=HULLS[i].y+sin(u)*2.63
		vessels[i].rotation.z=.049*cos(u*.88)
		vessels[i].rotation.x=.027*sin(u*1.235)

func frame_view(camera:Camera3D,race) -> void:
	super.frame_view(camera,race)
	var d:float=race.distance
	var swell:=TAU*d*2./route.length
	giant.position=Vector3(-177.+3.2*sin(swell),186.+4.*sin(.65*elapsed),-150.-86.*sin(swell))
	giant.rotation.z=.025*sin(elapsed*.74)
	giant.rotation.x=.068+.019*cos(elapsed*.72)
	giant.rotation.y=-.267+.036*sin(elapsed*.27)
	var front:=smoothstep(1850.,2260.,d)*(1.-smoothstep(2660.,3010.,d))
	sky_light.set_shader_parameter("tempest",front)
	for material in vapour:material.set_shader_parameter("tempest",front)
	env.fog_density=lerpf(.00052,.00191,front)
	env.fog_light_color=Color("75b5d3").lerp(Color("47729a"),front)
	env.ambient_light_color=Color("aac9ee").lerp(Color("7f9bda"),front)
	sun.light_energy=lerpf(2.16,.664,front)
	sun.light_color=Color("ffdfae").lerp(Color("bbdff2"),front)

func blocked(p:Vector3) -> bool:
	if Isles.contact(p):return true
	var w:=p-WINGS
	if absf(w.z)<24. and absf(w.x)<154. and w.y<166. and w.y>0.:
		if (absf(w.x)>52. and absf(w.x)<115.) or (w.y>105. and w.y<125.):return true
	var q:=cave_frame*p
	if absf(q.z)<61. and absf(q.x)<91. and absf(q.y)<99.:
		if absf(q.x)>42. or q.y>44. or q.y< -34.:return true
	var b:=belfry_frame*p
	if absf(b.z)<22. and absf(b.x)<125. and b.y>0. and b.y<132.:
		if absf(b.x)>54. or b.y>109. or b.y<8.:return true
	# The whole frame through the eye stays open, including the three
	# off-centre marks. The storm cloud and whale fins are passable.
	var a:=weather.location.affine_inverse()*p
	if absf(a.z)<42. and Vector2(a.x,a.y).length()>91. and Vector2(a.x,a.y).length()<196.:return true
	for v in spires:
		if absf(p.y-v.y)<49. and Vector2(p.x-v.x,p.z-v.z).length_squared()<68.:return true
	return false
