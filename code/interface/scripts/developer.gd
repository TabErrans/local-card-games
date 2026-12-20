extends Window

signal inspection_closed
var report: Dictionary = {}
var summary: RichTextLabel
var decisions: OptionButton
var details: RichTextLabel
var table: Tree
var training: RichTextLabel
var ranking: RichTextLabel

func _ready() -> void:
	transient = true
	exclusive = true
	title = tr("Developer · manos y decisiones del modelo")
	size = Vector2i(672, 1280) if Locale.mobile_view else Vector2i(1050, 720)
	min_size = Vector2i(600, 500) if Locale.mobile_view else Vector2i(760, 500)
	close_requested.connect(func(): hide(); inspection_closed.emit())
	var margin = MarginContainer.new()
	margin.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	for edge in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + edge, 12)
	add_child(margin)
	var tabs = TabContainer.new()
	tabs.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tabs.size_flags_vertical = Control.SIZE_EXPAND_FILL
	margin.add_child(tabs)
	summary = RichTextLabel.new()
	summary.name = tr("Manos e inicio")
	summary.selection_enabled = true
	tabs.add_child(summary)
	var panel = VBoxContainer.new()
	panel.name = tr("Decisiones de la red")
	tabs.add_child(panel)
	decisions = OptionButton.new()
	decisions.item_selected.connect(show_decision)
	panel.add_child(decisions)
	details = RichTextLabel.new()
	details.custom_minimum_size.y = 175
	details.selection_enabled = true
	panel.add_child(details)
	table = Tree.new()
	table.columns = 4
	table.hide_root = true
	table.column_titles_visible = true
	table.size_flags_vertical = Control.SIZE_EXPAND_FILL
	for i in range(4):
		table.set_column_title(i, [tr("Jugada"), tr("Valor estimado"), tr("Decisión"), tr("Filtro")][i])
		table.set_column_expand(i, i == 0)
		table.set_column_custom_minimum_width(i, [350, 125, 140, 180][i])
	panel.add_child(table)
	training = RichTextLabel.new()
	training.name = tr("Entrenamiento")
	training.selection_enabled = true
	tabs.add_child(training)
	create_extra_tabs(tabs)

func names(cards: Array) -> String:
	return Locale.text(", ".join(cards)) if not cards.is_empty() else tr("Sin cartas")

func load_report(data: Dictionary) -> void:
	report = data
	var text = tr("Semilla: %s\nReglas: %s\nModelo de esta partida: %s\n\n") % [str(data.seed), data.rules, data.model]
	text += tr("Variante: %s\n\n") % data.get("variante", "classic")
	text += tr("Regla del tres") + ": " + str(data.get("three_mode", "transparent")) + "\n\n"
	for event in data.get("descartes", []):
		text += tr("Paso %d: %s retiró automáticamente cuatro cartas de valor %d.\n") % [int(event.paso), tr("Tú") if event.jugador == 0 else tr("La red"), int(event.valor)]
	text += "\n"
	text += tr("MANOS DEL REPARTO\nTú: %s\nRed: %s\n\n") % [names(data.initial[0]), names(data.initial[1])]
	text += tr("VISIBLES DEL REPARTO\nTú: %s\nRed: %s\n\n") % [names(data.initial_faceup[0]), names(data.initial_faceup[1])]
	if data.prepared != null:
		text += tr("MANOS TRAS LOS INTERCAMBIOS\nTú: %s\nRed: %s\n\n") % [names(data.prepared[0]), names(data.prepared[1])]
	else:
		text += tr("Preparación aún sin completar. Los cambios sin confirmar no están incluidos.\n\n")
	text += tr("QUIÉN EMPIEZA\n%s\n\n") % Locale.text(data.start.reason)
	text += tr("MANOS ACTUALES\nTú: %s\nRed: %s\n\n") % [names(data.current[0]), names(data.current[1])]
	text += Locale.text(data.note) + tr("\n\nEl rival queda pausado mientras esta ventana está abierta.")
	summary.text = text
	decisions.clear()
	for d in data.decisions:
		decisions.add_item((tr("Automática · Tú · ") if d.get("player", 1) == 0 else tr("Automática · Red · ") if d.get("automatic", false) else "") + tr("Paso %d · %s · %s") % [int(d.index) + 1, Locale.text(d.phase), tr("Propuesta") if d.pending else Locale.text(d.played)])
	if data.decisions.is_empty():
		details.text = tr("La red aún no ha tenido que elegir. Aquí aparecerán sus decisiones y las alternativas puntuadas.")
		table.clear()
	else:
		decisions.select(data.decisions.size() - 1)
		show_decision(data.decisions.size() - 1)

func show_decision(index: int) -> void:
	var d = report.decisions[index]
	details.text = tr("Mano al decidir: %s\nMontón: %s\nValor efectivo: %s\n%s\nNo legales en esa mano: %s\nLa red escoge el mayor valor entre las opciones permitidas. No es una probabilidad.") % [names(d.hand), names(d.pile), str(d.effective_rank), tr("Propuesta aún no jugada") if d.pending else tr("Jugada registrada: ") + Locale.text(d.played), names(d.illegal)]
	if d.get("automatic", false):
		details.text = tr("Recogida obligatoria: no había carta válida. Sin puntuación del modelo.") + "\n" + tr("Mano antes de recoger: %s\nVisibles: %s\nMontón: %s\nValor efectivo: %s") % [names(d.hand), names(d.faceup), names(d.pile), str(d.effective_rank)]
	table.clear()
	var root = table.create_item()
	for option in d.options:
		var item = table.create_item(root)
		item.set_text(0, Locale.text(option.label))
		item.set_text(1, "—" if option.score == null else "%.6f" % option.score)
		item.set_text(2, tr("Jugada") if option.played else tr("Mayor valor") if option.selected else "")
		item.set_text(3, tr("Permitida") if option.eligible else tr("Recoger evitable"))
		if option.played or option.selected:
			for column in range(4):
				item.set_custom_color(column, Color(0.55, 0.95, 0.7))

