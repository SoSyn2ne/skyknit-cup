extends "res://regions/realm.gd"

const TOWER := Vector3(308,0,-569)
const CASTLE := Vector3(0,0,-631)
const BRIDGE := Vector3(0,0,-146)
const LOW := [231.,292.,353.]
const TOP := Vector3(-381,184,39)
const LOWER := Vector3(-50,89,344)
var tram: Node3D
var under_ice := false
var clapper:Node3D
var rng := RandomNumberGenerator.new()
var ground := preload("res://regions/relief.gd").new("res://art/frost/basin.bin")
var balloons: Array[Node3D] = []
var elevations := PackedFloat32Array()
var roofs: Array[Vector4] = []

func _ready() -> void:
	rng.seed = 2671
	light(preload("res://regions/frost/morning.gdshader"),Vector3(-19,146,0),Color("ffbf87"),1.89,Color("91b2fa"),Color("879fdb"),.00045)
	env.tonemap_exposure = .64
	env.ambient_light_energy = .45
	env.adjustment_contrast = 1.135
	env.glow_intensity = .23
	fill(Vector3(-27,-28,0),Color("ffddc8"),.63)
	fill(Vector3(47,60,0),Color("8ccaff"),.26)
	var noise := FastNoiseLite.new()
	noise.seed = 365
	noise.frequency = .018
	noise.fractal_octaves = 6
	noise.noise_type = FastNoiseLite.TYPE_SIMPLEX_SMOOTH
	var image := noise.get_seamless_image(512,512)
	image.generate_mipmaps()
	var field := ImageTexture.create_from_image(image)
	sky_light.set_shader_parameter("clouds",field)
	lake(preload("res://regions/frost/ice.gdshader"))
	water.set_shader_parameter("veins",field)
	place("alps")
	var land := place("basin")
	var powder := ShaderMaterial.new()
	powder.shader = preload("res://regions/frost/snow.gdshader")
	powder.set_shader_parameter("field",field)
	for part: MeshInstance3D in land.find_children("*","MeshInstance3D",true,false):
		part.material_override = powder
	place("bridge",BRIDGE)
	place("palace",CASTLE)
	place("bell",TOWER)
	clapper = place("clapper",TOWER+Vector3.UP*239)
	place("cavern")
	for i in LOW.size():
		var arch := place("ice_arch",Vector3(0,0,-LOW[i]),[0,180,0][i])
		arch.scale.x = [1.,1.16,.95][i]
		arch.scale.y = [1.,1.06,.98][i]
	village()
	cableway()
	flush(["stone","fir"])

func cable(t:float) -> Vector3:
	return TOP.lerp(LOWER,t) - Vector3.UP*64.*t*(1.-t)

func cableway() -> void:
	var path := LOWER-TOP
	var bearing := rad_to_deg(atan2(path.x,path.z))
	place("station",TOP,bearing)
	place("station",LOWER,bearing+180.)
	tram = place("tram",cable(.45),bearing)
	var mesh := SurfaceTool.new()
	mesh.begin(Mesh.PRIMITIVE_TRIANGLES)
	var side := path.cross(Vector3.UP).normalized()
	var dark := StandardMaterial3D.new()
	dark.albedo_color = Color("482c32")
	dark.cull_mode = BaseMaterial3D.CULL_DISABLED
	dark.metallic = .47
	for i in 24:
		for j in 6:
			for vertex:Vector2 in [Vector2(0,0),Vector2(0,1),Vector2(1,1),Vector2(1,1),Vector2(1,0),Vector2(0,0)]:
				var angle := TAU*(j+vertex.y)/6.
				var point := cable((i+vertex.x)/24.)
				mesh.add_vertex(point+(sin(angle)*Vector3.UP+cos(angle)*side)*.31)
	mesh.generate_normals()
	var line := MeshInstance3D.new()
	line.mesh = mesh.commit()
	line.material_override = dark
	add_child(line)

