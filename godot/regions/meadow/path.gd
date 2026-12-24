extends RefCounted

# A descent through the wheat, a ride up the lee slope, then a second pass above the rails.
const NAMES := ["황금 이삭","제분소 마을","제비 철교","하얀 과수원","해바라기 들","곡물 창고","종달새 골짜기","상승 기류","바람개비 능선","구름 열차","양치기 고개","꽃 수레 축제","밀빛 귀환"]
const NODES := [
	Vector3(0,64,0), Vector3(0,37,-89), Vector3(0,32,-162),
	Vector3(0,48,-265), Vector3(0,57,-362), Vector3(-28,48,-467),
	Vector3(-139,72,-533), Vector3(-246,102,-550), Vector3(-333,101,-627),
	Vector3(-305,56,-734), Vector3(-185,37,-779), Vector3(-92,61,-835),
	Vector3(-34,84,-930), Vector3(79,81,-985), Vector3(198,34,-941),
	Vector3(284,28,-880), Vector3(313,56,-781), Vector3(328,139,-692),
	Vector3(379,218,-629), Vector3(473,251,-583), Vector3(522,239,-496),
	Vector3(468,227,-398), Vector3(341,220,-362), Vector3(220,219,-357),
	Vector3(138,181,-251), Vector3(204,136,-147), Vector3(353,108,-104),
	Vector3(422,64,-11), Vector3(407,39,100), Vector3(301,58,176),
	Vector3(191,108,134), Vector3(105,111,115), Vector3(32,96,116),
	Vector3(0,75,68)
]
const TIMING := [2,4,6,8,10,12,14,15,17,19,20,22,24,26,28,30,32,0]
const ZONES := [0,2,4,6,9,11,14,16,19,21,24,27,30]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3.FORWARD, 4:Vector3.FORWARD, 22:Vector3.LEFT, 23:Vector3.LEFT, 33:Vector3.FORWARD}
