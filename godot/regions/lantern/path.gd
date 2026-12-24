extends RefCounted

# A moonlit harbour opens into a high roofline and an optional lantern-lit passage over water.
const NAMES := ["초롱 포구","연화루","비취 월문","잉어 골목","세 누각","버들 수로","매화 고개","달시계 궁전","은하 장터","두물머리","학의 정원","구름 종탑","유등 행렬","달맞이 둑"]
const NODES := [
	Vector3(0,14,0), Vector3(0,14,-71), Vector3(0,13,-138),
	Vector3(0,12,-231), Vector3(0,13,-310), Vector3(23,28,-378),
	Vector3(87,37,-418), Vector3(127,22,-491), Vector3(107,19,-559),
	Vector3(33,47,-597), Vector3(-67,54,-602), Vector3(-169,54,-595),
	Vector3(-270,54,-602), Vector3(-364,43,-614), Vector3(-436,18,-672),
	Vector3(-432,35,-765), Vector3(-347,57,-834), Vector3(-221,102,-857),
	Vector3(-107,160,-919), Vector3(28,154,-931), Vector3(121,95,-867),
	Vector3(233,57,-843), Vector3(339,40,-803), Vector3(413,32,-724),
	Vector3(390,22,-637), Vector3(309,25,-609), Vector3(256,51,-542),
	Vector3(293,85,-447), Vector3(382,141,-388), Vector3(452,169,-283),
	Vector3(404,122,-174), Vector3(324,56,-162), Vector3(271,23,-113),
	Vector3(308,18,-25), Vector3(322,27,75), Vector3(249,38,140),
	Vector3(116,24,149), Vector3(28,15,114), Vector3(0,14,57)
]
const TIMING := [2,4,6,8,13,15,17,19,21,23,25,27,29,31,33,35,37,0]
const ZONES := [0,2,4,6,9,13,16,19,21,24,27,30,33,36]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3.FORWARD, 4:Vector3.FORWARD, 10:Vector3.LEFT, 11:Vector3.LEFT, 12:Vector3.LEFT, 38:Vector3.FORWARD}