func village() -> void:
	# Houses sit on individual terraces cut into the continuous moraine.
	for row in [
		["chalet",-108,-101,29,1.05],["lodge",-146,-113,28,.85],
		["chapel",145,-94,-42,.86],["chalet",116,-84,-23,.85],
		["lodge",-110,-223,23,.95],["chalet",-175,-327,69,1.24],
		["chalet",141,-270,-39,.9],["chapel",214,-341,-34,.91],
		["chalet",154,-470,9,1.1],["chapel",-176,-982,23,1.14],
		["lodge",-11,-1028,8,1.58],["lodge",329,-945,-40,1.5],
		["chalet",461,-743,-62,1.4],["chapel",504,-251,-83,1.41],
		["chalet",474,-220,-74,1.29],["lodge",546,-176,-56,1.30],
		["lodge",324,-271,-15,1.38],["chalet",342,-213,26,1.45],
		["chalet",340,-63,-114,1.69],["chapel",-287,-178,73,1.23],
		["chalet",-148,6,145,.97],["lodge",-258,218,116,1.23],
		["lodge",130,63,-81,1.2],["chalet",390,-289,-26,1.03],
		["chalet",421,-282,-63,1.25],["lodge",252,-320,18,1.04],
		["lodge",244,-228,47,1.27],["chalet",368,-359,28,1.26],
		["chalet",400,-377,16,.96]]:
		house(row[0],row[1],ground.at(row[1],row[2])-.3,row[2],row[3],row[4])
	# Crown pines, wind-bent groves, lakeside talus.
	for row in [
		[-113,-136,46,15],[-109,-76,45,12],[142,-68,53,10],
		[-151,-278,58,23],[161,-361,104,32],[156,-221,41,15],
		[-116,56,86,25],[109,83,82,26],[-297,88,113,32],
		[-381,-91,141,34],[-124,261,117,40],[354,-345,132,28],
		[405,-120,157,30],[246,-251,126,23],[528,-303,146,27],
		[561,-680,122,26],[282,-943,109,18],[48,-995,127,27],[-270,-956,102,23]]:
		grove(row[0],row[1],row[2],row[3])
	forests()
	for side in [-1.,1.]:
		for j in 31:
			var z := rng.randf_range(-417.,87.)
			var bank := int(side*42.)
			for i in 21:
				if ground.at(bank,z)>0.: break
				bank+=int(4*side)
			if abs(bank)<118:
				var p := Vector3(bank,-1.,z)
				inst("stone",p,rng.randf_range(-180,180),rng.randf_range(.5,2.35),Vector3(1.3,.87,1.45))
	for x in [-55.,55.,-157.,157.]:
		for j in 23:
			var theta := rng.randf_range(0.,TAU)
			var p := BRIDGE+Vector3(x+cos(theta)*17,-1,sin(theta)*23)
			inst("stone",p,rng.randf_range(0.,360.),rng.randf_range(.45,1.38))
	for location in [Vector4(126,179,-935,.87),Vector4(485,212,-713,1.2),Vector4(100,248,-656,.78),Vector4(266,251,-342,1.13),Vector4(573,326,-455,1.03),Vector4(532,229,-83,.92),Vector4(-128,184,-334,1.06)]:
		balloons.append(place("balloon",Vector3(location.x,location.y,location.z),rng.randf_range(-22.,31.),location.w))
		elevations.append(location.y)

func grove(x:float,z:float,width:float,n:int) -> void:
	for j in n*3:
		var a := rng.randf_range(0.,TAU)
		var radius := rng.randf_range(0.,width)
		var at := Vector3(x+cos(a)*radius,0,z+sin(a)*radius)
		if absf(at.x)<68. or absf(at.z+146.)<17. and absf(at.x)<220.: continue
		at.y = ground.at(at.x,at.z)
		if at.y < -3.: continue
		var boulder := at.y<3. or absf(at.y-ground.at(at.x+3.,at.z+2.))>2.2
		if not boulder:
			for roof in roofs:
				if Vector2(at.x-roof.x,at.z-roof.y).length_squared() < (roof.w+3.)*(roof.w+3.):
					boulder = true
					break
		if boulder:
			if at.y<9.: inst("stone",at-Vector3.UP,a*88.,rng.randf_range(.59,1.9))
			continue
		inst("fir",at-Vector3.UP*1.25,a*81.,rng.randf_range(.78,2.23))
		n-=1
		if n<=0: break

