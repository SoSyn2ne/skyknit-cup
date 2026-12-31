extends SceneTree

const Course := preload("res://course.gd")
const Catalog := preload("res://tour/catalog.gd")
var failed := false

func check(ok:bool,what:String) -> void:
	if ok:return
	failed=true
	printerr("FAILED coral ",what)

func _initialize() -> void:
	run.call_deferred()

func run() -> void:
	if not Catalog.BOOK.has("coral"):
		printerr("FAILED missing coral lagoon")
		quit(1)
		return
	var r:=Course.new("coral")
	var region=load(r.route.world_path).new()
	region.route=r.route
	root.add_child(region)
	for offset in [Vector3(0,11,-86),Vector3(-11,16,-410),Vector3(10,50,-391),Vector3(5,14,-996),Vector3(478,64,-45)]:
		check(not region.blocked(offset),"clear channel %s"%offset)
	for stone in [Vector3(0,37,-86),Vector3(47,14,-410),Vector3(5,17,-941),Vector3(461,140,-761),Vector3(478,124,-45),Vector3(238,14,286)]:
		check(region.blocked(stone),"solid arch %s"%stone)
	for s in range(0,int(r.route.length),4):
		var p:=r.route.point(s)
		check(not region.blocked(p) and not region.blocked(p+r.goals.offset(r.route,s)),"route clearance %d"%s)
	for technical in [false,true]:
		r.laps=1
		r.touring=true
		r.reset()
		r.start()
		var awards:=0
		for tick in 8500:
			var paid:=r.goals.paid
			r.step(1./60.,r.pilot(technical),r.pilot_boost())
			if r.finished or r.recoveries:break
			if not paid and r.goals.paid:awards+=1
			if region.blocked(r.pos):
				check(false,"pilot obstacle %s"%r.pos)
				break
		check(r.finished and r.recoveries==0,"finish both routes")
		check(r.goals.skill==technical and awards==int(technical),"pearls require a deliberate dive and climb")
		if technical:check(r.goals.mask(r)==7,"three stars")
	region.queue_free()
	await process_frame
	if not failed:print("PASS coral channels, stone, pearls, recharge and timing")
	quit(int(failed))
