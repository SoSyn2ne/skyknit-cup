extends Node3D

# The rim has an actual shaft along the dive. The air veils occupy the
# sides of the exit, with a narrower, transparent break at the centre.
const Isles = preload("res://regions/whale/isles.gd")
const UVS := [Vector2(0,0),Vector2(1,0),Vector2(1,1),Vector2(0,0),Vector2(1,1),Vector2(0,1)]
const SPILLS := [
	Vector4(0,69,19,290),Vector4(0,102,7,246),Vector4(0,-41,14,190),
	Vector4(1,-1,19,284),Vector4(1,1,19,347),Vector4(1,139,17,334),
	Vector4(2,110,11,155),Vector4(3,-132,17,238),Vector4(4,-15,22,281),
	Vector4(6,-52,28,291),Vector4(6,-19,13,250),Vector4(6,28,12,213),
	Vector4(7,148,16,135),Vector4(9,-45,11,260),Vector4(9,-9,31,370),
	Vector4(11,-12,17,262),Vector4(12,-98,14,246),Vector4(14,8,11,256),
	Vector4(17,-48,23,205),Vector4(18,114,14,225),Vector4(19,174,28,314),
	Vector4(22,30,20,280),Vector4(24,12,17,241),Vector4(27,37,11,332),
	Vector4(29,-95,8,356),Vector4(32,-49,25,269),Vector4(35,136,23,267)]
var curtains: Array[ShaderMaterial]=[]
var location:=Transform3D.IDENTITY
var rng:=RandomNumberGenerator.new()
var noise:Texture2D

func build(stage,field:Texture2D) -> void:
	rng.seed=591372
	noise=field
	clouds(stage)
	location=Transform3D(Basis.looking_at(stage.route.tangent(2655.),Vector3.UP),stage.route.point(2655.))
	whirlpool(stage)
	rain()
	spindrift(stage)
	rivers()

func mount(s:SurfaceTool,shader:Shader,transform_at:=Transform3D.IDENTITY,field:=true) -> void:
	var material:=ShaderMaterial.new()
	material.shader=shader
	if field:material.set_shader_parameter("field",noise)
	curtains.append(material)
	var sheet:=MeshInstance3D.new()
	sheet.transform=transform_at
	sheet.mesh=s.commit()
	sheet.material_override=material
	sheet.cast_shadow=GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	sheet.extra_cull_margin=90.
	add_child(sheet)

func clouds(stage) -> void:
	# The low layer drifts out beyond the brink. Single crests rise up
	# between the islands. A second weather front sits high on the north.
	for row in 10:
		for col in 10:
			var large:=rng.randf_range(.89,1.36)
			var foot:=Vector3(-1020+252*col+row%2*113,-89,-1390+row*216)
			foot+=Vector3(rng.randf_range(-82.,82.),rng.randf_range(-35.,35.),rng.randf_range(-51.,51.))
			stage.inst("bank",foot,rng.randf_range(-31.,31.),large,Vector3(1.,.86,1.32))
	for i in 32:
		var a:=i*TAU/32.
		var radius:=rng.randf_range(942.,1230.)
		var p:=Vector3(124.+radius*sin(a),rng.randf_range(41.,252.),-407.+radius*cos(a))
		stage.inst("cumulus" if i%4==0 else "billow",p,95.*i,rng.randf_range(1.28,2.46))
		if i%3==2:
			stage.inst("bank",p+Vector3(40,167,5),i*71.,1.82)
	for v:Vector4 in [
		Vector4(-310,37,32,1.32),Vector4(-145,75,-288,.71),Vector4(-94,17,-176,.54),
		Vector4(-268,399,-205,.85),Vector4(-152,679,-628,1.51),Vector4(208,496,-690,1.02),
		Vector4(197,569,-70,1.21),Vector4(-278,470,120,1.47),Vector4(-430,168,-250,.91),
		Vector4(-568,295,-634,1.33),Vector4(-437,44,-805,.81),Vector4(-183,52,-898,.69),
		Vector4(5,251,-1138,1.49),Vector4(76,192,-532,.58),Vector4(405,144,-925,.96),
		Vector4(226,70,-617,.83),Vector4(652,103,-778,1.4),Vector4(778,333,-792,.81),
		Vector4(854,409,-431,1.24),Vector4(436,182,-625,.91),Vector4(622,524,-422,.763),Vector4(535,161,-274,.74),Vector4(326,48,224,1.02),
		Vector4(537,53,103,.74),Vector4(337,327,387,1.16),Vector4(-173,332,274,.72),
		Vector4(55,106,297,.7),Vector4(28,26,-48,.51),Vector4(216,38,-371,.49)]:
		stage.inst("cumulus" if v.w>1.1 else "billow",Vector3(v.x,v.y,v.z),v.x*.14,v.w)
	for v:Vector4 in [
		Vector4(241,169,-366,.54),Vector4(409,166,-370,.61),Vector4(307,235,-269,.49),
		Vector4(230,70,-286,.65),Vector4(429,63,-315,.46),Vector4(305,42,-328,.5),
		Vector4(194,309,-348,.84),Vector4(544,258,-340,.91)]:
		stage.inst("billow",Vector3(v.x,v.y,v.z),v.y*.36,v.w)

func curl(i:float,j:float) -> Vector3:
	var a:=TAU*i/136.
	var b:=TAU*j/36.
	var warp:=sin(4.*a+b)*.65+sin(9.*a-4.*b)*.35+.56*cos(13.*a+2.*b)
	var radius:=151.+77.*cos(b)+warp*(8.9+5.*cos(b))+9.*cos(6.*a-b)*cos(.5*b)*cos(.5*b)
	var depth:float=sin(b)*(67.+warp*10.)+21.*sin(3.*a+b)+11.*cos(8.*a-b)
	return Vector3(cos(a)*radius,sin(a)*radius,depth)

