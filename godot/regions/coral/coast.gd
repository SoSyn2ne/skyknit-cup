extends RefCounted

# Centres, footprint radii and rim elevation in metres. coral_lagoon.py reads
# this same list when it cuts the indented coastline and the tidal terraces.
const HEADLANDS := [
	# Two stepped sides of the royal approach.
	[-116,-58,40,88,39],[-159,-154,78,81,84],[-154,-259,86,84,69],
	[-230,-312,81,64,111],[-298,-190,91,155,141],[-285,-447,68,175,76],
	[140,-96,63,77,46],[178,-218,99,102,75],[272,-243,54,113,44],
	[244,-377,37,116,51],[103,-285,34,31,26],[-90,-173,35,33,33],
	# A round bay at the far end of the processional gallery.
	[-143,-541,87,51,54],[-242,-604,89,34,91],[-366,-645,65,161,107],
	[-440,-840,102,179,145],[-349,-1056,71,78,65],[-256,-1115,70,58,41],
	[-150,-815,47,64,29],[15,-793,104,80,101],[118,-665,70,104,76],
	# The fossil arch opens between the two halves of a collapsed reef.
	[-38,-1168,140,86,73],[105,-1140,89,65,39],[71,-895,72,38,30],
	[273,-1171,94,80,93],[410,-1062,74,122,118],[560,-1116,129,165,168],
	# Steep islands around the high run, then the port below.
	[291,-758,47,89,83],[460,-758,92,65,73],[530,-720,120,53,38],
	[706,-1026,82,97,98],[835,-838,58,156,161],[829,-660,72,89,72],
	[722,-460,165,92,51],[550,-445,85,59,68],[305,-579,34,38,47],
	# Outer edge of the aqueduct and the last fishing village.
	[654,-242,76,161,82],[659,-1,82,114,55],[423,350,98,62,43],
	[288,401,141,56,80],[102,361,85,67,31],[-84,227,80,86,56],
	[-173,111,76,182,82],[304,-41,88,83,60],[164,35,67,51,26],
]

static func blocked(p:Vector3) -> bool:
	for rock in HEADLANDS:
		if p.y > rock[4]: continue
		var delta:=Vector2((p.x-rock[0])/rock[2],(p.z-rock[1])/rock[3])
		if delta.length_squared()<.73-.24*p.y/rock[4]:return true
	return false
