extends Node3D

# Created under the real flight camera. No additional region or viewport is
# needed. Postcards and the other two models exist only while this is visible.
const Guardian = preload("res://tour/guardian.gd")
const Profile = preload("res://tour/profile.gd")
const DURATION := 9.6
const CARDS_PER_SECOND := 1.34
const IMAGES := "res://art/journey/%s.jpg"
var cast:Array[Node3D]=[]
var photos:Array[Texture2D]=[]
var seconds:=0.
var course_count:=0

func _init() -> void:
	hide()

static func complete(profile) -> bool:
	for id in Profile.IDS:
		if not (profile.stars(id)&Profile.FINISH):return false
	return true

static func can_replay(profile) -> bool:
	return profile.legacy_ending or complete(profile)

func duration() -> float:
	return DURATION + maxi(0,course_count-Profile.ORIGINAL_COUNT)/CARDS_PER_SECOND

func collected(profile) -> int:
	var score:=0
	for i in course_count:
		score+=Profile.star_count(profile.stars(Profile.IDS[i]))
	return score

func begin(profile,quiet:bool,replay:=false) -> bool:
	var finished:=complete(profile)
	if not finished and not (replay and profile.legacy_ending):return false
	close()
	course_count=Profile.IDS.size() if finished else Profile.ORIGINAL_COUNT
	var lead:=Profile.GUARDIANS.find(profile.guardian)
	for i in 3:
		var rider:=Guardian.new()
		add_child(rider)
		cast.append(rider)
		if not rider.equip(Profile.GUARDIANS[posmod(lead+i-1,Profile.GUARDIANS.size())],profile.gear):
			close()
			return false
	for id in Profile.IDS.slice(0,course_count):
		var path:=IMAGES%id
		if ResourceLoader.exists(path):photos.append(load(path))
	show()
	step(0.,quiet)
	return true

func close() -> void:
	hide()
	for rider in cast:rider.free()
	cast.clear()
	photos.clear()
	seconds=0.
	course_count=0

func step(dt:float,quiet:bool) -> bool:
	if not visible:return false
	seconds+=dt
	if seconds>=duration():
		close()
		return false
	for i in 3:
		var rider=cast[i]
		var side:=float(i-1)
		var t:=seconds+i*.71
		var enter:=1. if quiet else smoothstep(0.,1.4+.14*i,seconds)
		var bank:=0. if quiet else .081*sin(t*2.)-.21*side*(1.-enter)
		var pitch:=0. if quiet else .08*sin(2.1*t)
		var x:=side*(10.6+6.*(1.-enter))
		var y:=1.02+absf(side)*.21-3.3*(1.-enter)+(.0 if quiet else sin(2.*t)*.32)
		var z:=-14.1-absf(side)*4.8-9.*(1.-enter)
		rider.position=Vector3(x,y,z)
		rider.rotation=Vector3(-.08+pitch,PI-.54*side-.063,bank)
		rider.animate(t*(2.2 if quiet else 4.35),t,enter,bank,bank,bank,side*.45,pitch,32.,false,0.,true)
	return true
