extends RefCounted

# Coordinates match the local models. Mobile and desktop hear the same
# position relative to the rider, not the follow camera behind the rider.
const WET := ["eldorado","fjord","forest","falls","lantern","coral"]
const HARBOR := Vector3(48.,5.,-73.)
const VESSELS := [Vector3(-38,20,-302),Vector3(39,20,-313)]
const ROOTS := [Vector3(-77,14,-217),Vector3(81,14,-340),Vector3(-82,14,-452)]
const EAVES := [Vector3(-67,14,-602),Vector3(-169,14,-595),Vector3(-270,14,-602)]

static func nearest(p:Vector3, points:Array) -> Vector3:
	var best:Vector3=points.front()
	for other:Vector3 in points:
		if p.distance_squared_to(other)<p.distance_squared_to(best):best=other
	return best

static func anchor(id:String,world,race) -> Vector3:
	var p:Vector3=race.pos
	match id:
		"eldorado":return HARBOR
		"lava":return world.smelter.wheel.global_position
		"frost":return world.clapper.global_position
		"fjord":return nearest(p,VESSELS)
		"forest":return nearest(p,ROOTS)
		"falls":
			# The sheet runs along the side of the concealed route.
			return Vector3(-28.,clampf(p.y,0.,211.),clampf(p.z,-751.,-547.))
		"dunes":return race.goals.centers[1]
		"meadow":return Vector3(312.5,233.,-559.4)
		"lantern":return nearest(p,EAVES)
		"whale":return world.giant.global_position
		"coral":return nearest(p,[Vector3(36,3,-86),Vector3(-28,4,-392),Vector3(5,5,-959),Vector3(389,3,-535)])
		"clockwork":return nearest(p,[Vector3(32,168,-268),Vector3(-230,144,-639),Vector3(466,214,-28)])
	return p

static func water_level(id:String,p:Vector3) -> float:
	if not id in WET:return 0.
	var height:=p.y
	if id=="falls" and absf(absf(p.x)-41.)<6. and p.z>=(-64. if p.x<0. else -78.) and p.z<=194. and height>=226.:
		height-=226.
	if height<0.:return 0.
	return 1.-smoothstep(2.,17.,height)

static func cascade(id:String,p:Vector3) -> float:
	if id=="eldorado":
		var cliff:=Vector3(648.,clampf(p.y,0.,226.),clampf(p.z,-1168.,-912.))
		var dist:=p.distance_to(cliff)
		# The two shortcut mouths also pass through falling water.
		for lip:Vector3 in preload("res://course.gd").CUTS.values():dist=minf(dist,p.distance_to(lip))
		return 1.-smoothstep(24.,152.,dist)
	if id=="fjord":return 1.-smoothstep(35.,208.,p.distance_to(Vector3(-389,91,-678)))
	return 0.
