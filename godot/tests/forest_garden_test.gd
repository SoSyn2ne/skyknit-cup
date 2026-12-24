extends SceneTree

# Check both flight paths against the visible plant triangles, including the
# tips of the animated wings. The terrain collision proxy cannot see these.
const GAME = preload("res://main.tscn")
const FORMS := ["riverfern","swordfern","woodmoss","mossrock","shingle","rosette","gillcap","mantle"]
const WINDOW := 45
const OFFSETS := [Vector3.ZERO,Vector3(0,.35,0),Vector3(0,-.35,0),
	Vector3(.3,0,.15),Vector3(-.3,0,.15),Vector3(.3,0,-.15),Vector3(-.3,0,-.15)]
var blocks: Array[AABB] = []
var rays := PackedVector3Array()
var stations := PackedFloat32Array()
var tested := 0
var failed := 0
var markers := 0
var plants := {}

func _initialize() -> void:
	run.call_deferred()

func visit(mesh:Mesh, frame:Transform3D) -> void:
	var id := mesh.resource_path.get_file().get_slice(".",0)
	if not id in FORMS:return
	if not mesh in plants:plants[mesh]=[]
	plants[mesh].append(frame)

func sample(game) -> void:
	var r = game.race
	var eye:Vector3 = game.camera.global_position
	var goal:Vector3 = r.pos if r.finished else r.waypoint()
	if goal.distance_to(r.pos)>110.:goal=r.pos
	for i in r.route.spec.wind.size():
		var ahead:float = r.route.spec.wind[i].x-r.distance
		if ahead>=0. and ahead<95.:
			goal=r.route.mark_position(i)
			markers+=1
			break
	if stations.size()%WINDOW==0:blocks.append(AABB(eye,Vector3.ZERO))
	stations.append(r.distance)
	for p:Vector3 in [eye,game.body.global_position,game.body.tip(0),game.body.tip(1),goal]:
		rays.append(p)
		blocks[-1]=blocks[-1].expand(p)

func scan(mesh:Mesh, transforms:Array) -> void:
	var tree := TriangleMesh.new()
	if not tree.create_from_faces(mesh.get_faces()):
		printerr("FAIL index ",mesh.resource_path)
		failed+=1
		return
	for frame:Transform3D in transforms:
		var zone:=(frame*mesh.get_aabb()).grow(.4)
		var local:=frame.affine_inverse()
		for b in blocks.size():
			if not zone.intersects(blocks[b]):continue
			for i in range(b*WINDOW,mini(stations.size(),(b+1)*WINDOW)):
				# Check a small envelope as well as the exact ray to allow
				# for leaf movement in the vertex shader.
				for pad:Vector3 in OFFSETS:
					var eye:=local*(rays[5*i]+pad)
					for j in range(1,5):
						var tip:=local*(rays[5*i+j]+pad)
						tested+=1
						if not tree.intersect_segment(eye,tip).is_empty():
							if failed<8:printerr("BLOCK ",mesh.resource_path," at ",frame.origin," station ",stations[i]," ray ",j)
							failed+=1
							return

func run() -> void:
	if DisplayServer.get_name()!="headless" or AudioServer.get_driver_name()!="Dummy":
		printerr("FAIL garden checks require headless rendering and muted audio")
		quit(1)
		return
	var game=GAME.instantiate()
	game.initial_course="forest"
	game.qa=true
	root.add_child(game)
	game.set_physics_process(false)
	game.set_process(false)
	for guardian in game.Profile.GUARDIANS:
		game.body.equip(guardian,0)
		if game.body.id!=guardian:failed+=1
		for expert in [false,true]:
			game.free_laps=1
			game.touring=expert
			game.select_course("forest")
			game.launch_run()
			var r=game.race
			for i in 7600:
				game.advance(1./60.,r.pilot(expert),expert and r.pilot_boost())
				sample(game)
				if r.finished or r.recoveries:break
				if i%360==0:await process_frame
			if not r.finished or r.recoveries or (expert and r.goals.mask(r)!=7):failed+=1
			print("FLIGHT ",game.body.id," expert=",expert," gates=",r.index," time=",r.elapsed," recoveries=",r.recoveries)
	for n:MeshInstance3D in game.world.find_children("*","MeshInstance3D",true,false):
		if n.mesh and n.is_visible_in_tree():visit(n.mesh,n.global_transform)
	for n:MultiMeshInstance3D in game.world.find_children("*","MultiMeshInstance3D",true,false):
		if not n.has_meta("formation"):continue
		for t:Transform3D in n.get_meta("formation"):
			visit(n.multimesh.mesh,n.global_transform*t*n.get_meta("asset_frame"))
	game.free()
	var seen:={}
	for mesh:Mesh in plants:
		var name:=mesh.resource_path.get_file().get_slice(".",0)
		seen[name]=plants[mesh].size()
		scan(mesh,plants[mesh])
		await process_frame
	print("GARDEN ",seen," frames=",stations.size()," markers=",markers," rays=",tested," blocked=",failed)
	if failed or seen.size()!=FORMS.size() or markers<1500 or tested<1:
		printerr("FAIL forest planting or sightlines")
		quit(1)
		return
	print("PASS forest free and slalom views, wing tips and close markers")
	quit()
