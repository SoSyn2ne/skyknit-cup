extends RefCounted

# The same arch is crossed north at 22 m and west at 161 m after circling the bell.
const NAMES := ["설원의 관문","거울 호수","푸른 빙하","백색 궁전","종탑 기단","종소리 나선","시계 꼭대기","눈꽃 마을","왕실 삼중교","전나무 계곡","성채 귀환"]
const NODES := [
	Vector3(0,22,0), Vector3(0,22,-146), Vector3(0,34,-233),
	Vector3(0,34,-367), Vector3(-51,19,-478), Vector3(-141,28,-561),
	Vector3(-183,45,-687), Vector3(-131,69,-810), Vector3(-12,92,-877),
	Vector3(120,109,-848), Vector3(235,110,-764), Vector3(255,109,-662),
	Vector3(201,133,-549), Vector3(247,162,-471), Vector3(346,187,-466),
	Vector3(412,207,-557), Vector3(369,227,-660), Vector3(246,251,-690),
	Vector3(170,267,-597), Vector3(195,266,-475), Vector3(299,242,-386),
	Vector3(391,191,-300), Vector3(349,172,-201), Vector3(204,163,-146),
	Vector3(0,161,-146), Vector3(-161,157,-137), Vector3(-251,95,-32),
	Vector3(-215,56,108), Vector3(-96,25,164), Vector3(0,22,93)
]
const TIMING := [1,4,5,7,9,11,12,14,16,18,20,21,23,24,26,28,0]
const ZONES := [0,1,4,7,10,13,17,20,23,26,29]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3.FORWARD, 23:Vector3.LEFT, 24:Vector3.LEFT, 29:Vector3.FORWARD}
