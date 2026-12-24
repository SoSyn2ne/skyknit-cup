extends RefCounted

# From the copper market across the star dunes, then south below the sky library.
const NAMES := ["순례자의 탑","황동 천문의","푸른 별모래","여우 바위틈","바람 궁륭","혜성의 문","서고 계단","지하 관측소","빛 우물","유리 정원","낙타 상단"]
const NODES := [
	Vector3(0,108,0), Vector3(0,76,-98), Vector3(0,66,-182),
	Vector3(0,105,-282), Vector3(22,94,-391), Vector3(22,94,-455),
	Vector3(0,110,-574), Vector3(-60,89,-668), Vector3(-210,52,-732),
	Vector3(-278,78,-858), Vector3(-241,131,-980), Vector3(-136,155,-1042),
	Vector3(8,115,-1005), Vector3(138,89,-943), Vector3(242,69,-990),
	Vector3(358,131,-1019), Vector3(464,153,-902), Vector3(434,108,-771),
	Vector3(349,69,-693), Vector3(326,39,-606), Vector3(326,32,-488),
	Vector3(326,34,-376), Vector3(326,45,-269), Vector3(326,82,-146),
	Vector3(387,152,-46), Vector3(441,179,73), Vector3(372,153,200),
	Vector3(226,128,258), Vector3(100,83,243), Vector3(12,86,172),
	Vector3(0,107,90)
]
const TIMING := [1,3,6,8,9,11,12,14,16,18,20,21,23,25,27,28,30,0]
const ZONES := [0,2,6,8,11,14,17,19,22,24,27]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3.FORWARD, 4:Vector3.FORWARD, 5:Vector3.FORWARD, 19:Vector3.BACK, 20:Vector3.BACK, 21:Vector3.BACK, 22:Vector3.BACK, 30:Vector3.FORWARD}
