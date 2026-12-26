extends "res://hud.gd"

# Geometry is shared with touch.gd. Paint at native canvas coordinates so
# the type and navigation never go through 3D resolution scaling.
const COOL:=Color("8bffe9")
var t
var w:=0.
var h:=0.
var u:=1.
var slab:=StyleBoxFlat.new()

func draw_panel(box:Rect2,tint:Color,rounding:=8.) -> void:
	slab.bg_color=tint
	slab.set_corner_radius_all(roundi(rounding*u))
	draw_style_box(slab,Rect2(t.screen(box.position),box.size*u))

func write(p:Vector2,s:String,px:float,tint:=PAPER,limit:=0.,middle:=false) -> void:
	var depth:=roundi(px*u)
	if limit>0.:
		var line:=font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,depth)
		if line.x>limit*u:depth=floori(float(depth)*limit*u/line.x)
	var anchor:Vector2=t.screen(p)
	if middle:anchor.x-=font.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,depth).x*.5
	if tint!=INK:draw_string_outline(font,anchor.round(),s,HORIZONTAL_ALIGNMENT_LEFT,-1,depth,maxi(2,roundi(1.55*u)),Color(INK,.9))
	draw_string(font,anchor.round(),s,HORIZONTAL_ALIGNMENT_LEFT,-1,depth,tint)

func tile(key:Key,title:String,main:=false,bright:=false) -> void:
	var box:Rect2=t.boxes[key]
	var p:=box.get_center()
	var down:bool=t.pressed==key
	var ink:=INK if main else (GOLD if bright else PAPER)
	draw_panel(box.grow(-1.5),(PAPER if down else GOLD) if main else (Color("36555a") if down else Color(INK,.88)))
	if key in [KEY_LEFT,KEY_RIGHT]:
		var side:=1 if key==KEY_RIGHT else -1
		var v:=Vector2(side*4.,0)
		draw_polyline(PackedVector2Array([t.screen(p-v+Vector2(0,-8)),t.screen(p+v),t.screen(p-v+Vector2(0,8))]),PAPER,u*2.6,true)
	elif title=="Ⅱ":
		for i in [-1,1]:draw_rect(Rect2(t.screen(p+Vector2(i*4.5-1.8,-8.)),Vector2(3.6,16)*u),PAPER)
	else:
		write(p+Vector2(0,5.),title,16. if main else 13.,ink,box.size.x-14.,true)

func _draw() -> void:
	if not race or not host:return
	t=host.touch
	if t.area.y==0.:return
	t.refresh(host)
	w=t.area.x
	h=t.area.y
	u=t.unit
	if t.portrait:
		rotate_hint()
	elif host.victory.visible:
		celebration()
		tile(KEY_ENTER,"결과 보기" if race.finished else "돌아가기",true)
	elif host.dressing:
		wardrobe()
	elif race.running and not race.paused:
		flight()
	else:
		select()

func rotate_hint() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),Color(INK,.75))
	var c:=size*.5
	var span:=minf(size.x,size.y)
	draw_rect(Rect2(c+Vector2(-.137,-.178)*span,Vector2(.274,.151)*span),GOLD,false,span*.009,true)
	draw_line(c+Vector2(.103,-.125)*span,c+Vector2(.103,-.081)*span,GOLD,span*.007,true)
	centered(c+Vector2(0,.071*span),"가로로 돌려 주세요",roundi(span*.063))
	if race.paused:centered(c+Vector2(0,.15*span),"비행을 잠시 멈췄어요",roundi(span*.041),GOLD)

