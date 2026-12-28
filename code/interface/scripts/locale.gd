extends Node

var language: String = "es"
var mobile_view: bool = OS.get_name() == "Android"
var messages: Dictionary = {}
var spanish_messages: Dictionary = {}
var table_view_state: Dictionary = {}

func _ready() -> void:
	messages = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/en.json"))
	spanish_messages = JSON.parse_string(FileAccess.get_file_as_string("res://i18n/es.json"))
	var english = Translation.new()
	english.locale = "en"
	var spanish = Translation.new()
	spanish.locale = "es"
	for source in spanish_messages:
		if source != "_phrases":
			english.add_message(source, source)
			spanish.add_message(source, spanish_messages[source])
	TranslationServer.add_translation(english)
	TranslationServer.add_translation(spanish)
	var config = ConfigFile.new()
	if DisplayServer.get_name() != "headless" and config.load("user://interface.cfg") == OK:
		language = config.get_value("general", "language", "es")
	mobile_view = config.get_value("general", "mobile_view", mobile_view)
	apply_view()
	TranslationServer.set_locale(language)

func choose(code: String) -> void:
	language = "en" if code == "en" else "es"
	TranslationServer.set_locale(language)
	if DisplayServer.get_name() != "headless":
		var config = ConfigFile.new()
		config.load("user://interface.cfg")
		config.set_value("general", "language", language)
		config.save("user://interface.cfg")

func replace_phrases(source: String, phrases: Dictionary) -> String:
	var result = source
	var keys = phrases.keys()
	keys.sort_custom(func(a, b): return a.length() > b.length())
	for phrase in keys:
		result = result.replace(phrase, phrases[phrase])
	return result

func text(source: String, deck: String = "") -> String:
	# Historical replay messages are normalized for display, without editing files.
	var english = str(messages.get(source, replace_phrases(source, messages.get("_phrases", {}))))
	if language == "en":
		return english
	if deck == "french":
		english = english.replace("clubs", spanish_messages["French clubs"])
	return str(spanish_messages.get(english, replace_phrases(english, spanish_messages.get("_phrases", {}))))

func pile_action(event: Dictionary, deck: String) -> String:
	var cards = text(", ".join(event.played), deck)
	if event.revealed:
		return (tr("You revealed %s") if event.actor == 0 else tr("AI revealed %s")) % cards
	return (tr("You played %s") if event.actor == 0 else tr("AI played %s")) % cards

func python_command() -> String:
	if OS.has_environment("CARD_PYTHON"):
		return OS.get_environment("CARD_PYTHON")
	return "python" if OS.get_name() == "Windows" else "python3"

func local_request(game: String, request: Dictionary) -> Dictionary:
	var result
	if OS.get_name() == "Android":
		if not Engine.has_singleton("LocalPython"):
			return {"error": "Local Python runtime unavailable"}
		result = decode_json(Engine.get_singleton("LocalPython").request(game, JSON.stringify(request)))
	else:
		var output: Array = []
		OS.execute(python_command(), PackedStringArray([ProjectSettings.globalize_path("res://run_bridge.py"), game, Marshalls.utf8_to_base64(JSON.stringify(request))]), output, true)
		result = decode_json("".join(output))
	return result if result is Dictionary else {"error": "Invalid local engine response"}

func apply_view(desktop: bool = false) -> void:
	var portrait = mobile_view and not desktop
	get_window().content_scale_size = Vector2i(720, 1440) if portrait else Vector2i(1280, 900)
	if OS.get_name() == "Android":
		DisplayServer.screen_set_orientation(DisplayServer.SCREEN_PORTRAIT if portrait else DisplayServer.SCREEN_LANDSCAPE)
	elif DisplayServer.get_name() != "headless":
		get_window().size = Vector2i(450, 900) if portrait else Vector2i(1152, 810)

func choose_view(mobile: bool) -> void:
	mobile_view = mobile
	if DisplayServer.get_name() != "headless":
		var config = ConfigFile.new()
		config.load("user://interface.cfg")
		config.set_value("general", "mobile_view", mobile)
		config.save("user://interface.cfg")
	apply_view()

const LegacySchema = preload("res://scripts/legacy_schema.gd")

func decode_json(value: String):
	return LegacySchema.normalize(JSON.parse_string(value))