func show_training(state: Dictionary) -> void:
	var text = Locale.text(str(state.get("mensaje", tr("Sin información de entrenamiento.")))) + "\n\n"
	for key in ["estado", "partidas_elegibles", "partidas_archivadas", "partidas_humanas", "ejemplos_humanos", "modelo", "modelo_anterior", "activado", "mse_antes", "mse_despues"]:
		if state.has(key):
			text += "%s: %s\n" % [Locale.text(key.replace("_", " ")), Locale.text(str(state[key]))]
	text += "\n" + tr("Motor local · Python: %s") % Locale.python_command()
	training.text = text

signal comparison_requested
signal history_limit_requested(capacity: String)
var comparison_label: RichTextLabel
var comparison_button: Button
var history_label: Label
var history_limit: OptionButton
var history_path: String = ""

func create_extra_tabs(tabs: TabContainer) -> void:
	ranking = RichTextLabel.new()
	ranking.name = tr("Ranking de modelos")
	ranking.selection_enabled = true
	tabs.add_child(ranking)
	var comparison = VBoxContainer.new()
	comparison.name = tr("Comparación")
	tabs.add_child(comparison)
	comparison_button = Button.new()
	comparison_button.text = tr("Simular 1.000 partidas: base contra aprendido")
	comparison_button.pressed.connect(func(): comparison_requested.emit())
	comparison.add_child(comparison_button)
	comparison_label = RichTextLabel.new()
	comparison_label.size_flags_vertical = Control.SIZE_EXPAND_FILL
	comparison.add_child(comparison_label)
	var history = VBoxContainer.new()
	history.name = tr("Historial")
	tabs.add_child(history)
	history_label = Label.new()
	history_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	history.add_child(history_label)
	history_limit = OptionButton.new()
	for label in ["Low · 10 MiB", "Medium · 100 MiB", "High · 500 MiB"]:
		history_limit.add_item(label)
	history.add_child(history_limit)
	var save_limit = Button.new()
	save_limit.text = tr("Guardar límite del historial")
	save_limit.pressed.connect(func():
		if history_limit.selected < 3:
			history_limit_requested.emit(["low", "medium", "high"][history_limit.selected]))
	history.add_child(save_limit)
	var open = Button.new()
	open.text = tr("Abrir carpeta del historial")
	open.pressed.connect(func():
		if not history_path.is_empty(): OS.shell_open(history_path))
	history.add_child(open)

func show_history(data: Dictionary) -> void:
	if data.has("error"):
		history_label.text = str(data.error)
		return
	history_path = data.path
	while history_limit.item_count > 3:
		history_limit.remove_item(3)
	var selected = ["low", "medium", "high"].find(data.get("capacity", "custom"))
	if selected < 0:
		history_limit.add_item(tr("Límite anterior: %d MiB") % int(data.limit_mib))
		selected = 3
	history_limit.select(selected)
	history_label.text = tr("Partidas guardadas: %d\nUso: %.2f MiB\nEl límite solo afecta al historial de partidas. No borra datos: si se llena, deja de guardar partidas nuevas.\nModelos, comparaciones y exportaciones ocupan espacio aparte.") % [int(data.matches), float(data.used_bytes) / 1048576.0]

func show_comparison(data: Dictionary) -> void:
	comparison_button.disabled = data.get("state", "idle") in ["queued", "running"]
	var text = tr("Las simulaciones no entrenan ni sustituyen tu modelo activo. Los empates por límite de turnos se cuentan aparte.") + "\n\n"
	if data.get("experimental", false):
		text += tr("Candidato experimental: entrenado con tus partidas, pero no activado en el juego.") + "\n\n"
	for key in ["state", "played", "total", "base_wins", "learned_wins", "truncated", "candidate", "identical_weights", "seconds", "error"]:
		if data.has(key): text += "%s: %s\n" % [Locale.text(key.replace("_", " ")), str(data[key])]
	for mode in data.get("by_rules", {}):
		var counts = data.by_rules[mode]
		text += "\n%s: base %d · learned %d · limit %d" % [mode, int(counts.base_wins), int(counts.learned_wins), int(counts.truncated)]
	comparison_label.text = text

func show_ranking(data: Dictionary) -> void:
	if data.has("error"):
		ranking.text = str(data.error)
		return
	var text = tr("BASE CONTRA ESTRATEGA") + "\n\n"
	var position = 1
	for model in data.models:
		var finished = int(model.wins) + int(model.losses)
		var rate = 100.0 * float(model.wins) / maxi(1, finished)
		text += tr("%d. %s · %d victorias · %d derrotas · %.1f %%") % [position, model.name, int(model.wins), int(model.losses), rate] + "\n\n"
		position += 1
	text += tr("%d partidas · %d sin terminar por límite de %d turnos.") % [int(data.games), int(data.truncated), int(data.max_turns)] + "\n\n"
	text += tr("Porcentajes sobre partidas terminadas. Mismos repartos alternando los modelos entre ambas manos, con distintas barajas y variantes. Es el resultado de esta prueba, no una puntuación Elo.")
	ranking.text = text
