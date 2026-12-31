extends RefCounted

# The west climb passes above the outbound avenue, then turns through the escapement.
const NAMES := ["노을 대로","천문시계","종소리 골목","구름 여울","황혼 특급","유리 지붕 역","서쪽 풍구","공중 공방","직조공 거리","하늘 계단","시계탑 전망대","해넘이 교각","태엽 심장부","별빛 진자","비행선 선착장","축제의 광장"]
const NODES := [
	Vector3(0,160,0), Vector3(0,160,-122), Vector3(0,160,-268),
	Vector3(7,148,-378), Vector3(77,110,-455), Vector3(106,76,-542),
	Vector3(70,77,-641), Vector3(-41,115,-693), Vector3(-154,146,-690),
	Vector3(-255,146,-690), Vector3(-351,152,-690), Vector3(-447,183,-646),
	Vector3(-493,233,-546), Vector3(-500,247,-455), Vector3(-445,235,-376),
	Vector3(-356,192,-367), Vector3(-273,167,-417), Vector3(-198,190,-379),
	Vector3(-186,244,-256), Vector3(-125,273,-151), Vector3(-32,293,-110),
	Vector3(78,277,-132), Vector3(167,244,-229), Vector3(237,192,-306),
	Vector3(329,183,-320), Vector3(411,198,-257), Vector3(439,214,-143),
	Vector3(439,214,-28), Vector3(439,214,94), Vector3(431,216,185),
	Vector3(368,208,279), Vector3(275,181,302), Vector3(176,149,267),
	Vector3(86,123,222), Vector3(17,141,151), Vector3(0,160,77)
]
const TIMING := [1,3,5,7,9,11,13,15,17,19,21,23,25,27,29,31,33,0]
const ZONES := [0,2,3,5,7,9,11,13,15,17,20,23,26,27,30,33]
const STRAIGHT := {
	0:Vector3.FORWARD,1:Vector3.FORWARD,2:Vector3.FORWARD,35:Vector3.FORWARD,
	8:Vector3.LEFT,9:Vector3.LEFT,10:Vector3.LEFT,
	26:Vector3.BACK,27:Vector3.BACK,28:Vector3.BACK
}
