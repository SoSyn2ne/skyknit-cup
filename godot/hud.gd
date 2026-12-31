extends Control

const Course = preload("res://course.gd")
const GOLD := Color("ffda80")
const PAPER := Color("fff8e2")
const INK := Color("0a2227")
const FADE := Color(.015,.058,.067,.90)
var font: Font
var race: Course
var host
var target := Vector2.ZERO
var notice := ""
var fade := 0.
var remaining := 0.0
var delta_time := 0.
var reduced_motion := false
var map_line := PackedVector2Array()

func _ready() -> void:
	if OS.has_feature("web"):
		# Browser sandboxes cannot enumerate the user's installed fonts.
		var bundled := FontFile.new()
		bundled.data = FileAccess.get_file_as_bytes("res://".path_join("NanumGothic-Bold.ttf"))
		bundled.fallbacks = [ThemeDB.fallback_font]
		font = bundled
	else:
		var system := SystemFont.new()
		system.font_names = PackedStringArray(["Malgun Gothic","Noto Sans CJK KR","Apple SD Gothic Neo"])
		system.font_weight = 700
		font = system
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)

func flash(message: String) -> void:
	notice = message
	remaining = 1.35

func label(at: Vector2, message: String, px: int, color := PAPER) -> void:
	draw_string_outline(font,at,message,HORIZONTAL_ALIGNMENT_LEFT,-1,px,3,Color(INK,.76))
	draw_string(font,at,message,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func centered(at: Vector2, message: String, px: int, color := PAPER) -> void:
	var width := font.get_string_size(message,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	var start := (at-Vector2(width*.5,0)).round()
	draw_string_outline(font,start,message,HORIZONTAL_ALIGNMENT_LEFT,-1,px,5,Color(INK,.87))
	label(start,message,px,color)

static func stamp(seconds: float) -> String:
	var cs := maxi(0,roundi(seconds*100.))
	return "%02d:%02d.%02d" % [floori(cs/6000.),floori(cs/100.)%60,cs%100]

func _draw() -> void:
	if race == null: return
	if host.victory.visible:
		celebration()
		return
	if host.dressing:
		workshop()
		return
	if not race.running or race.paused:
		menu()
		return
	if fade > 0.: draw_rect(Rect2(Vector2.ZERO,size), Color(.94,.84,.59,fade*.93))
	instruments()
	minimap()
	var mid := size.x*.5
	if race.countdown > 0. or race.elapsed < .78:
		var callout := str(ceili(race.countdown)) if race.countdown > 0. else "GO"
		centered(Vector2(mid,size.y*.36),callout,92,GOLD)
		if race.countdown > 0.:
			centered(Vector2(mid,size.y*.36+44),"출발 직전   "+host.pad.cap("SPACE")+"   스타트 부스트",19)
		elif race.launch > 0.:
			centered(Vector2(mid,size.y*.36+44),"스타트 부스트",23)
		return
	waypoint()
	drift_cue(Vector2(mid,size.y-65.))
	if race.wrong_way:
		centered(Vector2(mid,size.y*.18),"역주행",29,GOLD)
	elif remaining > 0.:
		centered(Vector2(mid,size.y*.18),notice,22)
	elif race.shortcut:
		centered(Vector2(mid,size.y*.18),"지름길",20,GOLD)
	elif race.route.id == "eldorado" and race.index in race.CUTS and race.route.gates[race.index]-race.distance > 95.:
		var hint := "오른쪽 폭포 뒤   ·   지름길" if race.index == 1 else "왼쪽 돌문   ·   지름길"
		centered(Vector2(mid,size.y*.18),hint,18)

func workshop() -> void:
	var width := size.x*.53
	draw_polygon(PackedVector2Array([Vector2.ZERO,Vector2(width,0),Vector2(width,size.y),Vector2(0,size.y)]),
		PackedColorArray([FADE,Color(FADE,0),Color(FADE,0),FADE]))
	var at := size.y*.5
	var idx: int = host.Profile.GUARDIANS.find(host.body.id)
	label(Vector2(69,at-178),"수호수 선택        %02d  /  %02d" % [idx+1,host.Profile.GUARDIANS.size()],18,GOLD)
	label(Vector2(65,at-107),host.body.NAMES[host.body.id],55)
	label(Vector2(69,at-59),"←  →   수호수 변경       "+host.pad.cap("TAB")+"   "+("정면 보기" if host.rear_view else "비행 자세"),18)
	var items := ["바람 고글","축제 리본","별빛 날개 무늬"]
	for i in 3:
		var active: bool = bool(host.body.gear & (1<<i))
		var unlocked: bool = bool(host.profile.unlocked_gear() & (1<<i))
		var y := at+24+i*43
		label(Vector2(69,y),host.pad.cap(str(i+1))+"     "+items[i],21,PAPER)
		var status := ("착용 중" if active else "착용") if unlocked else "별 %d개 필요"%((i+1)*10)
		label(Vector2(314,y),status,17,GOLD if active else Color("c6ddde"))
	label(Vector2(69,at+196),host.pad.cap("ENTER")+"   적용           "+host.pad.cap("ESC")+"   취소",21,GOLD)

func star(at:Vector2, radius:float, on:bool, highlight:=false) -> void:
	var shape := PackedVector2Array()
	for i in 10:
		shape.append(at + Vector2.UP.rotated(i*PI*.2)*radius*(.51 if i%2 else 1.))
	draw_colored_polygon(shape,GOLD if on else Color(INK,.6))
	shape.append(shape[0])
	draw_polyline(shape,PAPER if highlight else (GOLD if on else Color("a6babc")),1.8,true)
	if highlight: draw_arc(at,radius*1.34,0,TAU,32,Color(GOLD,.36),2,true)

func command(at:Vector2, key:String, caption:String, main:=false) -> void:
	key=host.pad.cap(key,race.paused)
	var width := maxf(34.,font.get_string_size(key,HORIZONTAL_ALIGNMENT_LEFT,-1,16).x+18.)
	var shape := Rect2(at.x,at.y-25,width,34)
	draw_rect(shape,GOLD if main else Color(INK,.82))
	if not main: draw_rect(shape,Color(PAPER,.6),false,1.2)
	draw_string(font,at,key,HORIZONTAL_ALIGNMENT_CENTER,width,16,INK if main else PAPER)
	label(at+Vector2(width+12,0),caption,20 if main else 18,GOLD if main else PAPER)

func band(up:bool, depth:float) -> void:
	var a := 0. if up else size.y
	var b := a+(depth if up else -depth)
	draw_polygon(PackedVector2Array([Vector2(0,a),Vector2(size.x,a),Vector2(size.x,b),Vector2(0,b)]),
		PackedColorArray([Color(FADE,.99),Color(FADE,.99),Color(FADE,0),Color(FADE,0)]))

func launch_button(at:Vector2) -> void:
	var face:=StyleBoxFlat.new()
	face.bg_color=GOLD
	face.set_corner_radius_all(10)
	draw_style_box(face,Rect2(at,Vector2(230,76)))
	var key:String=host.pad.cap("ENTER")
	var key_width:=font.get_string_size(key,HORIZONTAL_ALIGNMENT_LEFT,-1,18).x+24.
	var offset:=at+Vector2(roundf((230.-key_width-76.)*.5),21)
	draw_rect(Rect2(offset,Vector2(key_width,34)),Color(INK,.56),false,1.5,true)
	draw_string(font,offset+Vector2(0,24),key,HORIZONTAL_ALIGNMENT_CENTER,key_width,18,INK)
	draw_string(font,offset+Vector2(key_width+18,28),"출발",HORIZONTAL_ALIGNMENT_LEFT,-1,28,INK)

func objectives(at:Vector2) -> void:
	var done: int = host.profile.stars(race.route.id)
	var required := ["완주",race.route.spec.challenge,stamp(race.route.spec.target)+" 이내 완주"]
	for i in 3:
		var place := at+Vector2(0,i*36.)
		var flag := 1<<i
		var earned := bool(done & flag)
		var fresh := bool(host.awarded & flag)
		star(place,13.,earned,fresh)
		label(place+Vector2(28,7),required[i],18,GOLD if earned else PAPER)

func celebration() -> void:
	var film=host.victory
	var t:float=film.seconds
	var w:=size.x
	var h:=size.y
	var middle:=w*.5
	band(true,292.)
	band(false,325.)
	if not reduced_motion:
		# Drifting foil stays clear of the three faces and the gallery.
		for n in 76:
			var age:=fposmod(t*(.119+.008*(n%8))+n*.317,1.)
			var x:=fposmod(w*.382*n+sin(t+n*.7)*27.,w)
			var y:=age*(h-148.)
			if y>h*.24 and y<h*.64 and minf(absf(x-middle),absf(absf(x-middle)-w*.29))<w*.091:continue
			var u:=Vector2(cos(n+t*2.8)*2.4,4.1).rotated(n*3.1+t*.76)
			var ink:Color=[GOLD,PAPER,Color("7ce5d1")][n%3]
			draw_line(Vector2(x,y)-u,Vector2(x,y)+u,Color(ink,.75*sin(PI*age)),2.42,true)
	var total:int=film.collected(host.profile)
	var courses_count:int=film.course_count
	var max_stars:int=courses_count*3
	var headline:="월드 투어 완주"
	var sky_label:="열 곳의 하늘" if courses_count==10 else "%d곳의 하늘"%courses_count
	centered(Vector2(middle,64),"드래곤 레이스      ·      "+sky_label,19,GOLD)
	centered(Vector2(middle,134),headline,54)
	for i in [-1,1]:
		var a:=middle+float(i)*218.
		star(Vector2(a,112),20.,true,true)
		draw_line(Vector2(a+i*35.,112),Vector2(a+i*124.,112),Color(GOLD,.57),1.3,true)
	centered(Vector2(middle,179),"별 %d개를 모두 모았습니다"%max_stars if total==max_stars else "모은 별   %d  /  %d"%[total,max_stars],23,GOLD)
	var width:=minf(167.,(w-93.)/float(courses_count))
	var top:=h-114.-width*.55
	var focus:=mini(courses_count-1,int(maxf(0.,t-.83)*film.CARDS_PER_SECOND))
	for i in courses_count:
		var id:String=host.Profile.IDS[i]
		var x:=middle+width*(i-(courses_count-1)*.5)
		var chosen:=not reduced_motion and focus==i
		var rect:=Rect2(x-width*.5+3.,top-(9. if chosen else 0.),width-6.,(width-6.)*.5625)
		draw_rect(rect.grow(1.8),GOLD if chosen else Color(INK,.73))
		if film.photos.size()==courses_count:
			draw_texture_rect(film.photos[i],rect,false,Color.WHITE if chosen or reduced_motion else Color(.86,.86,.86))
		centered(Vector2(x,rect.end.y+24.),Course.Route.Catalog.BOOK[id].title,15,GOLD if chosen else PAPER)
		for j in 3:star(Vector2(x+18.*(j-1),rect.end.y+43.),7.45,(host.profile.stars(id)&(1<<j))!=0)
	if not host.phone:centered(Vector2(middle,h-24.),host.pad.cap("ENTER")+"    결과 보기" if race.finished else host.pad.cap("ESC")+"    코스 선택으로",16)

func menu() -> void:
	if host.web and not race.paused and not race.finished:return
	var w := size.x
	var h := size.y
	var tour := race.touring
	var mode := "월드 투어" if tour else ("자유 비행   ·   3랩" if race.laps==3 else "자유 비행   ·   1랩")
	var best := stamp(race.best) if race.best>0. else "첫 도전"
	var record := "최고 기록    "+best if race.best>0. else best
	var x := 62.
	band(false,372.)
	band(true,153.)
	if race.paused:
		label(Vector2(x,62),race.route.title+"      "+mode,21,GOLD)
		var hint:="W S  상승·하강     A D  선회     SPACE  부스트     SHIFT  감속·드리프트"
		if host.pad.active:
			hint="왼쪽 스틱  비행      %s  부스트      %s  감속·드리프트"%[host.pad.cap("RT"),host.pad.cap("LT")]
		label(Vector2(x,102),hint,17)
		label(Vector2(x,h-180),"%d / %d 랩     %s" % [race.lap,race.laps,stamp(race.elapsed)],21,GOLD)
		label(Vector2(x-4,h-110),"일시정지",54)
		command(Vector2(x,h-50),"ESC","계속",true)
		command(Vector2(255,h-50),"R","다시 시작")
		command(Vector2(453,h-50),"BACKSPACE","코스 선택")
		command(Vector2(744,h-50),"V","속도 효과 "+("줄임" if reduced_motion else "기본"))
		command(Vector2(987,h-50),"M","소리 "+("끔" if host.music.volume_db < -60. else "켬"))
		command(Vector2(1165,h-50),"F11","전체 화면")
		return
	if race.finished:
		var head := "최고 기록 경신" if race.record else "완주"
		label(Vector2(x,62),race.route.title+"      "+mode,21,GOLD)
		label(Vector2(x,h-190),head+"     ·     "+record,19,GOLD)
		label(Vector2(x-4,h-111),stamp(race.elapsed),60)
		var recap := "복귀 %d회" % race.recoveries
		if race.route.id=="eldorado": recap = "지름길 %d회    "%race.cuts + recap
		if host.pace.worst_sector>=0:
			recap = "다음 도전    "+race.route.names[host.pace.worst_sector]+"   +%.2f초"%host.pace.worst
		elif not host.pace.available(): recap += "     ·     첫 구간 기록"
		label(Vector2(469,h-114),recap,18)
		if race.drift.count: label(Vector2(469,h-202 if tour else h-159),drift_recap(),19,GOLD)
		if tour:
			objectives(Vector2(w-427,h-193))
			if host.new_gear:
				var name_gear: String = {1:"바람 고글",2:"축제 리본",4:"별빛 날개 무늬"}[host.new_gear]
				label(Vector2(469,h-159),name_gear+" 잠금 해제   ·   "+host.pad.cap("C")+"   착용",19,GOLD)
			else:
				var n := int(bool(host.awarded&1))+int(bool(host.awarded&2))+int(bool(host.awarded&4))
				label(Vector2(469,h-159),"새로 얻은 별   %d개"%n if n else "이전 별 유지",19,GOLD)
		else:
			for i in race.lap_times.size():
				label(Vector2(w-344,h-190+i*35.),"%d랩       %s"%[i+1,stamp(race.lap_times[i])],19,GOLD if race.lap_times[i]==race.lap_times.min() else PAPER)
		command(Vector2(x,h-48),"ENTER","다음 지역" if host.can_advance() else "재도전",true)
		command(Vector2(321,h-48),"R","재도전" if host.can_advance() else "즉시 재시작")
		command(Vector2(526,h-48),"ESC","코스 선택")
		command(Vector2(734,h-48),"C","수호수")
	else:
		command(Vector2(x,64),"C","수호수")
		command(Vector2(x+155,64),"T","자유 비행" if tour else "월드 투어")
		if not tour:command(Vector2(x+345,64),"TAB","랩 전환")
		if host.pace.available() or not host.profile.ghost_enabled:
			command(Vector2(x+345 if tour else x+485,64),"G","고스트 "+("켬" if host.profile.ghost_enabled else "끔"))
		var info:=mode
		if race.best>0.:info+="      최고 "+best
		label(Vector2(x,h-145),info,21,GOLD)
		label(Vector2(x-4,h-64),race.route.title,57)
		var title_width:=font.get_string_size(race.route.title,HORIZONTAL_ALIGNMENT_LEFT,-1,57).x
		command(Vector2(x+title_width+29,h-77),"←  →","코스 선택")
		if tour:
			objectives(Vector2(w-763,h-146))
		launch_button(Vector2(w-292,h-126))
	if not host.saved:
		var failed:=PackedStringArray()
		if not host.profile_saved:failed.append("투어 설정")
		if not race.record_saved:failed.append("기록")
		if not host.pace.ghost_saved:failed.append("고스트")
		centered(Vector2(w*.5,119),"저장 확인 필요   ·   "+", ".join(failed),19,Color("ffac80"))
	if host.victory.can_replay(host.profile):command(Vector2(w-433,64),"J","엔딩 다시 보기")
	star(Vector2(w-201,54),15.,true)
	label(Vector2(w-171,62),"%d / %d"%[host.profile.total(),host.Profile.IDS.size()*3],24,GOLD)

func challenge_cue() -> String:
	var win := race.goals.skill
	var cue:String = race.route.spec.challenge
	if not win and race.route.spec.goal=="lane":
		var height:=race.goals.lane_cue(race)
		if not height.is_empty():cue=height
	if not win and race.route.spec.goal=="clean" and race.goals.failed:
		cue="복귀 발생   ·   완주 가능"
	if not win and race.route.spec.goal=="chime":
		if race.goals.failed:cue="도전 실패   ·   완주 가능"
		elif race.goals.deadline>=0.:
			cue="시계 표식 %d/3   ·   %.1f초 남음"%[race.goals.chain,maxf(0.,race.goals.deadline-race.elapsed)]
	if not win and race.route.spec.goal == "soar":
		var band:Vector3 = race.route.spec.lift
		if race.distance>=band.x-125. and race.distance<band.x:
			cue = "곧 상승 기류   ·   부스트를 놓으세요"
		elif race.goals.in_zone:
			cue = "기류를 타고 능선 표식으로" if not race.goals.failed else "도전 실패   ·   완주 가능"
	return "도전 성공" if win else cue

func drift_recap() -> String:
	return "드리프트 %d회   ·   퍼펙트 %d회"%[race.drift.count,race.drift.perfects]

# Keep the timing line below the wing tips and above the bottom inset.
# Colour shows the bonus zone, while text and a moving notch show when to let go.
func drift_cue(anchor: Vector2, unit := 1., phone := false, span := 400.) -> void:
	var d := race.drift
	if race.wrong_way or (not d.side and not d.bend and d.notice<=0.): return
	var message := ""
	var ink := PAPER
	var arrow := 0
	var mint := Color("8bffe9")
	if d.side:
		if d.ready():
			message = "지금 놓기"
			ink = GOLD if d.perfect() else mint
		else:
			message = "금빛에 놓기"
	elif d.notice > 0.:
		match d.result:
			"good":
				message = "드리프트 가속"
				ink = mint
			"perfect":
				message = "퍼펙트 드리프트"
				ink = GOLD
			"late": message = "더 일찍 놓기" if span<240. else "조금 더 일찍 놓기"
			"early": message = "더 길게 누르기" if span<240. else "조금 더 길게 누르기"
	elif not race.braking and d.bend_age < 1.8:
		arrow = d.bend
		var key: String = "감속" if phone and not host.pad.active else host.pad.cap("SHIFT")
		var turn := "오른쪽" if arrow>0 else "왼쪽"
		if not phone and not host.pad.active: turn = "D" if arrow>0 else "A"
		message = key if span<240. else "%s + %s"%[turn,key]
		if span >= 320.: message += "   드리프트"
	if message.is_empty(): return
	var px := roundi(unit*21.)
	var text_width := font.get_string_size(message,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	var space := 34. if arrow else 17.
	var half := minf(span*.5-17.,maxf(118.,text_width/(2.*unit)+space))
	px = mini(px,floori(px*2.*unit*(half-space)/text_width))
	var origin := anchor+Vector2(0,-8.)*unit
	var depth := 23. if d.side else 20.
	var lip := 45. if d.side else depth
	var box := PackedVector2Array()
	for p in [Vector2(-half-17,-depth),Vector2(half+17,-depth),Vector2(half-6,lip),Vector2(-half+6,lip)]:
		box.append(origin+p*unit)
	draw_colored_polygon(box,Color(INK,.81))
	centered(anchor-Vector2(arrow*13.,0)*unit,message,px,ink)
	if arrow:
		for k in 2:
			var p := origin+Vector2(arrow*(half-12.-k*10.),0)*unit
			var edge := Vector2(arrow*6.,7.)*unit
			draw_polyline(PackedVector2Array([p-edge,p,p+Vector2(-edge.x,edge.y)]),GOLD,unit*3.,true)
	if not d.side:return
	var width := (half-14.)*2.*unit
	var start := anchor+Vector2(-width*.5,18.*unit)
	draw_line(start,start+Vector2.RIGHT*width,Color(PAPER,.32),unit*6.,true)
	var per_second := Vector2.RIGHT*width/d.CLOSE
	draw_line(start+per_second*d.OPEN,start+per_second*d.CLOSE,mint,unit*6.,true)
	draw_line(start+per_second*d.PERFECT_IN,start+per_second*d.PERFECT_OUT,GOLD,unit*13.,true)
	var needle := start+per_second*d.held
	var height := Vector2.UP*unit*11.
	draw_line(needle-height,needle+height,INK,unit*7.)
	draw_line(needle-height,needle+height,PAPER,unit*3.5)

func instruments() -> void:
	var end := Vector2(343,28)
	draw_polygon(PackedVector2Array([Vector2(28,28),end,end+Vector2(-31,130),Vector2(28,158)]),
		PackedColorArray([Color(FADE,.83)]))
	label(Vector2(46,64),"%d / %d 랩" % [race.lap,race.laps],23,GOLD)
	label(Vector2(154,65),stamp(race.elapsed),29)
	label(Vector2(46,99),"현재 랩",16)
	var current := race.elapsed
	for split in race.lap_times: current -= split
	label(Vector2(154,100),stamp(current),19)
	var sector: String = race.route.names[race.route.section(race.distance)]
	label(Vector2(46,138),"%02d / %02d    %s" % [race.index+1,race.route.gates.size(),sector],18)
	if race.touring:
		var win := race.goals.skill
		var color := GOLD if win else PAPER
		draw_rect(Rect2(28,166,137 if win else 345,39),Color(INK,.66))
		star(Vector2(48,187),11.,win)
		label(Vector2(72,194),challenge_cue(),17,color)
	if delta_time>0. and host.pace.sector>=0:
		var diff: float = host.pace.delta
		var y_diff := 232 if race.touring else 192
		draw_rect(Rect2(28,y_diff-24,265,34),Color(INK,.69))
		label(Vector2(39,y_diff),race.route.names[host.pace.sector]+"   %+.2f초" % diff,20,Color("8bffe9") if diff<=0 else Color("ffc793"))
	var y := size.y-43.
	var shade := Color(INK,.65)
	draw_polygon(PackedVector2Array([Vector2(0,y-109),Vector2(337,y-109),Vector2(300,y+43),Vector2(0,y+43)]),
		PackedColorArray([Color(shade,0.),Color(shade,0.),Color(shade,0.),shade]))
	draw_rect(Rect2(28,y-38,238,37),Color(INK,.57))
	var action:String = "에어 브레이크" if race.braking else ("가속 중" if race.boosting else host.pad.cap("SPACE")+"   부스트")
	if race.drift.side: action = "드리프트"
	elif race.drift.burst>0.: action = "드리프트 가속"
	if race.countdown <= 0.: label(Vector2(34,y-47),"%d km/h" % roundi(race.speed*3.6),23)
	if race.drift.bend_age>=1.8 and not race.braking:
		var key := "→" if race.drift.bend>0 else "←"
		label(Vector2(164,y-47),key+" + "+host.pad.cap("SHIFT"),16,GOLD)
	label(Vector2(34,y-16),action,18,GOLD)
	label(Vector2(210,y-16),"%3d%%" % roundi(race.charge*100),18)
	draw_rect(Rect2(34,y,224,8),Color(INK,.87))
	draw_rect(Rect2(34,y,224*race.charge,8),GOLD)

func marker_anchor(at: Vector2) -> Vector2:
	var top := 202. if at.x < 375. or at.x > size.x-270. else 80.
	return Vector2(clampf(at.x,60,size.x-60),clampf(at.y-40,top,size.y-110))

func waypoint() -> void:
	var p := marker_anchor(target)
	var arrow := PackedVector2Array([p+Vector2(-10,-5),p+Vector2(0,2),p+Vector2(10,-5)])
	draw_polyline(arrow,INK,6,true)
	draw_polyline(arrow,GOLD,3,true)
	var meters := race.route.gates[race.index]-race.distance
	if race.shortcut: meters = race.pos.distance_to(race.CUTS[race.index])
	centered(p-Vector2(0,16),"%d m" % maxi(0,roundi(meters)),17)

# Rotate north to the right so the entire lake fits above the horizon.
func project_map(p: Vector3) -> Vector2:
	var rect: Rect2 = race.route.bounds
	return (Vector2(-p.z,p.x)-rect.get_center())*minf(170./rect.size.x,107./rect.size.y)

func minimap(at_screen:=Vector2.ZERO,ratio:=1.) -> void:
	if map_line.is_empty():
		for i in 181:
			map_line.append(project_map(race.route.point(i*race.route.length/180.)))
	draw_set_transform(Vector2(size.x-134,97) if at_screen==Vector2.ZERO else at_screen,0.,Vector2.ONE*ratio)
	draw_polyline(map_line,Color(INK,.88),8,true)
	draw_polyline(map_line,PAPER,3,true)
	draw_line(map_line[0]-Vector2(0,8),map_line[0]+Vector2(0,8),GOLD,4,true)
	var at := project_map(race.pos)
	var facing := Vector2(-race.direction.z,race.direction.x).normalized()
	var side := facing.orthogonal()
	draw_circle(at,11,INK)
	draw_colored_polygon(PackedVector2Array([at+facing*10.,at-facing*6.+side*6.,
		at-facing*3.,at-facing*6.-side*6.]),GOLD)
	draw_set_transform(Vector2.ZERO)
