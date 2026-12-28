extends Node3D

# The mount follows the same world transform for every rider. All differences
# below this node, including flight rhythm, are cosmetic.
const MODELS := {
	"sunrise-dragon":"res://art/sun_drake.glb",
	"ember-phoenix":"res://art/guardians/phoenix.glb",
	"storm-white-tiger":"res://art/guardians/tiger.glb",
	"azure-dragon":"res://art/guardians/azure_dragon.glb",
}
const NAMES := {
	"sunrise-dragon":"해뜰녘 드래곤",
	"ember-phoenix":"잿불 봉황",
	"storm-white-tiger":"폭풍 백호",
	"azure-dragon":"별빛 청룡",
}

var id := ""
var gear := 0
var model: Node3D
var head: Node3D
var wings: Array[Node3D] = []
var wing_stroke := 0.
var tips: Array[Node3D] = []
var tail: Array[Node3D] = []
var ears: Array[Node3D] = []
var eyes: Array[Node3D] = []
var arms: Array[Node3D] = []
var paws: Array[Node3D] = []
var scarf: Array[Node3D] = []
var jaw: Node3D

func equip(guardian: String, equipment: int) -> bool:
	if id == guardian and gear == equipment: return true
	if not MODELS.has(guardian): return false
	var scene := load(MODELS[guardian]) as PackedScene
	if not scene: return false
	var fresh := scene.instantiate() as Node3D
	for key in ["HeadRig","WingRig_L","WingRig_R","Eye_L","Eye_R","TailRig_1","TailRig_2","TailRig_3","TailRig_4","TailRig_5"]:
		if not fresh.find_child(key,true,false):
			fresh.free()
			return false
	if model:
		remove_child(model)
		model.queue_free()
	model = fresh
	id = guardian
	gear = equipment
	if gear: preload("res://tour/regalia.gd").dress(model,id,gear)
	add_child(model)
	for group in [wings,tips,tail,ears,eyes,arms,paws,scarf]: group.clear()
	head = part("HeadRig")
	jaw = part("JawRig")
	for i in range(1,6): tail.append(part("TailRig_%d" % i))
	for i in 2: scarf.append(part("Scarf_%d" % i))
	for side in ["L","R"]:
		wings.append(part("WingRig_"+side))
		tips.append(part("WingTip_"+side))
		ears.append(part("Ear_"+side))
		eyes.append(part("Eye_"+side))
		arms.append(part("Arm_"+side))
		paws.append(part("Paw_"+side))
	if id == "ember-phoenix":
		# GLB emission is additive rather than modulated by the iris vertex colours.
		for eye: MeshInstance3D in eyes:
			var glass := eye.get_active_material(0).duplicate() as StandardMaterial3D
			glass.emission_enabled = false
			eye.material_override = glass
	return true

func part(key: String) -> Node3D:
	return model.find_child(key,true,false) as Node3D

func tip(i: int) -> Vector3:
	if tips[i]: return tips[i].global_position
	return wings[i].to_global(Vector3((i*2-1)*5.01,.77,.25))

func animate(phase: float, clock: float, pose: float, lead: float, bank: float, after_bank: float,
		yaw_delta: float, climb: float, speed: float, braking: bool, pull: float, finish: bool,
		fold := 0., spread := 0.) -> void:
	var bird := id == "ember-phoenix"
	var cat := id == "storm-white-tiger"
	var azure := id == "azure-dragon"
	var beat := phase*(1.41 if bird else (.83 if cat else (.91 if azure else 1.)))
	var dive := smoothstep(.19,.59,-climb)
	var stroke := (.445*sin(beat)+.045*sin(beat*2.)+.035) * (1.-absf(bank)*.52)
	if bird: stroke *= 1.-.78*smoothstep(.34,.93,sin(phase*.21))*(1.-pose)
	elif azure: stroke *= .86+.14*cos(phase*.35)
	if climb > 0: stroke *= 1.+climb*.45
	stroke *= 1.-.41*smoothstep(42.,60.,speed)
	if braking: stroke = .6+.09*sin(phase)
	stroke = lerpf(stroke,-.46+.04*sin(phase),dive)
	stroke = lerpf(stroke,(.25 if finish else .17)+.19*sin(beat),pose)
	stroke = lerpf(stroke,.34,absf(fold))
	stroke = lerpf(stroke,-.34,spread)
	wing_stroke=stroke
	var look := .19+.13*sin(clock*1.85)
	if cat: look = .1+.12*sin(clock*1.9)
	elif bird: look = .14+.08*sin(clock*3.4)
	elif azure: look = .16+.11*sin(clock*2.2)
	head.rotation = Vector3(sin(beat-1.)*.055+pose*.13,yaw_delta*.4+pose*look,-bank*.54+pose*.105*sin(clock*2.3))
	if jaw: jaw.rotation.x = -.11*pose*(1.+sin(clock*2.7))-.08*pull
	var blink := smoothstep(.0,.105,absf(fmod(clock,3.7)-2.14))
	for i in 2:
		var sign_x := i*2.-1.
		# Sweep only the inner shoulder behind the body. The outer wing catches
		# the air until both open together on a successful release.
		var inside := maxf(0.,sign_x*fold)
		var brake := .76*(1.-absf(fold)) if braking else 0.
		var sweep := maxf(dive*.91,pull*.24)*(1.-maxf(absf(fold),spread))
		wings[i].rotation = Vector3(-.62*pose+brake+.14*inside,-sign_x*(sweep+1.17*inside),
			sign_x*(stroke-.44*inside)+lead*.27)
		if scarf[i]: scarf[i].rotation = Vector3(-.12+.082*cos(phase+i),-.08+.115*sin(phase*.83+i)-.24*bank,0)
		eyes[i].scale.y = .05+.95*blink
		if ears[i]: ears[i].rotation.z = sign_x*(.12*sin(phase-.6)+.18*(1.-blink))
		if cat:
			var tuck := maxf(dive,smoothstep(43.,59.,speed))*(1.-pose)
			arms[i].rotation.x = .38*pose-1.92*tuck+.12*sin(beat+i)
			paws[i].rotation.x = -.445*tuck-.13*cos(beat+i)
		elif azure:
			var tuck := maxf(dive,smoothstep(43.,59.,speed))*(1.-pose)
			arms[i].rotation = Vector3(.26*pose-1.38*tuck+.10*sin(beat+i),0.,sign_x*(.18+pose*.26))
			paws[i].rotation.x = -.48*tuck+.24*pose+.12*cos(beat+i*1.2)
		elif bird:
			arms[i].rotation.x = -.26*pull+.19*pose+.12*sin(beat)
		else:
			arms[i].rotation.z = sign_x*(.28+pose*.44+.105*sin(phase))
			paws[i].rotation.x = -.29+.46*pose+.11*sin(phase+i*1.4)
	if bird: tail[0].scale.x = lerpf(1.,.24,maxf(dive,pull*.55))
	for j in tail.size():
		if azure:
			var wave := sin(beat*.96-j*.84)
			var swim := lerpf(.26,.11,pose)
			tail[j].rotation = Vector3(.075*sin(beat*.88-j*.68-.9)+.04,
				swim*wave+.13*sin(clock*2.2-j*.65)*pose-after_bank*.32,
				-after_bank*.22+.09*cos(beat*.96-j*.84)*(1.-pose))
		else:
			tail[j].rotation = Vector3(.055*sin(beat-j*.56-1.)+.065,.115*sin(clock*2.6-j*.7)-after_bank*(.3 if cat else .19)+.17*pose,-after_bank*.19)
