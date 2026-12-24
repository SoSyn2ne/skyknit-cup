extends RefCounted

# Race from the sky whale to the eye of the storm, then follow the bells home.
const NAMES := ["하늘고래","바람 하프","새벽 날개문","뿌리 정원","산호 동굴","바람 향로","조개 궁전","은비 골짜기","구름 요새","번개 사다리","폭풍마루","태풍의 눈","빛의 낙하","구름 터널","천공 선착장","귀환의 종"]
const NODES := [
	Vector3(0,210,0), Vector3(0,210,-74), Vector3(0,210,-151),
	Vector3(0,220,-244), Vector3(0,255,-330), Vector3(0,297,-432),
	Vector3(-23,312,-506), Vector3(-97,310,-538), Vector3(-191,255,-524),
	Vector3(-263,180,-476), Vector3(-325,143,-508), Vector3(-369,137,-588),
	Vector3(-347,167,-678), Vector3(-241,218,-760), Vector3(-143,208,-814),
	Vector3(-31,154,-842), Vector3(87,169,-846), Vector3(176,229,-787),
	Vector3(247,282,-746), Vector3(338,308,-764), Vector3(439,351,-786),
	Vector3(545,409,-758), Vector3(621,459,-681), Vector3(628,479,-587),
	Vector3(577,452,-513), Vector3(470,359,-476), Vector3(365,250,-425),
	Vector3(314,167,-344), Vector3(347,112,-250), Vector3(399,139,-152),
	Vector3(394,176,-31), Vector3(316,231,78), Vector3(206,246,121),
	Vector3(90,220,137), Vector3(16,210,112), Vector3(0,210,58)
]
const TIMING := [2,4,5,7,9,11,13,15,17,19,21,23,25,27,29,31,33,0]
const ZONES := [0,2,4,6,9,11,13,15,17,19,21,23,25,27,30,33]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3(0,0.241,-0.97052512), 4:Vector3(0,0.369,-0.92942939), 5:Vector3(0,0.26,-0.96560862), 35:Vector3.FORWARD}
