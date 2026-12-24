extends RefCounted

# Sail north, swing around the eastern skerry, then descend along the western shore.
const NAMES := ["용머리 항구","쌍돛 항로","물보라 절벽","고래 바위","두 까마귀","오로라 능선","하얀 급류","바람 고개","겨울 선착장","귀향 등대"]
const NODES := [
	Vector3(0,16,0), Vector3(0,18,-97), Vector3(0,29,-232),
	Vector3(0,29,-387), Vector3(48,42,-495), Vector3(179,64,-538),
	Vector3(311,42,-610), Vector3(364,50,-733), Vector3(297,97,-847),
	Vector3(188,145,-894), Vector3(89,218,-964), Vector3(-46,241,-1023),
	Vector3(-213,211,-1030), Vector3(-372,172,-965), Vector3(-471,138,-845),
	Vector3(-445,93,-697), Vector3(-316,65,-591), Vector3(-207,78,-566),
	Vector3(-136,122,-456), Vector3(-147,162,-326), Vector3(-224,145,-203),
	Vector3(-348,86,-111), Vector3(-413,43,25), Vector3(-355,26,157),
	Vector3(-215,21,213), Vector3(-86,18,180), Vector3(0,16,102)
]
const TIMING := [1,2,4,5,7,8,10,11,13,14,16,17,19,20,21,23,25,0]
const ZONES := [0,2,4,7,10,13,16,19,22,25]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3.FORWARD, 26:Vector3.FORWARD}
