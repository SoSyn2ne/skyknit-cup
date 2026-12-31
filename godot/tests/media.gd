extends Control

# A contact sheet of unchanged frame compositions. Generated from the release
# play session, with captions outside the image and no drawn game scenery.
const Profile = preload("res://tour/profile.gd")
const Guardian = preload("res://tour/guardian.gd")
const Route = preload("res://route.gd")
const GOLD := Color("ffce78")
const PAPER := Color("fff5df")
const DEEP := Color("081d28")
const LIGHT := Color("83dfdc")
const MAP_WIDTH := 736
const ATLAS_WIDTH := 1136
var type: String
var images: Array[Texture2D]=[]
var routes: Array[Route]=[]
var title:=SystemFont.new()
var note:=SystemFont.new()
var ready_to_draw:=false

func prepare(kind:String,location:String,dims:Vector2) -> bool:
	type=kind
	size=dims
	title.font_names=PackedStringArray(["Malgun Gothic","Noto Sans CJK KR","Apple SD Gothic Neo"])
	title.font_weight=700
	note.font_names=title.font_names
	note.font_weight=500
	for id in Profile.IDS:
		if not Route.Catalog.BOOK.has(id):return false
		routes.append(Route.new(id))
	var paths:=[]
	if type in ["maps","atlas"]:
		for id in Profile.IDS:paths.append(id+"/flight.jpg")
	elif type in ["cast","wardrobe"]:
		for i in Profile.GUARDIANS.size():
			for side in (["front","flight"] if type=="cast" else ["gear","reverse"]):
				paths.append("guardians/%02d-%s.jpg"%[i,side])
	else:return false
	for relative in paths:
		var frame:=Image.load_from_file(location.path_join(relative))
		if not frame or frame.is_empty() or frame.get_width()*9!=frame.get_height()*16:
			push_error("Invalid photo "+relative)
			return false
		var pixels:=ATLAS_WIDTH if type=="atlas" else (MAP_WIDTH if type=="maps" else 1120)
		frame.resize(pixels,(pixels*9)>>4,Image.INTERPOLATE_LANCZOS)
		images.append(ImageTexture.create_from_image(frame))
	ready_to_draw=true
	queue_redraw()
	return true

func word(s:String,x:float,y:float,px:int,color:Color=PAPER,bold:=true,right:=false) -> void:
	var face:=title if bold else note
	var width:=face.get_string_size(s,HORIZONTAL_ALIGNMENT_LEFT,-1,px).x
	draw_string(face,Vector2(roundf(x-width if right else x),roundf(y)),s,HORIZONTAL_ALIGNMENT_LEFT,-1,px,color)

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO,size),DEEP)
	if not ready_to_draw:return
	var courses:=type in ["maps","atlas"]
	var board:=size
	var columns:=2
	var rows:=0
	if courses:
		# Lay out at the postcard's native width. Fit the whole sheet, keeping
		# captions and 16:9 frames together even on a short or narrow export.
		if type=="maps":columns=ceili(routes.size()*.5) if size.aspect()>2.4 else 4
		rows=ceili(float(routes.size())/columns)
		var pixels:=ATLAS_WIDTH if type=="atlas" else MAP_WIDTH
		board=Vector2(88.+columns*(pixels+24.),212.+rows*(pixels*9./16.+80.))
		var fit:=minf(size.x/board.x,size.y/board.y)
		draw_set_transform((size-board*fit)*.5,0.,Vector2.ONE*fit)
	var header:="월드 투어    ·    %d개 코스"%routes.size() if courses else ("수호수 %d종의 비행"%Profile.GUARDIANS.size() if type=="cast" else "별빛 날개와 축제 장식")
	word("D  R  A  G  O  N      R  A  C  E",57,57,24,GOLD)
	word(header,53,135,57)
	word("실제 플레이 화면" if courses else ("정면    /    비행 후면" if type=="cast" else "바람 고글    /    축제 리본    /    별빛 날개 무늬"),board.x-57,127,34,LIGHT,true,true)
	draw_line(Vector2(56,172),Vector2(board.x-56,172),Color("315361"),2.)
	if courses:
		var span:=(board.x-88.)/columns
		var w:=span-24.
		var h:=w*9./16.
		var line:=(board.y-212.)/rows
		for i in routes.size():
			var occupied:=mini(columns,routes.size()-(i-i%columns))
			var x:=56.+span*(i%columns+(columns-occupied)*.5)
			var y:=201.+floorf(float(i)/columns)*line
			draw_texture_rect(images[i],Rect2(x,y,w,h),false)
			word("%02d"%(i+1),x,y+h+52,31,GOLD)
			word(routes[i].title,x+71.,y+h+52,33)
			word("%.2f km     ·     관문 %d"%[routes[i].length*.001,routes[i].gates.size()],x+w,y+h+50,23,LIGHT,false,true)
	else:
		var span:=(size.x-88.)/Profile.GUARDIANS.size()
		var w:=span-24.
		var h:=w*9./16.
		for i in Profile.GUARDIANS.size():
			var x:=56.+span*i
			word("0%d"%(i+1),x,247,32,GOLD)
			word(Guardian.NAMES[Profile.GUARDIANS[i]],x+80.,247,43)
			for side in 2:
				draw_texture_rect(images[i*2+side],Rect2(x,287.+(h+16.)*side,w,h),false)
		word("캐릭터와 장식에 관계없이 속도, 선회, 관문 판정과 충돌 범위는 같습니다.",56,343.+2.*h,29,LIGHT,false)