func wardrobe() -> void:
	var span:=size.x*.64
	draw_polygon(PackedVector2Array([Vector2.ZERO,Vector2(span,0),Vector2(span,size.y),Vector2(0,size.y)]),
		PackedColorArray([FADE,Color(FADE,0),Color(FADE,0),FADE]))
	var idx:int=host.Profile.GUARDIANS.find(host.body.id)
	write(Vector2(15,22),"수호수    %02d / %02d"%[idx+1,host.Profile.GUARDIANS.size()],12.,GOLD)
	write(Vector2(13,53),host.body.NAMES[host.body.id],24.)
	var pieces:=["바람 고글","축제 리본","별빛 날개 무늬"]
	for i in 3:
		var active:=bool(host.body.gear & (1<<i))
		var unlocked:=bool(host.profile.unlocked_gear() & (1<<i))
		var box:Rect2=t.boxes[KEY_1+i]
		var p:=box.position+Vector2(13,28)
		draw_panel(box.grow(-1.5),Color(INK,.87) if not active else Color("36555a"))
		write(p,pieces[i],13.,PAPER if unlocked else Color("ccdbde"))
		if unlocked:write(p+Vector2(box.size.x-72.,0),"착용 중" if active else "착용",12.,GOLD)
		else:
			star(t.screen(p+Vector2(box.size.x-62.,-5)),6.5*u,true)
			write(p+Vector2(box.size.x-51.,0),str(10+i*10),12.,GOLD)
	tile(KEY_LEFT,"")
	tile(KEY_RIGHT,"")
	tile(KEY_TAB,"정면" if host.rear_view else "비행 자세")
	tile(KEY_ESCAPE,"취소")
	tile(KEY_ENTER,"적용",true)

func goals() -> void:
	var done:int=host.profile.stars(race.route.id)
	var requirements:=["완주",race.route.spec.challenge,stamp(race.route.spec.target)+" 이내"]
	var span:=minf(252.,w*.49)
	var left:=w-span-8.
	var top:=h-129. if race.finished else 56.
	draw_panel(Rect2(left,top,span,69.),Color(INK,.73))
	for i in 3:
		var p:=Vector2(left+15.,top+14.+20.*i)
		var won:=bool(done & (1<<i))
		star(t.screen(p),7.*u,won,bool(host.awarded & (1<<i)))
		write(p+Vector2(13.,4.),requirements[i],11.6,GOLD if won else PAPER,span-36.)

func select() -> void:
	band(true,219.)
	band(false,442.)
	var tour:bool=race.touring
	var mode:="월드 투어" if tour else "자유 비행    %d랩"%race.laps
	var x:=14.
	var title:=Vector2(x,h-84.)
	var detail:=Vector2(x,h-119.)
	if race.paused:
		tile(KEY_M,"소리 "+("끔" if host.music.volume_db< -60. else "켬"))
		tile(KEY_V,"속도 효과 "+("줄임" if reduced_motion else "기본"))
		write(detail,race.route.title+"    ·    "+mode+"    "+stamp(race.elapsed),13.,GOLD)
		write(title,"일시정지",27.)
		tile(KEY_BACKSPACE,"코스 선택")
		tile(KEY_R,"다시 시작")
		tile(KEY_ESCAPE,"계속",true)
		return
	tile(KEY_C,"수호수")
	star(t.screen(Vector2(w-73.,29.)),7.6*u,true)
	write(Vector2(w-60.,34.),"%d/%d"%[host.profile.total(),host.Profile.IDS.size()*3],14.,GOLD)
	if t.boxes.has(KEY_J):tile(KEY_J,"엔딩")
	var record:="최고  "+stamp(race.best) if race.best>0. else "첫 도전"
	if tour:goals()
	if race.finished:
		if race.drift.count:write(detail-Vector2(0,21.),drift_recap(),12.,GOLD,w*.46)
		write(detail,("최고 기록 경신" if race.record else "완주")+"   ·   "+race.route.title,14.,GOLD)
		write(title,stamp(race.elapsed),28.)
		var comparison:="복귀 %d회   ·   "%race.recoveries+record
		if host.pace.worst_sector>=0:
			comparison="다음 도전    %s   +%.2f초"%[race.route.names[host.pace.worst_sector],host.pace.worst]
		write(Vector2(x,h-63.),comparison,11.,PAPER,w*.46)
		if host.new_gear:
			var piece:String={1:"바람 고글",2:"축제 리본",4:"별빛 날개 무늬"}[host.new_gear]
			write(Vector2(95.,34.),piece+" 잠금 해제",13.,GOLD,w-268.)
		if not tour:
			for i in race.lap_times.size():
				write(Vector2(w-147.,h-113.+22.*i),"%d랩    %s"%[i+1,stamp(race.lap_times[i])],13.,GOLD if race.lap_times[i]==race.lap_times.min() else PAPER)
		tile(KEY_ESCAPE,"코스 선택")
		tile(KEY_R,"재도전")
		tile(KEY_ENTER,"다음 지역" if host.can_advance() else "다시 출발",true)
	else:
		tile(KEY_T,"자유 비행으로" if tour else "월드 투어로",false,not tour)
		tile(KEY_G,"고스트 "+("켬" if host.profile.ghost_enabled else "끔"))
		var id:=Course.Route.Catalog.ids().find(race.route.id)+1
		write(detail,"%s    ·    %02d / %02d    ·    %.2f km"%[mode,id,Course.Route.Catalog.ids().size(),race.route.length*race.laps*.001],12.,GOLD,w*.455)
		write(title,race.route.title,27.,PAPER,w*.46)
		write(Vector2(x,h-63.),record,11.5)
		tile(KEY_LEFT,"")
		tile(KEY_RIGHT,"")
		if tour:write(Vector2(120.,h-26.),"%d개 지역 열림"%(host.profile.opened()+1),13.)
		else:tile(KEY_TAB,"1랩으로" if race.laps==3 else "3랩으로")
		tile(KEY_ENTER,"출발",true)
	if not host.saved:write(Vector2(w*.5,74.),"저장 공간과 권한을 확인하세요",13.,GOLD,w-60.,true)

