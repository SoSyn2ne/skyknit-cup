extends "res://tour/guardian.gd"

var mist := ShaderMaterial.new()

func _ready() -> void:
	hide()
	mist.shader = preload("res://tour/ghost.gdshader")

func show_track(r, track, species: String, enabled: bool) -> void:
	if not enabled or not r.running or r.countdown > 0. or not track.valid() or r.elapsed >= track.splits[-1]:
		hide()
		return
	var pose: Transform3D = track.at(r.elapsed)
	var distance: float = pose.origin.distance_to(r.pos)
	var opacity := smoothstep(4.,16.,distance)*(1.-smoothstep(185.,285.,distance))
	if opacity<.015:
		hide()
		return
	if id!=species:
		equip(species,0)
		for piece: MeshInstance3D in model.find_children("*","MeshInstance3D"):
			piece.material_override = mist
			piece.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			piece.layers = 2
	transform = pose
	mist.set_shader_parameter("opacity",opacity)
	var attitude := rotation
	animate(r.elapsed*4.6,r.elapsed,0.,attitude.z,attitude.z,attitude.z,0.,attitude.x,43.,false,.15,false)
	show()
