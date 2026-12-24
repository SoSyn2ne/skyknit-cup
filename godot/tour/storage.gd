extends RefCounted

# Replace the destination only after the complete temporary file is on disk.
# A failed ghost must not erase a good time or an unrelated award.
static func replace_bytes(path:String,data:PackedByteArray) -> bool:
	var target:=ProjectSettings.globalize_path(path)
	var temp:=target+".%d.tmp"%OS.get_process_id()
	var stream:=FileAccess.open(temp,FileAccess.WRITE)
	if not stream:return false
	var complete:=stream.store_buffer(data)
	stream.flush()
	complete=complete and stream.get_error()==OK and stream.get_length()==data.size()
	stream.close()
	if complete and DirAccess.rename_absolute(temp,target)==OK:return true
	DirAccess.remove_absolute(temp)
	return false