func forests() -> void:
	# Shorter, denser tree line in the distance, in the shelter of the ridge.
	var s := SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for j in 5900:
		var x := rng.randf_range(-534.,663.)
		var z := rng.randf_range(-1160.,335.)
		var y := ground.at(x,z)
		if y<8. or y>162. or absf(x)<60.: continue
		if absf(y-ground.at(x+4.,z+3.))>2.: continue
		if absf(x)<219. and absf(z+146.)<24.: continue
		if sin(x*.039+z*.047)+cos(z*.035-x*.022)<.32: continue
		var clear := true
		for roof in roofs:
			if Vector2(x-roof.x,z-roof.y).length()<roof.w+6.:
				clear = false
				break
		if not clear: continue
		var base := Vector3(x,y-.9,z)
		var h := rng.randf_range(8.,22.)
		var crown := Color("92aacc").lerp(Color("eeffff"),rng.randf_range(.28,.89))
		for tier in 3:
			var radius := h*(.28-tier*.051)
			var center := base+Vector3.UP*h*(.09+tier*.21)
			for k in 5:
				var a := center+Vector3.RIGHT.rotated(Vector3.UP,k*TAU/5.)*radius
				var b := center+Vector3.RIGHT.rotated(Vector3.UP,(k+1)*TAU/5.)*radius
				var peak := center+Vector3.UP*h*.51
				s.set_color(Color("153047"))
				s.add_vertex(a)
				s.add_vertex(b)
				s.set_color(crown)
				s.add_vertex(peak)
	s.generate_normals()
	var wood := MeshInstance3D.new()
	wood.mesh = s.commit()
	var bark := StandardMaterial3D.new()
	bark.vertex_color_use_as_albedo = true
	bark.cull_mode = BaseMaterial3D.CULL_DISABLED
	wood.material_override = bark
	wood.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(wood)

func house(id:String,x:float,y:float,z:float,yaw:float,amount:float) -> void:
	inst(id,Vector3(x,y,z),yaw,amount)
	var h: float = {"chalet":19.3,"chapel":65.8,"lodge":28.8}[id]
	roofs.append(Vector4(x,z,y+amount*h,(19. if id=="lodge" else 10.)*amount))

func blocked(p:Vector3) -> bool:
	var half := absf(p.x)
	if absf(p.z+146.)<25. and half < 211.:
		if minf(absf(half-55.),absf(half-157.))<13. and p.y<119.: return true
		if absf(p.z+146.)<11.8 and p.y<79.:
			if half < 47.: return p.y>63.2-half*.32-maxf(half-35.,0.)*3.3
			return half<67. or half>145. or p.y>52.-.011*(half-106.)*(half-106.)
	for i in LOW.size():
		if absf(p.z+LOW[i]) < 6.7 and half<31. and p.y<21.2:
			if half>18.7 or p.y>14.5: return true
	var r := Vector2(p.x,p.z+631.).length()
	if r<104. and p.y<237.:
		if r<29. or p.y<48. or r<95. and p.y<69. or r<81. and p.y<105. or r<76. and p.y<145. or r<58. and p.y<180.: return true
	r = Vector2(p.x-308.,p.z+569.).length()
	if r<56. and p.y<321.:
		if p.y<23. or r<45. and p.y<118. or r<39. and p.y<265. or r<36. and p.y<300. or r<8.: return true
	if p.x<0. and p.z< -450. and p.z> -880. and p.y< 170.:
		var s := route.curve.get_closest_offset(p)
		if s>518. and s<868.:
			var local := p-route.point(s)
			if local.y>38. or Vector2(local.x,local.z).length()>36.: return true
	if p.y<ground.at(p.x,p.z)+1.6: return true
	for roof in roofs:
		if p.y<roof.z and Vector2(p.x-roof.x,p.z-roof.y).length_squared() < roof.w*roof.w: return true
	return false

func frame_view(camera:Camera3D,race) -> void:
	# The wings fit before the chase camera has reached the arch. Let it
	# track along the low passage until the lens clears the last icicles.
	var d: float = -race.pos.z
	if d < 362. or d > 428.: under_ice = d>159. and d<362. and race.pos.y<19.
	if under_ice:
		var z := -camera.position.z
		var t := smoothstep(167.,220.,z)*(1.-smoothstep(361.,406.,z))
		var lift := minf(camera.position.y,12.25)-camera.position.y
		camera.position.y += lift*t
		camera.rotation.x += atan2(-lift,23.)*t
	super.frame_view(camera,race)

func animate(seconds:float) -> void:
	clapper.rotation.z = .14*sin(seconds*2.48)
	tram.position = cable(.5+.456*sin(seconds*.145-2.4))
	tram.rotation.z = .028*sin(seconds*1.28)
	for i in balloons.size():
		balloons[i].position.y = elevations[i]+6.4*sin(seconds*.42+i*3.)
		balloons[i].rotation.z = .037*sin(seconds*.61+i*2.1)
