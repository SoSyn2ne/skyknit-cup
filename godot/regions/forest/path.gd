extends RefCounted

# Two levels of the wood linked by a spiral village and a dive through living timber.
const NAMES := ["은방울 샘","뿌리 미로","새싹 오름","수관의 바다","공중 정원","매달린 마을","꽃가루 고개","나무 속 심장","연꽃 물길","버섯 골짜기","나비의 다리"]
const NODES := [
	Vector3(0,21,0), Vector3(0,22,-134), Vector3(0,22,-250),
	Vector3(0,22,-392), Vector3(0,24,-523), Vector3(58,64,-634),
	Vector3(186,121,-660), Vector3(322,202,-696), Vector3(366,272,-805),
	Vector3(325,297,-923), Vector3(201,325,-1003), Vector3(59,363,-997),
	Vector3(-73,312,-941), Vector3(-216,274,-973), Vector3(-350,295,-1014),
	Vector3(-447,344,-952), Vector3(-461,339,-836), Vector3(-420,305,-698),
	Vector3(-420,260,-615), Vector3(-420,151,-485), Vector3(-420,63,-370),
	Vector3(-367,48,-241), Vector3(-280,38,-134), Vector3(-285,22,10),
	Vector3(-276,24,131), Vector3(-148,38,216), Vector3(-37,36,182),
	Vector3(0,22,87)
]
const TIMING := [1,4,5,7,8,10,11,13,15,16,18,20,21,23,25,26,0]
const ZONES := [0,1,4,7,9,12,15,18,20,23,25]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 2:Vector3.FORWARD, 3:Vector3.FORWARD, 4:Vector3.FORWARD, 27:Vector3.FORWARD}
