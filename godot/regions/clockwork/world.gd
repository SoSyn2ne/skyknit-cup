extends "res://regions/realm.gd"

const Terraces = preload("res://regions/clockwork/terraces.gd")
const TOWER := Vector3(0,160,-268)
const ENGINE := Vector3(439,214,-28)
const STATION := Vector3(-225,122,-616)
const BEND := 90.
const STRAIGHT := 262.
const RAIL := STRAIGHT+PI*BEND

var gears:Array[Node3D]=[]
var hour_hands:Array[Node3D]=[]
var facades:Array[Node3D]=[]
var minute_hands:Array[Node3D]=[]
var rings:Array[Node3D]=[]
var pendulums:Array[Node3D]=[]
var propellers:Array[Node3D]=[]
var ships:Array[Node3D]=[]
var berths:=PackedVector3Array()
var train:Array[Node3D]=[]
var steam:=ShaderMaterial.new()
var blocks:Array[AABB]=[]
var spans:Array[Transform3D]=[]

func _ready() -> void:
	light(preload("res://regions/clockwork/sky.gdshader"),Vector3(-26,54,0),Color("ffcf92"),1.72,Color("afafe9"),Color("f4b1ba"),.00072)
	sun.directional_shadow_mode=DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	env.fog_sun_scatter=.068
	env.tonemap_exposure=.69
	env.ambient_light_energy=.51
	env.adjustment_contrast=1.1
	env.adjustment_saturation=1.14
	env.glow_intensity=.28
	fill(Vector3(-31.,-143.,0.),Color("ffc6d1"),.32)
	clouds()
	clocks()
	streets()
	railway()
	harbour()
	gardens()
	flush(["flags","viaduct","ward"],336.,4)
	var small:bool=handheld or get_parent().get("phone")==true
	if small or OS.has_feature("web"):
		# Avoid drawing every rivet a second and third time into shadow maps.
		# The moving parts, trees and close houses still cast their own shadows.
		for mesh:GeometryInstance3D in find_children("*","GeometryInstance3D",true,false):
			mesh.lod_bias=.37 if small else .64
			if mesh is MeshInstance3D and mesh.mesh is ArrayMesh:
				var source:String=mesh.mesh.resource_path.get_file().get_slice(".glb",0)
				if source in ["cathedral","engine","rail","station"] or source.begins_with("ledge-"):
					mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var proxy:=place("shadow")
		for mesh:MeshInstance3D in proxy.find_children("*","MeshInstance3D",true,false):
			mesh.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_SHADOWS_ONLY
	animate(0.)

func clouds() -> void:
	var mist:=load("res://art/clockwork/evensong.png") as Texture2D
	sky_light.set_shader_parameter("weather",mist)
	steam.shader=preload("res://regions/clockwork/steam.gdshader")
	steam.set_shader_parameter("weather",mist)
	var bank:=MeshInstance3D.new()
	var plane:=PlaneMesh.new()
	plane.size=Vector2.ONE*5080.
	plane.subdivide_depth=97
	plane.subdivide_width=97
	var vapour:=ShaderMaterial.new()
	vapour.shader=preload("res://regions/clockwork/cloudbank.gdshader")
	vapour.set_shader_parameter("weather",mist)
	bank.mesh=plane
	bank.material_override=vapour
	bank.position=Vector3(0,1,-200)
	bank.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(bank)
	var stone:=ShaderMaterial.new()
	stone.shader=preload("res://regions/clockwork/schist.gdshader")
	stone.set_shader_parameter("weather",mist)
	for i in 6:
		var rock:=place("ledge-%d"%i)
		for surface:MeshInstance3D in rock.find_children("*","MeshInstance3D",true,false):
			surface.material_override=stone

func attach(parent:Node3D,id:String,p:Vector3,yaw:=0.) -> Node3D:
	var part:=asset(id).instantiate() as Node3D
	part.position=p
	part.rotation.y=yaw
	parent.add_child(part)
	return part

func clocks() -> void:
	var cathedral:=place("cathedral",TOWER)
	var gallery:=place("engine",ENGINE,180.)
	for angle in [0.,PI]:
		var facade:=Node3D.new()
		facades.append(facade)
		facade.rotation.y=angle
		cathedral.add_child(facade)
		var dial:=attach(facade,"dial",Vector3(0,113,23))
		hour_hands.append(attach(dial,"hour",Vector3(0,0,3.65)))
		minute_hands.append(attach(dial,"minute",Vector3(0,0,4.65)))
		attach(facade,"rim",Vector3(0,0,24))
		for x in [-80.,80.]:gears.append(attach(facade,"gear",Vector3(x,56,29)))
	for sign_x in [-1.,1.]:
		rings.append(attach(gallery,"orbit",Vector3(0,0,100.*sign_x),PI if sign_x<0 else 0.))
		pendulums.append(attach(gallery,"pendulum",Vector3(56.*sign_x,35,0),-sign_x*PI/2.))

