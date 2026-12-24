extends RefCounted

# Metres along the low water courses. Negative values run from the hollow
# trunk back to the start. The two banks have independent openings and scale.
const LEFT := [
	-1024,-1000,-956,-939,-904,-857,-806,-789,-756,-710,-671,-639,-610,-577,-562,
	-536,-501,-475,-448,-433,-403,-370,-349,-304,-289,-261,-223,-190,-162,-136,
	-103,-82,-61,-38,-13,12,39,62,95,112,138,155,176,199,224,241,270,293,321,
	344,358,394,427,446,470,493,527,558,596]
const RIGHT := [
	-1011,-980,-966,-922,-890,-855,-833,-813,-761,-733,-685,-655,-623,-591,-571,
	-549,-507,-478,-435,-407,-391,-356,-329,-306,-275,-247,-202,-175,-146,-115,
	-89,-72,-51,-30,-2,22,48,73,86,107,127,147,167,184,209,229,257,277,308,
	329,369,385,415,438,462,488,507,543,565,605]
const FERNS := ["swordfern","riverfern","rosette"]
const MOSS := ["woodmoss","mossrock","shingle"]
var wood
var rng := RandomNumberGenerator.new()

func site(id:String, p:Vector3, scale_factor:float, yaw:float, lift:=0.) -> void:
	var ground:float=wood.ground.at(p.x,p.z)
	if ground < -.62 and id!="shingle":return
	p.y=ground+lift
	wood.inst(id,p,yaw,scale_factor,Vector3(1.,rng.randf_range(.93,1.14),rng.randf_range(.88,1.13)))

# Travel perpendicular to the spline until the sculpted valley crosses the
# waterline. Use the same triangle interpolation as the ground collision.
func waterline(p:Vector3, outward:Vector3) -> float:
	var d:=12.
	while d<80.:
		var point:=p+outward*d
		if wood.ground.at(point.x,point.z)>.2:return d
		d+=1.
	return d

func cove(s:float,side:float) -> void:
	var at:Vector3=wood.route.point(s)
	var right:Vector3=wood.route.tangent(s).cross(Vector3.UP).normalized()
	var outer:=right*side
	var along:=Vector3.UP.cross(right)
	var width:=waterline(at,outer)
	if width>=80.:return
	var p:=at+outer*width
	var yaw:=rad_to_deg(atan2(outer.x,outer.z))
	var rise:=smoothstep(23.,46.,at.y)
	var narrow:=1.-smoothstep(17.,29.,width)
	var large:=rng.randf_range(.82,1.26)+rise*.29
	var fan:=large*(1.-.29*narrow)
	var root:=p+outer*rng.randf_range(2.5,5.4)
	var slope:=p+outer*rng.randf_range(12.,18.)+along*rng.randf_range(-8.,8.)
	var group:=rng.randf()

	# A broad, drooping fern on the lip. Its neighbour stands behind it on
	# higher soil. The last few metres around a wind mark stay low.
	if group<.77:
		site("riverfern",root,fan,yaw+rng.randf_range(-55.,55.))
	else:
		site("rosette",root,fan*1.21,yaw-35.)
	if group>.22:
		site("swordfern",slope,large*(1.-.15*narrow),yaw+rng.randf_range(-75.,75.))
	if group<.47:
		site("swordfern",slope+along*8.+outer*4.,large*.68,yaw+118.)
	else:
		site("riverfern",slope+outer*6.-along*5.,large*1.12,yaw+61.)

	site("woodmoss",root+along*5.8+outer*3.,large,yaw+36.,-.38)
	site("rosette",root-along*6.1+outer*1.2,fan*1.15,yaw+110.)
	site("woodmoss",slope+outer*5.+along*4.,large*1.46,yaw-27.,-.37)
	var toe:=p+outer*2.-along*rng.randf_range(1.,7.)
	var rock:=fan*rng.randf_range(.57,1.06)
	if group<.81:site("mossrock",toe,rock,yaw-17.,-.72)
	if group>.25:
		site("shingle",p+along*6.5,large*rng.randf_range(.55,.84),yaw+162.,-.56)
	if group<.58:
		site("mossrock",slope-along*5.8-outer*3.,large*1.2,yaw+35.,-1.17)

