extends RefCounted

# Locations are in metres. The route enters the gatehouse heading north and
# flies due south through the skull and the fossil arcade.
const NAMES := ["흑요석 성채","장인의 다리","불꽃 계단","태양 분화구","재의 낭떠러지","고룡의 턱","검은 바늘숲","용암 제련소","귀환의 문"]
const NODES := [
	Vector3(0,22,0), Vector3(0,23,-118), Vector3(0,24,-266),
	Vector3(-58,29,-430), Vector3(-38,43,-585), Vector3(46,84,-700),
	Vector3(88,160,-803), Vector3(127,251,-912), Vector3(151,304,-995),
	Vector3(145,271,-1100), Vector3(220,279,-1192), Vector3(359,291,-1248),
	Vector3(480,251,-1207), Vector3(600,98,-1102), Vector3(676,44,-936),
	Vector3(710,37,-765), Vector3(698,37,-610), Vector3(698,36,-470),
	Vector3(640,29,-298), Vector3(533,47,-168), Vector3(576,60,0),
	Vector3(490,34,136), Vector3(370,25,226), Vector3(210,21,245),
	Vector3(62,22,186), Vector3(0,22,101)
]
const TIMING := [1,2,3,4,6,8,10,12,13,14,16,17,18,19,20,22,24,0]
const ZONES := [0,2,4,8,12,15,18,20,24]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 16:Vector3.BACK, 17:Vector3.BACK}
