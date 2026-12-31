extends RefCounted

const Store=preload("res://tour/storage.gd")
const Catalog=preload("res://tour/catalog.gd")

static var IDS := Catalog.ids()
const ORIGINAL_COUNT := 10
const GUARDIANS := ["sunrise-dragon","ember-phoenix","storm-white-tiger","azure-dragon"]
const FINISH := 1
const SKILL := 2
const TARGET := 4
const ALL := FINISH | SKILL | TARGET
const GEAR_TIERS := 3

var guardian: String = GUARDIANS[0]
var gear := 0
var ghost_enabled := true
var legacy_ending := false
var _path: String
var _stars := {}

static func _static_init() -> void:
	IDS.make_read_only()

func _init(path := "user://world-tour.cfg") -> void:
	_path = path

func stars(id: String) -> int:
	return _stars.get(id,0)

static func star_count(mask: int) -> int:
	return (mask & FINISH) + ((mask & SKILL) >> 1) + ((mask & TARGET) >> 2)

func total() -> int:
	var count := 0
	for mask: int in _stars.values():
		count += star_count(mask)
	return count

func opened() -> int:
	for i in IDS.size():
		if not (stars(IDS[i]) & FINISH):
			return i
	return IDS.size()-1

func unlocked_gear() -> int:
	return (1 << mini(GEAR_TIERS,floori(total()/10.)))-1

func settle(id: String, mask: int) -> int:
	var index := IDS.find(id)
	if index < 0 or index > opened() or not _valid_mask(mask):
		return 0
	var awarded := mask & ~stars(id)
	_stars[id] = stars(id) | awarded
	return awarded

func _valid_mask(mask: Variant) -> bool:
	return mask is int and mask >= FINISH and mask <= ALL and (mask & FINISH) != 0

func _read_fields() -> Dictionary:
	var file := FileAccess.open(_path,FileAccess.READ)
	if not file:return {}
	# A damaged or missing first line must not discard the independent
	# course masks. Only recognise fields in our own section and format.
	var fields := {}
	var first:=true
	var in_tour:=true
	while not file.eof_reached():
		var line:=file.get_line().strip_edges()
		if line.is_empty() or line.begins_with(";"):continue
		if line.begins_with("[") and (line.ends_with("]") or not first):
			in_tour=first or line=="[tour]"
			first=false
			continue
		first=false
		if not in_tour:continue
		var pair:=line.split("=",true,1)
		if pair.size()!=2:continue
		var name:=pair[0].strip_edges()
		var value:=pair[1].strip_edges()
		if name in IDS or name=="gear":
			if value.length()==1 and value.is_valid_int():fields[name]=value.to_int()
		elif name in ["ghost_enabled","legacy_ending"] and value in ["true","false"]:
			fields[name]=value=="true"
		elif name=="guardian":
			for id:String in GUARDIANS:
				if value==JSON.stringify(id):fields[name]=id
	if file.get_error() not in [OK,ERR_FILE_EOF]:return {}
	return fields

func _earned_original_ending(fields:Dictionary) -> bool:
	# Older profiles stop at whale. Even unplayed new courses have a zero
	# entry after migration, so only grant replay on an original clear.
	if fields.has("legacy_ending"):
		if not fields.legacy_ending:return false
	else:
		for id in IDS.slice(ORIGINAL_COUNT):
			if fields.has(id):return false
	for i in ORIGINAL_COUNT:
		if not _valid_mask(fields.get(IDS[i])):return false
	return true

func _merge_stars(fields:Dictionary) -> void:
	legacy_ending = legacy_ending or _earned_original_ending(fields)
	for id in IDS:
		var mask:Variant=fields.get(id,0)
		if _valid_mask(mask):_stars[id]=stars(id)|mask

func load_profile() -> bool:
	var fields:=_read_fields()
	if fields.is_empty():return false
	_stars.clear()
	legacy_ending=false
	_merge_stars(fields)
	guardian=fields.get("guardian",GUARDIANS[0])
	var equipment:int=fields.get("gear",0)
	gear=equipment & unlocked_gear() if equipment<=ALL else 0
	ghost_enabled=fields.get("ghost_enabled",true)
	return true

func save_profile() -> bool:
	if FileAccess.file_exists(_path):
		var fields:=_read_fields()
		# The file might be locked or belong to another format. Do not
		# silently overwrite it with a blank profile on a preference change.
		if fields.is_empty():return false
		_merge_stars(fields)
	var file:=ConfigFile.new()
	file.set_value("tour","guardian",guardian)
	file.set_value("tour","gear",gear & unlocked_gear())
	file.set_value("tour","ghost_enabled",ghost_enabled)
	file.set_value("tour","legacy_ending",legacy_ending)
	for id in IDS:file.set_value("tour",id,stars(id))
	if not Store.replace_bytes(_path,file.encode_to_text().to_utf8_buffer()):return false
	# Older builds used a fixed staging file. Discard only after replacement.
	if FileAccess.file_exists(_path+".tmp"):DirAccess.remove_absolute(_path+".tmp")
	return true