func plant(region) -> void:
	wood=region
	rng.seed=91073
	for s in LEFT:cove(s,-1.)
	for s in RIGHT:cove(s,1.)
	# Side shoots on the dark side of each buttress. Hand-turned to avoid
	# hiding the shelf fungi and to lead the eye towards the next opening.
	for v:Vector4 in [
		Vector4(-58,-89,1.68,-105),Vector4(65,-102,1.52,68),
		Vector4(-54,-193,1.56,-72),Vector4(44,-186,1.40,107),
		Vector4(-49,-221,1.38,-42),Vector4(45,-245,1.61,63),
		Vector4(-47,-298,1.65,-112),Vector4(59,-323,1.32,24),
		Vector4(-46,-344,1.56,-83),Vector4(48,-363,1.76,98),
		Vector4(-58,-415,1.43,-76),Vector4(51,-424,1.71,75),
		Vector4(-55,-465,1.4,-142),Vector4(44,-481,1.63,141)]:
		var p:=Vector3(v.x,0,v.y)
		site("swordfern",p,v.z,v.w)
		site("riverfern",p+Vector3(-signf(v.x)*5.,0,5.),v.z*.77,v.w-65.)
		site("woodmoss",p+Vector3(-signf(v.x)*6.,0,1.),v.z,v.w,-.26)
		site("rosette",p+Vector3(0,0,-5.),v.z*.9,v.w)
	# The smaller drifts join exposed banks, letting bare pebbles show
	# through between overhangs. Never form an unbroken stone border.
	for side:float in [-1.,1.]:
		var s:float=-1036.+rng.randf()*14.
		while s<612.:
			s+=rng.randf_range(6.,13.)
			var at:Vector3=wood.route.point(s)
			var axis:Vector3=wood.route.tangent(s).cross(Vector3.UP).normalized()*side
			var width:=waterline(at,axis)
			if width>=80.:continue
			var d:=rng.randf_range(2.,39.)
			var scale_factor:=rng.randf_range(.71,1.6)
			var p:=at+axis*(width+d)
			site("woodmoss" if d<25. else "rosette",p,scale_factor,rng.randf()*360.,-.2)
			if d>12.:
				site("riverfern",p+axis*3.,scale_factor*.84,rng.randf()*360.)
			if rng.randf()<.40:
				site("shingle",at+axis*(width+rng.randf_range(-2.,2.)),rng.randf_range(.56,1.07),rng.randf()*360.,-.53)
	# Exposed tongues of silt beside the mushroom dwellings and the
	# inside of the second root bend. Break the sharp outline at water level.
	for v:Vector4 in [
		Vector4(-295,77,.85,105),Vector4(-298,78,1.04,14),
		Vector4(-302,81,.72,7),Vector4(-304,42,.88,115),
		Vector4(-306,50,.74,53),Vector4(-295,90,.96,66),
		Vector4(-294,105,.68,87),Vector4(-295,116,.95,97),
		Vector4(15,-248,.72,110),Vector4(14,-255,.91,-44),
		Vector4(13,-262,.71,-44),Vector4(-21,-286,.72,-120),
		Vector4(-23,-290,.77,-104),Vector4(12,-418,.74,46)]:
		site("shingle",Vector3(v.x,0,v.y),v.z,v.w,-.31)
	for p:Vector3 in [Vector3(-302,0,84),Vector3(-297,0,96),Vector3(20,0,-259)]:
		site("woodmoss",p,1.04,115.,-.45)
		site("riverfern",p+Vector3(0,0,2.),.72,71.)
	wood.flush(["rosette","shingle","woodmoss"],128.)
	shade_plants()

func shade_plants() -> void:
	var leaf:=ShaderMaterial.new()
	leaf.shader=preload("res://regions/forest/frond.gdshader")
	leaf.set_shader_parameter("spore",wood.field)
	var moss:=ShaderMaterial.new()
	moss.shader=preload("res://regions/forest/velvet.gdshader")
	moss.set_shader_parameter("spore",wood.field)
	for batch:MultiMeshInstance3D in wood.find_children("*","MultiMeshInstance3D",false,false):
		var id:=batch.multimesh.mesh.resource_path.get_file().get_slice(".",0)
		if id in FERNS:
			batch.lod_bias=.69
			batch.material_override=leaf
			batch.extra_cull_margin=.45
		elif id in MOSS:
			batch.lod_bias=.52
			batch.material_override=moss
	var bark:=moss.duplicate() as ShaderMaterial
	bark.set_shader_parameter("heartwood",true)
	for item:MeshInstance3D in wood.find_children("*","MeshInstance3D",true,false):
		if not item.mesh:continue
		var id:=item.mesh.resource_path.get_file().get_slice(".",0)
		if id=="roots":
			item.set_surface_override_material(0,bark)
			item.set_surface_override_material(1,moss)
		elif id=="mantle":
			item.set_surface_override_material(0,moss)