func whirlpool(stage) -> void:
	var storm:=SurfaceTool.new()
	storm.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 136:
		for j in 36:
			for uv:Vector2 in UVS:
				storm.add_vertex(curl(i+uv.x,j+uv.y))
	storm.index()
	mount(storm,preload("res://regions/whale/eye.gdshader"),location)
	for i in 15:
		var a:=TAU*i/15.
		var r:=rng.randf_range(203.,247.)
		var p:=location*Vector3(cos(a)*r,sin(a)*r,rng.randf_range(-12.,34.))
		var d:float=stage.route.curve.get_closest_offset(p)
		var size:=clampf((p.distance_to(stage.route.point(d))-56.)/120.,0.,1.05)
		if size>.38:
			stage.inst("squall",p,rad_to_deg(a),size)
	for v:Vector4 in [
		Vector4(424,524,-1056,2.46),Vector4(713,347,-994,2.25),
		Vector4(827,493,-632,1.29),Vector4(664,711,-539,1.85),
		Vector4(414,603,-445,.74),Vector4(342,554,-756,1.24)]:
		stage.inst("squall",Vector3(v.x,v.y,v.z),v.x,v.w)

func filament(s:SurfaceTool,base:Vector3,tip:Vector3,width:float,phase:float,count:int) -> void:
	var prev:=base
	var direction:=(tip-base).normalized()
	var side:=direction.cross(Vector3.FORWARD).normalized()
	for j in count:
		var down:=float(j+1)/count
		var end:=base.lerp(tip,down)
		if j+1<count:
			end+=Vector3(rng.randf_range(-1.,1.),rng.randf_range(-1.,1.),.26)*width*7.
		for uv:Vector2 in UVS:
			var w:=(j+uv.y)/count
			var pos:=prev.lerp(end,uv.y)+side*(uv.x-.5)*width*(1.-.73*w)
			s.set_uv(Vector2(uv.x,w))
			s.set_uv2(Vector2(phase,0.))
			s.add_vertex(pos)
		if count>8 and j%5==2:
			filament(s,end,end+direction*31.+side*24.*(-1. if j%2 else 1.),.47*width,phase,5)
		prev=end

func rain() -> void:
	var arcs:=SurfaceTool.new()
	arcs.begin(Mesh.PRIMITIVE_TRIANGLES)
	for i in 8:
		var a:=TAU*(i+.3)/8.
		var base:=Vector3(cos(a)*178.,sin(a)*179.,81.)
		var end:=Vector3(cos(a+.56)*121.,sin(a+.56)*121.,110.)
		filament(arcs,base,end,1.11,i*1.71,19)
	mount(arcs,preload("res://regions/whale/bolt.gdshader"),location,false)

func spindrift(stage) -> void:
	var mist:=SurfaceTool.new()
	mist.begin(Mesh.PRIMITIVE_TRIANGLES)
	for row:float in [253.,647.,1233.,1411.,1757.,2062.,2337.,2788.,2880.,2901.,2932.,2955.,3005.,3095.,3460.,3757.]:
		var n:Vector3=stage.route.tangent(row)
		var right:=n.cross(Vector3.UP).normalized()
		var up:=right.cross(n)
		var burst:bool=row>2815. and row<3030.
		for i in (10 if burst else 5):
			var a:=i*2.48+row*.17
			var r:=rng.randf_range(42. if burst else 73.,105.)
			var pos:Vector3=stage.route.point(row)+(right*cos(a)+up*sin(a))*r+n*rng.randf_range(-14.,18.)
			var size:=rng.randf_range(25.,78.)
			var id:=rng.randf()*41.
			for uv:Vector2 in UVS:
				mist.set_uv(uv)
				mist.set_uv2(Vector2(id,size))
				mist.add_vertex(pos)
	mount(mist,preload("res://regions/whale/wisps.gdshader"))

func rivers() -> void:
	var s:=SurfaceTool.new()
	s.begin(Mesh.PRIMITIVE_TRIANGLES)
	for v:Vector4 in SPILLS:
		var b:Array=Isles.ISLES[int(v.x)]
		var a:=deg_to_rad(v.y)
		var origin:=Isles.surface(int(v.x),b[3]*sin(a)*.846,b[4]*cos(a)*.846,.24)
		var normal:=Vector3(sin(a),0,cos(a)).rotated(Vector3.UP,deg_to_rad(b[8]))
		var across:=Vector3.UP.cross(normal)
		if v.x==1. and absf(v.y)==1.:
			origin=Isles.surface(1,29.*v.y,66.3,.91)
			normal=Vector3.BACK
			across=Vector3.RIGHT
		for j in 24:
			for k in 6:
				for uv:Vector2 in UVS:
					var f:=(j+uv.y)/24.
					var x:=(k+uv.x)/6.
					var down:float=pow(f,1.81)*v.w
					var p:=origin+normal*(34.*f+10.*sin(f*PI)+sin(x*15.+v.y)*f*11.)
					p+=across*(v.z*(x-.5)*(1.+.42*f)+f*f*10.)
					p.y-=down*(1.+.014*cos(x*23.+v.y))
					s.set_uv(Vector2(x,f))
					s.set_uv2(Vector2(v.x+.001*v.y,0.))
					s.add_vertex(p)
	mount(s,preload("res://regions/whale/fall.gdshader"))

func wind(t:float) -> void:
	for mat in curtains:mat.set_shader_parameter("seconds",t)
