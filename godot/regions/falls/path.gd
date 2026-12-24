extends RefCounted

# The river makes a westward bow; a hidden passage cuts through the curtain.
const NAMES := ["제비 수로교","비단 물안개","물장막 갈림길","푸른 물굽이","절벽의 정원","바람 분수","비취 수문","비늘 소용돌이","절벽 마을","귀환 수로"]
const NODES := [
	Vector3(0,242,0), Vector3(0,235,-106), Vector3(0,166,-237),
	Vector3(0,73,-353), Vector3(-17,48,-469), Vector3(-48,43,-548),
	Vector3(-64,39,-648), Vector3(-48,37,-745), Vector3(-17,34,-829),
	Vector3(0,30,-944), Vector3(-52,27,-1069), Vector3(-196,25,-1130),
	Vector3(-340,21,-1041), Vector3(-378,28,-884), Vector3(-295,73,-743),
	Vector3(-273,142,-624), Vector3(-369,212,-530), Vector3(-512,238,-561),
	Vector3(-581,161,-489), Vector3(-607,103,-346), Vector3(-562,64,-228),
	Vector3(-428,38,-158), Vector3(-312,54,-71), Vector3(-280,141,93),
	Vector3(-301,214,217), Vector3(-205,265,298), Vector3(-60,251,268),
	Vector3(0,250,169), Vector3(0,244,85)
]
const TIMING := [1,2,3,9,10,11,13,14,16,17,18,20,21,22,23,25,27,0]
const ZONES := [0,2,4,9,12,15,17,19,22,25]
const STRAIGHT := {0:Vector3.FORWARD, 1:Vector3.FORWARD, 27:Vector3.FORWARD, 28:Vector3.FORWARD}