func shop(id:String,x:float,y:float,z:float,yaw:float,k:=1.) -> void:
	inst(id,Vector3(x,y,z),yaw,k)
	var half:=Vector3(9.7,14.5,8.2)
	if id=="belfry":half=Vector3(6.5,23.,6.5)
	if id=="tenement":half=Vector3(26.,10.,7.8)
	half*=k
	var extent:=Basis(Vector3.UP,deg_to_rad(yaw))
	var center:=Vector3(x,y+half.y,z)
	blocks.append(Transform3D(extent,center)*AABB(-half,half*2.))

func bridge(start:Vector3,end:Vector3) -> void:
	var delta:=end-start
	var yaw:=atan2(-delta.z,delta.x)
	var center:=(start+end)*.5
	var size:=Vector3(delta.length()/240.,1.,1.)
	inst("viaduct",center,rad_to_deg(yaw),1.,size)
	spans.append(Transform3D(Basis(Vector3.UP,yaw).scaled_local(size),center).affine_inverse())

func streets() -> void:
	# Shopfronts step down in pairs. An open gap above the roofs frames
	# the moving dial, then a second flight crosses this avenue overhead.
	shop("watchmaker",-57,137,-28,67,1.51)
	shop("weaver",-57,137,-63,78,1.44)
	shop("tenement",-77,146,-130,66,1.39)
	shop("belfry",-109,146,-111,45,1.34)
	shop("watchmaker",-138,185,-56,90,1.42)
	shop("weaver",61,134,-31,-63,1.53)
	shop("watchmaker",61,134,-72,-81,1.32)
	shop("belfry",89,134,-69,-51,1.72)
	shop("tenement",86,150,-164,-51,1.13)
	shop("weaver",118,150,-183,-37,1.13)
	shop("belfry",180,209,-30,-81,1.24)
	inst("flags",Vector3(-44,162,-82),89.,1.56)
	inst("flags",Vector3(55,160,-103),-79.,1.58)
	shop("belfry",-144,153,-335,120,1.45)
	shop("watchmaker",121,130,-381,195,1.31)
	shop("weaver",98,130,-372,202,1.05)
	shop("weaver",-49,78,-494,64,1.34)
	shop("tenement",201,103,-522,-97,1.58)
	shop("belfry",224,103,-472,-106,1.67)
	shop("belfry",157,132,-693,-42,1.94)
	bridge(Vector3(171,113,-694),Vector3(208,113,-527))
	# Look back along the retail street from an entirely different height.
	shop("weaver",-579,206,-391,98,1.24)
	shop("belfry",-612,206,-413,51,1.57)
	shop("tenement",-395,179,-299,181,1.46)
	shop("watchmaker",-358,179,-278,157,1.36)
	shop("weaver",-286,225,-290,131,1.67)
	shop("belfry",-289,225,-243,76,1.45)
	shop("tenement",-266,251,-130,106,1.37)
	shop("watchmaker",-240,251,-121,79,1.41)
	bridge(Vector3(-428,199,-140),Vector3(-278,199,-140))
	bridge(Vector3(-281,209,-226),Vector3(-277,209,-135))
	inst("flags",Vector3(-307,230,-307),-152.,1.42)
	shop("tenement",245,155,-151,-158,1.64)
	shop("belfry",219,155,-108,205,1.86)
	shop("watchmaker",319,163,-101,103,1.32)
	shop("weaver",343,163,-139,116,1.6)
	shop("tenement",453,216,-411,-4,1.97)
	shop("belfry",506,216,-416,-21,2.27)
	shop("weaver",396,216,-433,26,1.47)
	shop("tenement",297,269,-530,7,1.28)
	bridge(Vector3(213,97,-481),Vector3(425,97,-441))
	bridge(Vector3(468,207,-437),Vector3(678,207,-414))
	outskirts()

