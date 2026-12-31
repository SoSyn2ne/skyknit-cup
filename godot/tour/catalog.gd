extends RefCounted

# Only geometry descriptions live here. Heavy scenes and audio are opened on selection.
const BOOK := {
	"eldorado": {
		"title":"엘도라도", "world":"res://landscape.gd", "music":"res://art/sunrise.ogg",
		"thermals":[Vector4(1120,1170,1260,1300)], "water":true,
		"challenge":"지름길 한 곳 통과", "target":86., "wind":[Vector4(653,0,0,8),Vector4(698,0,0,8),Vector4(743,0,0,8)],
		"goal":"exit", "clearance":30.,
	},
	"lava": {
		"title":"용암 왕국", "world":"res://cinder/kingdom.gd", "music":"res://art/cinder/fireflight.ogg",
		"path":preload("res://cinder/path.gd"), "thermals":[Vector4(616,703,934,1000)],
		"challenge":"낭떠러지부터 고룡 출구까지 무복귀", "target":84., "wind":[Vector4(760,0,0,8),Vector4(810,0,0,8),Vector4(860,0,0,8)],
		"goal":"clean", "clean_gates":[8,13],
	},
	"frost": {
		"title":"서리 성채", "world":"res://regions/frost/world.gd", "music":"res://art/score/frost.ogg",
		"path":preload("res://regions/frost/path.gd"), "radius":28., "horizon":3550., "pitch":.172,
		"challenge":"호수 위 낮은 얼음 아치 3개 통과", "target":88., "goal":"chain", "channel":true, "runout":32.,
		"wind":[Vector4(232,0,-26,6),Vector4(293,0,-26,6),Vector4(354,0,-26,6)],
	},
	"fjord": {
		"title":"바이킹 군도", "world":"res://regions/fjord/world.gd", "music":"res://art/score/fjord.ogg",
		"path":preload("res://regions/fjord/path.gd"), "radius":29., "horizon":3800., "water":true, "pitch":.202,
		"challenge":"두 배 사이 고도 4~14m 유지", "target":86., "goal":"lane",
		"channel":true, "approach":85., "runout":20., "lane":Vector3(8,4,14),
		"wind":[Vector4(256,0,-20,6),Vector4(310,0,-20,6),Vector4(364,0,-20,6)],
	},
	"forest": {
		"title":"엘프 숲", "world":"res://regions/forest/world.gd", "music":"res://art/score/forest.ogg",
		"path":preload("res://regions/forest/path.gd"), "radius":28., "horizon":2850., "pitch":.258,
		"challenge":"뿌리 사이 좌우 표식 3개 잇기", "target":81., "goal":"chain", "channel":true, "approach":81.,
		"wind":[Vector4(215,-12,-3,7),Vector4(334,12,-3,7),Vector4(453,-12,-3,7)],
	},
	"falls": {
		"title":"폭포 협곡", "world":"res://regions/falls/world.gd", "music":"res://art/score/falls.ogg",
		"path":preload("res://regions/falls/path.gd"), "radius":29., "horizon":3630., "water":true, "pitch":.01,
		"challenge":"오른쪽 폭포 뒤 회랑 통과", "goal":"corridor", "target":82.,
		"channel":true, "approach":176., "runout":0.,
		"wind":[Vector4(610,52,-5,9),Vector4(713,68,-3,9),Vector4(815,53,-2,9)],
		"hall":AABB(Vector3(-13,13,-746),Vector3(36,48,195)),
	},
	"dunes": {
		"title":"별모래 사막", "world":"res://regions/dunes/world.gd", "music":"res://art/score/dunes.ogg",
		"path":preload("res://regions/dunes/path.gd"), "radius":29., "horizon":4080., "water":false, "pitch":.022,
		"challenge":"천문의 고리 두 개의 중심 통과", "goal":"orbits", "target":80.,
		"channel":true, "approach":141., "runout":0.,
		"wind":[Vector4(277,0,10,8.25),Vector4(410,-22,25,10),Vector4(474,-22,25,10)],
		"tilt":[Vector3(18,-17,19),Vector3(-16,24,-21)],
	},
	"meadow": {
		"title":"바람개비 구릉", "world":"res://regions/meadow/world.gd", "music":"res://art/score/meadow.ogg",
		"path":preload("res://regions/meadow/path.gd"), "radius":28., "horizon":4130., "pitch":.215,
		"challenge":"부스트 없이 상승 기류로 능선 표식 통과", "goal":"soar", "target":81.,
		"thermals":[Vector4(1650,1710,2018,2140)], "lift":Vector3(1650,2058,187),
		"channel":true, "approach":97., "runout":10.,
		"wind":[Vector4(1701,14,-3,8),Vector4(1915,-12,9,8),Vector4(2058,-21,16,10)],
	},
	"lantern": {
		"title":"달빛 연등 도시", "world":"res://regions/lantern/world.gd", "music":"res://art/score/lantern.ogg",
		"path":preload("res://regions/lantern/path.gd"), "radius":28., "horizon":3710., "water":true, "pitch":.245,
		"challenge":"연등 누각 안쪽 3곳 연속 통과", "goal":"chain", "target":83.,
		"channel":true, "approach":125., "runout":16.,
		"sluice":Vector4(748,1070,23,16),
		"wind":[Vector4(811,0,-41,9),Vector4(913,0,-41,9),Vector4(1015,0,-41,9)],
	},
	"whale": {
		"title":"천공 고래섬", "world":"res://regions/whale/world.gd", "music":"res://art/score/whale.ogg",
		"path":preload("res://regions/whale/path.gd"), "radius":32., "horizon":4260., "pitch":.192,
		"challenge":"상승 · 선회 · 급강하 표식 연속 통과", "goal":"chain", "target":73.,
		"channel":true, "approach":116., "runout":12.,
		"thermals":[Vector4(1960,2050,2190,2290)],
		"wind":[Vector4(2148,16,12,9),Vector4(2356,24,0,10),Vector4(2655,11,-17,9)],
	},
	"coral": {
		"title":"산호 용궁", "world":"res://regions/coral/world.gd", "music":"res://art/score/coral.ogg",
		"path":preload("res://regions/coral/path.gd"), "radius":28., "horizon":3620., "pitch":.215, "water":true,
		"challenge":"용궁 표식 3개 잇기 · 낮게 두 번, 높게 한 번", "goal":"chain", "target":82.,
		"channel":true, "approach":109., "runout":14.,
		"thermals":[Vector4(1540,1620,1780,1840)],
		"wind":[Vector4(255,13,-12,8),Vector4(392,-12,-19,8),Vector4(539,0,17,9)],
	},
	"clockwork": {
		"title":"노을 시계도시", "world":"res://regions/clockwork/world.gd", "music":"res://art/score/clockwork.ogg",
		"path":preload("res://regions/clockwork/path.gd"), "radius":30., "horizon":3780., "pitch":.288,
		"challenge":"7초 안에 시계 표식 3개 잇기", "goal":"chime", "window":7., "target":82.,
		"channel":true, "approach":108., "runout":12.,
		"thermals":[Vector4(1760,1850,2000,2100)],
		"wind":[Vector4(166,-12,-5,8),Vector4(316,12,8,9),Vector4(555,-12,-7,9)],
	},
}

static func ids() -> Array:
	return BOOK.keys()

static func next(id: String, step: int) -> String:
	var list := ids()
	return list[posmod(list.find(id) + step, list.size())]

static func option(args, flag: String, fallback: String) -> String:
	var i: int = args.find(flag)
	if i < 0 or i+1 >= args.size(): return fallback
	return args[i+1]

static func requested(args) -> String:
	var default_id := "eldorado" if "--eldorado" in args else "lava"
	if "--lava" in args: default_id = "lava"
	var selected := option(args, "--course", default_id)
	return selected if BOOK.has(selected) else default_id
