extends Control

var status: Label
var proceed: Button
var language: OptionButton
var checked: bool = false
var installed: bool = false
var language_panel: VBoxContainer
var setup_panel: VBoxContainer
var timer: Timer
var progress: ProgressBar
var install_pid: int = -1
var code_root: String

func _ready() -> void:
	code_root = ProjectSettings.globalize_path("res://..").simplify_path()
	build()
	if OS.get_name() == "Android" and "--cards-ci-smoke" in OS.get_cmdline_user_args():
		choose_language(Locale.language)
		if installed: finish.call_deferred()

func build() -> void:
	var backdrop = ColorRect.new()
	backdrop.color = Color("102e29")
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(backdrop)
	var center = CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var frame = PanelContainer.new()
	frame.custom_minimum_size = Vector2(560, 600)
	var style = StyleBoxFlat.new()
	style.bg_color = Color("183c34")
	style.set_corner_radius_all(24)
	style.set_content_margin_all(36)
	frame.add_theme_stylebox_override("panel", style)
	center.add_child(frame)
	var panel = VBoxContainer.new()
	panel.add_theme_constant_override("separation", 20)
	frame.add_child(panel)
	var icon = TextureRect.new()
	var icon_path = "res://assets/play-icon.png"
	icon.texture = load(icon_path if ResourceLoader.exists(icon_path) else "res://assets/app-icon.svg")
	icon.custom_minimum_size = Vector2(160, 160)
	icon.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	icon.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	panel.add_child(icon)
	var title = Label.new()
	title.text = "PLAY"
	title.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	title.add_theme_font_size_override("font_size", 44)
	panel.add_child(title)
	language_panel = VBoxContainer.new()
	language_panel.add_theme_constant_override("separation", 16)
	panel.add_child(language_panel)
	var prompt = Label.new()
	prompt.text = "Elige tu idioma / Choose your language"
	prompt.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	language_panel.add_child(prompt)
	for pair in [["Español", "es"], ["English", "en"]]:
		var button = Button.new()
		button.text = pair[0]
		button.custom_minimum_size.y = 58
		var code: String = pair[1]
		button.pressed.connect(func(): choose_language(code))
		language_panel.add_child(button)
	setup_panel = VBoxContainer.new()
	setup_panel.add_theme_constant_override("separation", 18)
	setup_panel.hide()
	panel.add_child(setup_panel)
	status = Label.new()
	status.custom_minimum_size.x = 480
	status.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	setup_panel.add_child(status)
	progress = ProgressBar.new()
	progress.indeterminate = true
	progress.show_percentage = false
	progress.hide()
	setup_panel.add_child(progress)
	proceed = Button.new()
	proceed.custom_minimum_size.y = 58
	proceed.pressed.connect(activate)
	setup_panel.add_child(proceed)
	var back = Button.new()
	back.text = "Español / English"
	back.pressed.connect(func():
		if install_pid < 0:
			setup_panel.hide()
			language_panel.show())
	setup_panel.add_child(back)
	timer = Timer.new()
	timer.wait_time = .5
	timer.timeout.connect(poll_install)
	add_child(timer)

func choose_language(code: String) -> void:
	Locale.choose(code)
	language_panel.hide()
	setup_panel.show()
	check_requirements()

func check_requirements() -> void:
	if OS.get_name() == "Android":
		var result = Locale.local_request("setup", {})
		checked = result.get("ready", false)
		installed = checked
		status.text = tr("Todo listo. Tu modelo y tus partidas se conservan.") if checked else str(result.get("error", "Runtime unavailable"))
		proceed.text = tr("Jugar")
		proceed.disabled = not checked
		return
	var output: Array = []
	var code = OS.execute(Locale.python_command(), PackedStringArray([ProjectSettings.globalize_path("res://run_bridge.py"), "setup", Marshalls.utf8_to_base64("{}")]), output, true)
	var result = JSON.parse_string("".join(output))
	checked = code == 0 and result is Dictionary and result.get("ready", false)
	installed = checked and FileAccess.file_exists(code_root.path_join(".runtime/installed.json"))
	status.text = tr("Todo listo. Tu modelo y tus partidas se conservan.") if installed else tr("Instala el juego para empezar. Incluye la IA ya entrenada y conserva tus partidas. Solo se descargarán dependencias si faltan.")
	proceed.text = tr("Jugar") if installed else tr("Instalar")
	proceed.disabled = false

func activate() -> void:
	if installed:
		finish()
		return
	proceed.disabled = true
	progress.show()
	status.text = tr("Instalando… Puedes dejar esta ventana abierta. No se está entrenando la IA.")
	install_pid = OS.create_process(Locale.python_command(), PackedStringArray([code_root.path_join("installer/install.py"), "--no-launch", "--in-game"]))
	if install_pid < 0:
		status.text = tr("No se pudo iniciar la instalación. Tus partidas no se han modificado.")
		progress.hide()
		proceed.disabled = false
		return
	timer.start()

func poll_install() -> void:
	if install_pid < 0 or OS.is_process_running(install_pid):
		return
	timer.stop()
	install_pid = -1
	progress.hide()
	var path = code_root.path_join(".runtime/install-status.json")
	var result = JSON.parse_string(FileAccess.get_file_as_string(path)) if FileAccess.file_exists(path) else {}
	if result is Dictionary and result.get("state", "") == "done":
		var config = JSON.parse_string(FileAccess.get_file_as_string(code_root.path_join(".runtime/installed.json")))
		OS.set_environment("CARD_PYTHON", config.python)
		check_requirements()
	else:
		status.text = tr("No se completó la instalación. Tus partidas se conservan. Puedes volver a intentarlo.")
		if result is Dictionary:
			status.text += "\n" + str(result.get("error", ""))
		proceed.disabled = false

func finish() -> void:
	if not checked:
		return
	get_tree().change_scene_to_file("res://scenes/shithead.tscn")
