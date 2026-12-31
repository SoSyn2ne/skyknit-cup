extends RefCounted

# Skim the pearl colonnade, climb over the aqueduct and dive back into the lee.
const NAMES := ["진주 해협","소라 수로","산호 용궁","흰 물보라","거문산호","감청 만","쌍가오리 여울","조개 바위문","해신의 오름길","구름 등대","바다의 계단","숨은 포구","유리 물길","산호 수로교","진주 어시장","귀환의 돛"]
const NODES := [
	Vector3(0,11,0), Vector3(0,11,-88), Vector3(0,14,-173),
	Vector3(0,23,-287), Vector3(0,28,-410), Vector3(0,28,-521),
	Vector3(-14,36,-607), Vector3(-76,53,-670), Vector3(-176,69,-698),
	Vector3(-250,63,-765), Vector3(-274,49,-866), Vector3(-224,22,-960),
	Vector3(-113,12,-996), Vector3(5,12,-996), Vector3(124,12,-996),
	Vector3(230,27,-986), Vector3(302,68,-930), Vector3(370,124,-847),
	Vector3(472,149,-828), Vector3(562,141,-864), Vector3(645,117,-836),
	Vector3(683,86,-752), Vector3(638,43,-641), Vector3(530,14,-572),
	Vector3(434,11,-563), Vector3(358,22,-505), Vector3(360,43,-404),
	Vector3(444,69,-292), Vector3(491,85,-184), Vector3(478,64,-45),
	Vector3(413,42,57), Vector3(329,31,132), Vector3(224,22,189),
	Vector3(100,15,176), Vector3(17,11,122), Vector3(0,11,61)
]
const TIMING := [2,4,6,8,10,12,14,16,18,20,22,24,26,28,30,32,34,0]
const ZONES := [0,2,3,5,7,9,11,13,15,17,20,22,24,26,29,32]
const STRAIGHT := {0:Vector3.FORWARD,1:Vector3.FORWARD,4:Vector3.FORWARD,5:Vector3.FORWARD,12:Vector3.RIGHT,13:Vector3.RIGHT,14:Vector3.RIGHT,35:Vector3.FORWARD}
