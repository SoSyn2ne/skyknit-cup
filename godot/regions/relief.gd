extends RefCounted
# The exact heights used by the Blender mesh, including the diagonal of
# each face. Ground clearance and planted props use one coordinate system.
var origin:Vector2
var step:float
var width:int
var depth:int
var h:PackedFloat32Array

func _init(path:String) -> void:
	var field := FileAccess.open(path,FileAccess.READ)
	width = field.get_32()
	depth = field.get_32()
	origin.x = field.get_float()
	origin.y = field.get_float()
	step = field.get_float()
	h = field.get_buffer(width*depth*4).to_float32_array()
	assert(h.size()==width*depth)
	field.close()

func at(x:float,z:float) -> float:
	var uv := ((Vector2(x,z)-origin)/step).clamp(Vector2.ZERO,Vector2(width-1.001,depth-1.001))
	var i := int(uv.x)+int(uv.y)*width
	var a := uv.x-floorf(uv.x)
	var b := uv.y-floorf(uv.y)
	if a+b<1.: return h[i]*(1.-a-b)+a*h[i+1]+b*h[i+width]
	return h[i+width+1]*(a+b-1.)+(1.-b)*h[i+1]+(1.-a)*h[i+width]
