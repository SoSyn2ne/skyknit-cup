extends RefCounted

const Store=preload("res://tour/storage.gd")

# Seconds are doubles. A frame stores time, position, rotation and recovery serial.
const FRAME_BYTES := 40
const MAX_BYTES := 16 * 1024 * 1024
const RATE := 20.
const EPS := .00001

var splits := PackedFloat64Array()
var _times := PackedFloat64Array()
var _poses: Array[Transform3D] = []
var _recoveries := PackedInt32Array()
var _next := 0.
var _pending := false

func clear() -> void:
	splits.clear()
	_times.clear()
	_poses.clear()
	_recoveries.clear()
	_next = 0.
	_pending = false

func valid() -> bool:
	return not _times.is_empty()

func sample(t: float, pose: Transform3D, recovery: int) -> void:
	if not is_finite(t) or t < 0. or not pose.is_finite() or pose.basis.determinant() <= 0. or recovery < 0: return
	if valid() and (t <= _times[-1] or recovery < _recoveries[-1]): return
	var jump := valid() and recovery != _recoveries[-1]
	# Keep one provisional endpoint between 20 Hz samples. A recovery freezes
	# both sides of the jump, and finishing never needs a separate flush.
	if _pending and not jump:
		_times[-1] = t
		_poses[-1] = pose
	else:
		if _times.size() * FRAME_BYTES >= MAX_BYTES: return
		_times.append(t)
		_poses.append(pose)
		_recoveries.append(recovery)
	_pending = not jump and t + EPS < _next
	if not _pending: _next = (floor((t+EPS)*RATE)+1.)/RATE

func at(t: float) -> Transform3D:
	if not valid() or not is_finite(t): return Transform3D.IDENTITY
	var i := _times.bsearch(t)
	if i == _times.size(): return _poses[-1]
	if i == 0 or _times[i] == t: return _poses[i]
	if _recoveries[i] != _recoveries[i-1]: return _poses[i-1]
	var weight := inverse_lerp(_times[i-1],_times[i],t)
	return _poses[i-1].interpolate_with(_poses[i],weight)

func _complete(seconds: float) -> bool:
	if _times.size() < 2 or not is_finite(seconds) or seconds <= 0. or splits.is_empty(): return false
	var previous := 0.
	for split in splits:
		if not is_finite(split) or split <= previous: return false
		previous = split
	return _times[0] <= 1./60.+EPS and absf(seconds-_times[-1]) <= EPS and absf(seconds-previous) <= EPS

func _header(key: String) -> PackedByteArray:
	return ("SKY1\n" + key + "\n").to_utf8_buffer()

func save_track(path: String, key: String, total_seconds: float) -> bool:
	if key.is_empty() or not _complete(total_seconds): return false
	var data := _header(key)
	var offset := data.size()
	var size := offset + 8 + splits.size()*8 + _times.size()*FRAME_BYTES
	if size > MAX_BYTES or data.resize(size) != OK: return false
	data.encode_u32(offset,splits.size())
	data.encode_u32(offset+4,_times.size())
	offset += 8
	for split in splits:
		data.encode_double(offset,split)
		offset += 8
	for i in _times.size():
		var p := _poses[i].origin
		var q := _poses[i].basis.get_rotation_quaternion()
		data.encode_double(offset,_times[i])
		data.encode_float(offset+8,p.x)
		data.encode_float(offset+12,p.y)
		data.encode_float(offset+16,p.z)
		data.encode_float(offset+20,q.x)
		data.encode_float(offset+24,q.y)
		data.encode_float(offset+28,q.z)
		data.encode_float(offset+32,q.w)
		data.encode_u32(offset+36,_recoveries[i])
		offset += FRAME_BYTES
	return Store.replace_bytes(path,data)

func load_track(path: String, key: String, expected_seconds: float, expected_splits: int) -> bool:
	clear()
	var file := FileAccess.open(path,FileAccess.READ)
	if not file or key.is_empty() or file.get_length() > MAX_BYTES: return false
	var data := file.get_buffer(file.get_length())
	file.close()
	var header := _header(key)
	var offset := header.size()
	if data.size() < offset+8 or data.slice(0,offset) != header: return false
	var count := data.decode_u32(offset)
	var frames := data.decode_u32(offset+4)
	offset += 8
	if count != expected_splits or frames < 2 or data.size() != offset+8*count+FRAME_BYTES*frames:
		return false
	for i in count:
		splits.append(data.decode_double(offset))
		offset += 8
	for i in frames:
		var t := data.decode_double(offset)
		var p := Vector3(data.decode_float(offset+8),data.decode_float(offset+12),data.decode_float(offset+16))
		var q := Quaternion(data.decode_float(offset+20),data.decode_float(offset+24),
				data.decode_float(offset+28),data.decode_float(offset+32))
		var recovery := data.decode_s32(offset+36)
		if not is_finite(t) or t < 0. or not p.is_finite() or not q.is_finite() or not q.is_normalized() or recovery < 0 \
				or (i > 0 and (t <= _times[-1] or recovery < _recoveries[-1])):
			clear()
			return false
		_times.append(t)
		_poses.append(Transform3D(Basis(q),p))
		_recoveries.append(recovery)
		offset += FRAME_BYTES
	if _complete(expected_seconds): return true
	clear()
	return false