func outskirts() -> void:
	# Market silhouettes beyond the rail loop. Wider faces align with the
	# station, staggered steeples lead the climb away from the tracks.
	shop("tenement",-11,122,-801,15,1.38)
	shop("belfry",51,122,-798,-11,1.82)
	shop("belfry",-309,174,-532,176,1.39)
	shop("weaver",-104,137,-541,110,1.66)
	shop("tenement",-227,217,-803,-17,1.91)
	shop("belfry",-190,217,-771,-3,1.86)
	shop("tenement",-410,152,-743,10,1.59)
	shop("belfry",-442,152,-785,6,2.67)
	bridge(Vector3(-209,138,-807),Vector3(-441,138,-788))
	bridge(Vector3(-608,151,-670),Vector3(-433,151,-782))
	shop("tenement",-624,245,-653,31,1.82)
	shop("belfry",-659,245,-685,20,2.21)
	shop("belfry",-699,285,-494,64,2.31)
	shop("tenement",-463,216,-117,63,1.63)
	shop("belfry",-551,307,-215,73,1.63)
	shop("belfry",669,288,-385,1,1.87)
	# Large outer islands face in toward the course.
	for i in range(45,Terraces.LEDGES.size()):
		var shelf:Array=Terraces.LEDGES[i]
		var p:=Vector3(shelf[0],shelf[4],shelf[1])
		var yaw:=atan2(-p.x,-200.-p.z)
		var k:=2.03+.38*cos(i*3.4)
		inst("ward",p,rad_to_deg(yaw),k*1.26)
		var off:=Vector3(54,0,51).rotated(Vector3.UP,yaw)
		inst("ward",p+off,rad_to_deg(yaw)+39.,k*.61)
	bridge(Vector3(-131,207,-1110),Vector3(223,207,-1071))
	bridge(Vector3(-656,168,189),Vector3(-389,168,559))

func gardens() -> void:
	# Flower boxes and lanterns turn with the outer ledges. The tall trees
	# remain behind the rows nearest the start and frame the low crossings.
	for p:Vector4 in [
		Vector4(-38,137,-37,90),Vector4(-44,137,-66,75),Vector4(-42,146,-120,83),
		Vector4(42,134,-43,-86),Vector4(42,134,-74,-90),Vector4(60,150,-162,-81),
		Vector4(94,130,-410,-124),Vector4(-20,78,-491,82),Vector4(156,103,-521,-95),
		Vector4(-370,179,-317,184),Vector4(-249,225,-282,97),Vector4(-211,251,-132,92),
		Vector4(225,155,-196,191),Vector4(519,195,182,-92),Vector4(361,166,176,39),
		Vector4(333,205,376,209),Vector4(115,102,161,5),Vector4(-27,125,235,94)]:
		inst("garden",Vector3(p.x,p.y,p.z),p.w)
	for i in Terraces.LEDGES.size():
		var ledge:Array=Terraces.LEDGES[i]
		var center:=Vector3(ledge[0],ledge[4],ledge[1])
		var k:float=minf(ledge[2],ledge[3])/51.
		var count:=clampi(roundi(k*4.),2,9)
		for j in count:
			var angle:=TAU*j/count+2.53*i+.42*sin(i*j)
			var p:=center+Vector3(ledge[2]*cos(angle),0,ledge[3]*sin(angle))*.72
			if i==14 and p.z< -600.:continue
			var taken:=false
			for box in blocks:
				if box.grow(3.).has_point(p):
					taken=true
					break
			if not taken:inst("poplar",p,rad_to_deg(angle),clampf(k,.64,1.61)*(.86+.35*cos(j-i)))

func berth(p:Vector3,yaw:float,k:float) -> void:
	var ship:=place("airship",p,yaw,k)
	berths.append(p)
	ships.append(ship)
	propellers.append(attach(ship,"propeller",Vector3(0,-16.65,17.8)))

func harbour() -> void:
	berth(Vector3(102,222,-124),68.,.91)
	berth(Vector3(-213,306,-303),-58.,1.04)
	berth(Vector3(-17,223,-755),52.,1.27)
	berth(Vector3(-577,294,-504),201.,1.32)
	berth(Vector3(324,298,-399),-87.,1.07)
	berth(Vector3(359,239,166),42.,1.21)
	berth(Vector3(338,269,379),-63.,1.09)
	berth(Vector3(-102,234,170),-7.,1.36)
	shop("tenement",556,203,-138,-56,1.61)
	shop("belfry",553,203,-218,-103,2.04)
	shop("tenement",546,195,181,-96,1.72)
	shop("belfry",564,195,217,-122,1.87)
	shop("watchmaker",348,166,94,36,1.38)
	shop("weaver",352,166,126,58,1.45)
	shop("tenement",257,159,66,62,1.3)
	shop("belfry",337,205,389,-144,1.79)
	shop("tenement",414,205,396,176,1.7)
	shop("tenement",145,163,398,155,1.66)
	bridge(Vector3(378,166,408),Vector3(167,166,403))
	bridge(Vector3(545,141,193),Vector3(525,141,54))
	shop("belfry",121,102,133,16,1.3)
	shop("weaver",-44,125,206,45,1.44)
	shop("watchmaker",-52,125,249,106,1.78)
	inst("flags",Vector3(-34,150,223),88.,1.3)
	shop("tenement",-118,173,97,87,1.46)
	shop("tenement",-226,209,262,119,1.87)
	shop("belfry",-237,209,301,95,2.36)
	bridge(Vector3(-84,106,232),Vector3(-226,106,276))