func flight() -> void:
	if fade>0.:draw_rect(Rect2(Vector2.ZERO,size),Color(.94,.84,.59,fade*.93))
	band(true,233.)
	var lap:="%d/%d 랩"%[race.lap,race.laps]
	write(Vector2(13.,23.),lap,12.,GOLD)
	write(Vector2(71.,24.),stamp(race.elapsed),16.)
	var region:String=race.route.names[race.route.section(race.distance)]
	write(Vector2(13.,41.),"%02d/%02d   "%[race.index+1,race.route.gates.size()]+region,11.,PAPER,149.)
	if race.touring:
		star(t.screen(Vector2(19.,56.)),6.*u,race.goals.skill)
		write(Vector2(31.,60.),challenge_cue(),11.,GOLD if race.goals.skill else PAPER,minf(w*.4,212.))
	if delta_time>0. and host.pace.sector>=0:
		var diff:float=host.pace.delta
		write(Vector2(13.,79. if race.touring else 60.),race.route.names[host.pace.sector]+"   %+.2f초"%diff,12.,COOL if diff<=0 else GOLD,158.)
	minimap(t.screen(Vector2(w-111.,37.)),.51*u)
	tile(KEY_ESCAPE,"Ⅱ")
	var c:Vector2=t.screen(t.thumb)
	draw_circle(c,44.*u,Color(INK,.42),true,-1.,true)
	draw_arc(c,42.*u,0.,TAU,54,Color(PAPER,.65),1.35*u,true)
	for d in [Vector2.UP,Vector2.LEFT,Vector2.RIGHT,Vector2.DOWN]:
		var p:Vector2=c+d*34.*u
		var wing:Vector2=d.orthogonal()*4.5*u
		draw_polyline(PackedVector2Array([p+wing,p+d*4.*u,p-wing]),PAPER,u*1.55,true)
	draw_circle(c+t.stick*Vector2(1,-1)*u*26.,15.*u,Color(GOLD,.86),true,-1.,true)
	for key in [KEY_SHIFT,KEY_SPACE]:
		var gas:bool=key==KEY_SPACE
		var down:bool=t.boost if gas else t.brake
		var rect:Rect2=t.boxes[key]
		var at:=rect.get_center()
		var radius:=rect.size.x*.5
		var drift_on:bool=not gas and race.drift.side!=0
		var drift_sweet:bool=drift_on and race.drift.perfect()
		var drift_ready:bool=drift_on and race.drift.ready()
		var drift_cue_dir:int=race.drift.bend if not gas and not down and not drift_on else 0
		var ink:=GOLD if (gas or drift_sweet) else (COOL if (drift_ready or drift_cue_dir!=0) else PAPER)
		var fill:=ink if down else Color(INK,.72)
		if drift_on:
			fill=Color(GOLD,.86) if drift_sweet else (Color(COOL,.82) if drift_ready else Color("36555a"))
		draw_circle(t.screen(at),radius*u,fill,true,-1.,true)
		draw_arc(t.screen(at),(radius-2.)*u,0,TAU,56,Color(ink,.85),1.5*u,true)
		if gas:
			var burst_glow:bool=race.drift.burst>0. or race.launch>0.
			if burst_glow:
				draw_arc(t.screen(at),(radius+2.5)*u,0,TAU,56,Color(GOLD,.65),u*2.4,true)
			if race.charge>0.:
				draw_arc(t.screen(at),(radius-4.)*u,-PI/2.,-PI/2.+TAU*race.charge,70,GOLD,u*3.4,true)
				write(at+Vector2(0,-2.),"부스트",13.,INK if down else ink,rect.size.x-22.,true)
				write(at+Vector2(0,14.),"%d%%"%roundi(100.*race.charge),11.,INK if down else PAPER,rect.size.x-26.,true)
			else:
				write(at+Vector2(0,4.),"가속 중" if burst_glow else "충전 중",13.,INK if down else ink,rect.size.x-18.,true)
		else:
			if drift_on:
				var progress:=clampf(race.drift.held/race.drift.CLOSE,0.,1.)
				draw_arc(t.screen(at),(radius-4.)*u,-PI/2.,-PI/2.+TAU*progress,60,INK if (drift_ready or drift_sweet) else COOL,u*3.4,true)
				var label_txt:="지금!" if drift_sweet else ("놓기" if drift_ready else "유지")
				write(at+Vector2(0,4.),label_txt,14. if drift_sweet else 13.,INK if (drift_ready or drift_sweet) else PAPER,rect.size.x-16.,true)
			else:
				var caption := "감속"
				var cue_visible := drift_cue_dir!=0 and race.drift.bend_age>=.45
				if cue_visible:
					caption = "드리프트 →" if drift_cue_dir>0 else "← 드리프트"
				write(at+Vector2(0,4.),caption,12.5 if cue_visible else 13.,INK if down else ink,rect.size.x-14.,true)
	var mid:=w*.5
	if race.countdown>0. or race.elapsed<.78:
		write(Vector2(mid,h*.39),str(ceili(race.countdown)) if race.countdown>0. else "GO",44.,GOLD,125.,true)
		if race.countdown>0.:write(Vector2(mid,h*.39+21.),"출발 직전에 부스트",13.,PAPER,152.,true)
		elif race.launch>0.:write(Vector2(mid,h*.39+21.),"스타트 부스트",13.,GOLD,144.,true)
		return
	write(Vector2(w-90.,h-112.),"%d km/h"%roundi(race.speed*3.6),13.,PAPER,87.,true)
	waypoint()
	# A floating joystick can be almost at the centre. Use the wider gap
	# on either side without moving the user's touch targets.
	var left := 5.
	var right := w-174.
	if t.thumb.y>h-108.:
		if t.thumb.x>(left+right)*.5: right=t.thumb.x-49.
		else: left=t.thumb.x+49.
	var scale_ui := clampf((right-left)/340.,.49,.62)
	var margin := minf((right-left)*.5,170.*scale_ui)
	var x := clampf(mid,left+margin,right-margin)
	drift_cue(t.screen(Vector2(x,h-36.)),u*scale_ui,true,(right-left)/scale_ui)
	var hint:=""
	if race.wrong_way:hint="역주행"
	elif remaining>0.:hint=notice
	elif race.shortcut:hint="지름길"
	elif race.route.id=="eldorado" and race.index in race.CUTS and race.route.gates[race.index]-race.distance>95.:
		hint="오른쪽 폭포 뒤 지름길" if race.index==1 else "왼쪽 돌문 지름길"
	if hint!="":write(Vector2(mid,93. if w<590. else 40.),hint,13.,GOLD,196.,true)

func marker_anchor(at:Vector2) -> Vector2:
	var p:Vector2=(at-t.origin)/u
	var ceiling:=104. if p.x<185. or p.x>w-170. else 63.
	var floor_y:=h-138. if p.x<154. or p.x>w-176. else h-65.
	return t.screen(Vector2(clampf(p.x,26.,w-26.),clampf(p.y-16.,ceiling,floor_y)))
