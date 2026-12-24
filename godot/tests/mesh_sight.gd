extends SceneTree

# Independently test authored surface triangles alongside the simplified game
# collision. Index short portions of the route before querying mesh-local BVHs.
var eyes := PackedVector3Array()
var targets := PackedVector3Array()
var sides := PackedVector3Array()
var metres := PackedFloat32Array()
var bounds: Array[AABB] = []
var instances := 0
var failures := 0
var checked := 0
var stored: Dictionary = {}
const FRAMES := 56

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	var id := OS.get_cmdline_user_args()[1]
	var game = preload("res://main.tscn").instantiate()
	game.initial_course=id
	root.add_child(game)
	game.set_physics_process(false)
	for test in 2:
		game.free_laps=1
		game.touring=test==1
		game.select_course(id)
		game.launch_run()
		var r = game.race
		for tick in 7900:
			var boost:bool = game.touring and r.pilot_boost()
			game.advance(1./60.,r.pilot(game.touring),boost)
			if eyes.size()%FRAMES==0: bounds.append(AABB(game.camera.position,Vector3.ZERO))
			eyes.append(game.camera.position)
			targets.append(game.body.position)
			sides.append(game.camera.basis.x*3.)
			metres.append(r.distance)
			bounds[-1]=bounds[-1].expand(eyes[-1]).expand(targets[-1]+sides[-1]).expand(targets[-1]-sides[-1])
			if tick%520==0:await process_frame
			if r.finished:break
		if not r.finished or r.recoveries: failures+=1
	for node:MeshInstance3D in game.world.find_children("*","MeshInstance3D",true,false):
		if not node.mesh or not node.is_visible_in_tree(): continue
		if node.mesh.resource_path.is_empty(): continue
		check(node.mesh,node.global_transform)
	for node:MultiMeshInstance3D in game.world.find_children("*","MultiMeshInstance3D",true,false):
		if not node.multimesh or not node.is_visible_in_tree(): continue
		if not node.has_meta("formation"):continue
		for t:Transform3D in node.get_meta("formation"):
			check(node.multimesh.mesh,node.global_transform*t*node.get_meta("asset_frame"))
		await process_frame
	game.free()
	# Work on one surface at a time, even on high-resolution terrain.
	for mesh:Mesh in stored:
		for surface in mesh.get_surface_count():
			if mesh.surface_get_primitive_type(surface)!=Mesh.PRIMITIVE_TRIANGLES:continue
			scan(mesh.resource_path,mesh.surface_get_arrays(surface),stored[mesh])
		await process_frame
	stored.clear()
	print("STATS ",id," frames ",eyes.size()," meshes ",instances," intersections ",checked," blocked ",failures)
	if not failures and checked>0 and instances>=5: print("PASS ",id," central view clear")
	else: printerr("FAILED view")
	quit(1 if failures>0 or not checked or instances<5 else 0)

func check(mesh:Mesh,frame:Transform3D) -> void:
	instances+=1
	var aabb := (frame*mesh.get_aabb()).grow(.1)
	for segment in bounds:
		if not segment.intersects(aabb):continue
		if mesh not in stored:stored[mesh]=[]
		stored[mesh].append(frame)
		break

const STRIP := 24576*3
func scan(path:String,arrays:Array,frames:Array) -> void:
	var verts:PackedVector3Array=arrays[Mesh.ARRAY_VERTEX]
	var indices:=PackedInt32Array()
	if arrays[Mesh.ARRAY_INDEX]!=null: indices=arrays[Mesh.ARRAY_INDEX]
	var count:=verts.size() if indices.is_empty() else indices.size()
	if not count or count%3:
		push_error("Invalid triangles on "+path)
		failures+=1
		return
	for start in range(0,count,STRIP):
		var faces:=PackedVector3Array()
		faces.resize(mini(STRIP,count-start))
		for j in faces.size():
			faces[j]=verts[start+j if indices.is_empty() else indices[start+j]]
		var box:=AABB(faces[0],Vector3.ZERO)
		for v in faces:box=box.expand(v)
		var tree:TriangleMesh
		for frame:Transform3D in frames:
			var aabb:=(frame*box).grow(.1)
			var local:=frame.affine_inverse()
			for n in bounds.size():
				if not bounds[n].intersects(aabb):continue
				if not tree:
					tree=TriangleMesh.new()
					if not tree.create_from_faces(faces):
						failures+=1
						push_error("Could not index "+path)
						return
				for i in range(n*FRAMES,mini((n+1)*FRAMES,eyes.size())):
					var from:=local*eyes[i]
					for wing:float in [0.,-1.,1.]:
						var to:=local*(targets[i]+wing*sides[i])
						checked+=1
						if not tree.intersect_segment(from,to).is_empty():
							print("BLOCK ",path.get_file()," base ",frame.origin," s=",metres[i]," point ",targets[i]," wing ",wing)
							failures+=1
							return
