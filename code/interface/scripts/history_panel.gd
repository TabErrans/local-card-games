extends AcceptDialog

var content: VBoxContainer
var status_label: Label
var export_info: Dictionary = {}
var poll: Timer

func words(es: String, en: String) -> String:
	return es if Locale.language == "es" else en

func _ready() -> void:
	get_ok_button().custom_minimum_size = Vector2(140, 80 if Locale.mobile_view else 48)
	get_ok_button().add_theme_font_size_override("font_size", 28 if Locale.mobile_view else 20)
	poll = Timer.new()
	poll.wait_time = 0.4
	poll.timeout.connect(poll_save)
	add_child(poll)
	visibility_changed.connect(func():
		if not visible and is_instance_valid(poll): poll.stop())

func reset_content(heading: String) -> void:
	title = heading
	if is_instance_valid(content):
		remove_child(content)
		content.queue_free()
	content = VBoxContainer.new()
	content.custom_minimum_size.x = 600
	content.add_theme_constant_override("separation", 20)
	content.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 23)
	add_child(content)

func label(text: String) -> Label:
	var result = Label.new()
	result.text = text
	result.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 23)
	result.custom_minimum_size.x = 600
	result.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	content.add_child(result)
	return result

func button(text: String, action: Callable) -> void:
	var result = Button.new()
	result.text = text
	result.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 23)
	result.custom_minimum_size.y = 88 if Locale.mobile_view else 52
	result.pressed.connect(action)
	content.add_child(result)

func show_stats(data: Dictionary) -> void:
	reset_content(words("Tus estadísticas", "Your statistics"))
	if data.has("error"):
		label(str(data.error))
	else:
		label(words("Victorias: %d\nDerrotas: %d\nTablas: %d", "Wins: %d\nLosses: %d\nDraws: %d") % [data.wins, data.losses, data.draws])
		label(words("Partidas terminadas: %d", "Completed matches: %d") % data.played)
		label(words("Solo el historial guardado en este dispositivo. Las partidas incompletas no cuentan como resultados.", "Only history saved on this device. Unfinished games do not count as results."))
	popup_centered()

func show_export(data: Dictionary) -> void:
	reset_content(words("Historial para entrenar", "Training history"))
	if data.has("error"):
		label(str(data.error))
	else:
		export_info = data
		label(words("Archivo local creado · %d partidas", "Local file created · %d matches") % data.matches)
		label(data.name)
		status_label = label(words("Tú decides si guardarlo o compartirlo. No se envía nada automáticamente.", "You choose whether to save or share it. Nothing is sent automatically."))
		button(words("Guardar una copia…", "Save a copy…"), save_copy)
		if OS.get_name() == "Android":
			button(words("Compartir…", "Share…"), share_copy)
	popup_centered()

func save_copy() -> void:
	if OS.get_name() == "Android":
		var error = Engine.get_singleton("LocalPython").save_history(export_info.path)
		status_label.text = str(error) if error != "" else words("Elige dónde guardar la copia.", "Choose where to save the copy.")
		if error == "": poll.start()
		return
	var picker = FileDialog.new()
	picker.access = FileDialog.ACCESS_FILESYSTEM
	picker.file_mode = FileDialog.FILE_MODE_SAVE_FILE
	picker.use_native_dialog = true
	picker.filters = PackedStringArray(["*.json ; History JSON"])
	picker.current_dir = OS.get_system_dir(OS.SYSTEM_DIR_DOWNLOADS)
	picker.current_file = export_info.name
	add_child(picker)
	picker.file_selected.connect(func(path):
		var error = OK if path == export_info.path else DirAccess.copy_absolute(export_info.path, path)
		status_label.text = words("Copia guardada.", "Copy saved.") if error == OK else words("No se pudo guardar la copia. El archivo original se conserva.", "Could not save the copy. The original file is preserved.")
		picker.queue_free())
	picker.canceled.connect(func(): picker.queue_free())
	picker.popup_centered(Vector2i(640, 800) if Locale.mobile_view else Vector2i(900, 600))

func share_copy() -> void:
	var error = Engine.get_singleton("LocalPython").share_history(export_info.path)
	status_label.text = str(error) if error != "" else words("Elige una aplicación o cancela para conservarlo solo aquí.", "Choose an app, or cancel to keep the file here only.")

func poll_save() -> void:
	var state = JSON.parse_string(Engine.get_singleton("LocalPython").history_save_status())
	if not state is Dictionary: return
	match state.get("state", ""):
		"saved":
			status_label.text = words("Copia guardada.", "Copy saved.")
			poll.stop()
		"cancelled":
			status_label.text = words("Cancelado. El archivo local se conserva.", "Cancelled. The local file is preserved.")
			poll.stop()
		"error":
			status_label.text = str(state.get("error", "Error"))
			poll.stop()