func railway() -> void:
	place("rail")
	place("station",STATION,180.)
	for i in 5:train.append(place("express" if i==0 else "coach"))
	var tool:=SurfaceTool.new()
	tool.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 11:
		tool.set_uv2(Vector2(i/11.,0))
		for corner in [Vector2(-1,-1),Vector2(1,-1),Vector2(1,1),Vector2(-1,-1),Vector2(1,1),Vector2(-1,1)]:
			tool.set_uv((corner+Vector2.ONE)*.5)
			tool.add_vertex(Vector3(corner.x,corner.y,0))
	var vapour:=MeshInstance3D.new()
	vapour.mesh=tool.commit()
	vapour.custom_aabb=AABB(Vector3(-29,9,-11),Vector3(41,25,22))
	vapour.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	vapour.material_override=steam
	vapour.visibility_range_end=540.
	train[0].add_child(vapour)

# The two straightaways meet tangent semicircles. Each car uses both couplers
# on that continuous path so there is no teleport at the ends of the bridge.
func rail_point(metres:float) -> Vector3:
	var s:=fposmod(metres,2.*RAIL)
	var back:=s>=RAIL
	if back:s-=RAIL
	var angle:=maxf(0.,s-STRAIGHT)/BEND
	var x:=-98.-minf(s,STRAIGHT)-BEND*sin(angle)
	var z:=-547.-BEND*cos(angle)
	return Vector3(-458.-x if back else x,122.5,-1094.-z if back else z)

func frame_view(camera:Camera3D,race) -> void:
	super.frame_view(camera,race)
	var side:=camera.position.z-TOWER.z
	facades[0].visible=side> -34.
	facades[1].visible=side<34.
	steam.set_shader_parameter("train_time",race.elapsed)
	var metres:float=race.elapsed*17.-80.
	var front:=rail_point(metres)
	for car in train:
		metres-=26.4
		var back:=rail_point(metres)
		var line:=front-back
		car.position=(front+back)*.5
		car.rotation.y=atan2(-line.z,line.x)
		car.scale.x=line.length()/26.4
		front=back

func animate(t:float) -> void:
	for minute in minute_hands:minute.rotation.z=deg_to_rad(-60.)-t*TAU/45.
	for hour in hour_hands:hour.rotation.z=deg_to_rad(55.)-t*TAU/540.
	for i in gears.size():gears[i].rotation.z=t*(.26 if i%2 else -.26)
	for i in rings.size():
		rings[i].rotation.z=t*(.18 if i else -.18)
		pendulums[i].rotation.z=.34*sin(t*1.25)
	for i in ships.size():
		ships[i].position=berths[i]+Vector3(3.6*sin(t*.174+i),3.15*sin(t*.64+i*4.9),2.5*cos(t*.19+i))
		ships[i].rotation.z=.047*sin(t*.34+i)
		propellers[i].rotation.z=t*13.6

func blocked(p:Vector3) -> bool:
	if p.y<31. or Terraces.blocked(p):return true
	var arch:=p-TOWER
	var x:=absf(arch.x)
	if absf(arch.z)<26. and x<131. and arch.y>-145. and arch.y<177.:
		if x>53. or Vector2(x,maxf(0.,arch.y)).length_squared()>53.*53.:return true
	var chamber:=p-ENGINE
	if absf(chamber.z)<103. and absf(chamber.x)<89. and chamber.y>-75. and chamber.y<99.:
		if absf(chamber.x)>48. or absf(chamber.y)>41.:return true
	var hall:=p-STATION
	if absf(hall.x)<65. and hall.z>-13. and hall.z<34. and hall.y>=0. and hall.y<47.:return true
	var rail:=Vector2(p.x-clampf(p.x,-360.,-98.),p.z+547.)
	if absf(rail.length()-BEND)<6. and p.y<122.5 and p.y>112.:return true
	for box in blocks:
		if box.has_point(p):return true
	for transform_to_span in spans:
		var q:=transform_to_span*p
		if absf(q.z)>5.9 or absf(q.x)>120. or q.y>1. or q.y< -125.:continue
		if q.y> -6. or absf(fposmod(q.x,48.)-24.)<4.:return true
		if q.y> -27. and (q.y< -23. or absf(fposmod(q.x,24.)-12.)<2.):return true
	return false
