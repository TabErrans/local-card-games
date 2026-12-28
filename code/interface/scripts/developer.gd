extends Window

signal inspection_closed
var report: Dictionary = {}
var summary: RichTextLabel
var decisions: OptionButton
var details: RichTextLabel
var table: Tree
var training: RichTextLabel
var ranking: RichTextLabel
var decision_scroll: ScrollContainer
var move_rows: VBoxContainer
var section_picker: OptionButton
var close_button: Button

func _ready() -> void:
	transient = true
	exclusive = true
	title = tr("Developer · hands and model decisions")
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
	var layout = VBoxContainer.new()
	margin.add_child(layout)
	layout.add_child(tabs)
	summary = RichTextLabel.new()
	summary.name = tr("Hands and starting player")
	summary.selection_enabled = true
	tabs.add_child(summary)
	var panel = VBoxContainer.new()
	panel.name = tr("Model decisions")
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
		table.set_column_title(i, [tr("Move"), tr("Estimated value"), tr("Decision"), tr("Filter")][i])
		table.set_column_expand(i, i == 0)
		table.set_column_custom_minimum_width(i, [350, 125, 140, 180][i])
	panel.add_child(table)
	training = RichTextLabel.new()
	training.name = tr("Training")
	training.selection_enabled = true
	tabs.add_child(training)
	create_extra_tabs(tabs)
	if Locale.mobile_view:
		configure_mobile(layout, tabs)

func mobile_button(button: BaseButton) -> void:
	button.custom_minimum_size.y = 84
	button.add_theme_font_size_override("font_size", 26)
	if button is OptionButton:
		button.fit_to_longest_item = false
		button.clip_text = true
		button.get_popup().add_theme_font_size_override("font_size", 26)
		button.get_popup().add_theme_constant_override("v_separation", 38)

func configure_mobile(layout: VBoxContainer, tabs: TabContainer) -> void:
	borderless = true
	layout.add_theme_constant_override("separation", 14)
	var bar = HBoxContainer.new()
	layout.add_child(bar)
	layout.move_child(bar, 0)
	section_picker = OptionButton.new()
	section_picker.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	mobile_button(section_picker)
	bar.add_child(section_picker)
	close_button = Button.new()
	close_button.text = tr("Close") + "  ×"
	close_button.custom_minimum_size.x = 174
	mobile_button(close_button)
	close_button.pressed.connect(func(): close_requested.emit())
	bar.add_child(close_button)
	tabs.tabs_visible = false
	table.hide()
	comparison_button.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	history_label.add_theme_font_size_override("font_size", 25)
	for text_box in [summary, details, training, ranking, comparison_label]:
		text_box.fit_content = true
		text_box.scroll_active = false
		text_box.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		text_box.add_theme_font_size_override("normal_font_size", 25)
		text_box.add_theme_constant_override("line_separation", 5)
	var pages = tabs.get_children()
	for page in pages:
		section_picker.add_item(page.name)
		tabs.remove_child(page)
		page.show()
		var scroll = preload("res://scripts/touch_scroll.gd").new()
		scroll.name = page.name
		tabs.add_child(scroll)
		var content = page if page is VBoxContainer else VBoxContainer.new()
		content.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		content.add_theme_constant_override("separation", 16)
		scroll.add_child(content)
		if content != page:
			content.add_child(page)
		for child in content.get_children():
			if child is BaseButton:
				mobile_button(child)
		if decisions.get_parent() == content:
			decision_scroll = scroll
			move_rows = VBoxContainer.new()
			move_rows.add_theme_constant_override("separation", 0)
			content.add_child(move_rows)
	section_picker.item_selected.connect(func(index): tabs.current_tab = index)
	tabs.current_tab = 0

func pile_result(move: Dictionary) -> String:
	var text = Locale.pile_action(move, report.deck)
	if move.outcome is Dictionary:
		var event = move.outcome
		if event.collector == null:
			text += "\n" + (tr("You burned the pile") if move.actor == 0 else tr("AI burned the pile"))
		else:
			text += "\n" + (tr("You picked up the pile (%d)") if event.collector == 0 else tr("AI picked up the pile (%d)")) % int(event.size)
	text += "\n" + tr("Pile after play") + ": " + names(move.pile_after)
	if move.next_player != null:
		text += "\n" + (tr("Next to play · You") if move.next_player == 0 else tr("Next to play · AI"))
	return text

func human_context(move) -> String:
	if not move is Dictionary:
		return ""
	return tr("Your last move · Step %d") % (int(move.index) + 1) + "\n" + pile_result(move) + "\n\n"


func card_text(value: String) -> String:
	return Locale.text(value, report.get("deck", ""))

func names(cards: Array) -> String:
	return card_text(", ".join(cards)) if not cards.is_empty() else tr("No cards")

func load_report(data: Dictionary) -> void:
	report = data
	var text = tr("Seed: %s\nRules: %s\nWeight version for this game: %s\n\n") % [str(data.seed), data.rules, data.model]
	text += tr("Variant: %s\n\n") % data.get("variant", "classic")
	text += tr("Three rule") + ": " + str(data.get("three_mode", "transparent")) + "\n\n"
	for event in data.get("discards", []):
		text += tr("Step %d: %s automatically removed four cards of rank %d.\n") % [int(event.step), tr("You") if event.player == 0 else tr("The neural player"), int(event.value)]
	text += "\n"
	text += tr("DEALT HANDS\nYou: %s\nModel: %s\n\n") % [names(data.initial[0]), names(data.initial[1])]
	text += tr("DEALT FACE-UP CARDS\nYou: %s\nModel: %s\n\n") % [names(data.initial_faceup[0]), names(data.initial_faceup[1])]
	if data.prepared != null:
		text += tr("HANDS AFTER SWAPS\nYou: %s\nModel: %s\n\n") % [names(data.prepared[0]), names(data.prepared[1])]
	else:
		text += tr("Setup is incomplete. Unconfirmed swaps are not included.\n\n")
	text += tr("STARTING PLAYER\n%s\n\n") % Locale.text(data.start.reason)
	text += tr("CURRENT HANDS\nYou: %s\nModel: %s\n\n") % [names(data.current[0]), names(data.current[1])]
	text += Locale.text(data.note) + tr("\n\nThe opponent is paused while this window is open.")
	summary.text = human_context(data.get("last_human")) + text
	decisions.clear()
	for d in data.decisions:
		if Locale.mobile_view:
			var heading = tr("AI · Step %d")
			if d.get("automatic", false):
				heading = tr("You pick up · Step %d") if d.player == 0 else tr("AI picks up · Step %d")
			decisions.add_item(heading % (int(d.index) + 1) + " · " + Locale.text(d.phase))
		else:
			decisions.add_item((tr("Automatic · You · ") if d.get("player", 1) == 0 else tr("Automatic · AI · ") if d.get("automatic", false) else "") + tr("Step %d · %s · %s") % [int(d.index) + 1, Locale.text(d.phase), tr("Proposed") if d.pending else card_text(d.played)])
	if data.decisions.is_empty():
		if Locale.mobile_view:
			show_mobile_moves([])
		details.text = human_context(data.get("last_human")) + tr("The model has not chosen yet. Its decisions and scored alternatives will appear here.")
		table.clear()
	else:
		decisions.select(data.decisions.size() - 1)
		show_decision(data.decisions.size() - 1)

func show_mobile_moves(options: Array) -> void:
	for old_row in move_rows.get_children():
		move_rows.remove_child(old_row)
		old_row.queue_free()
	move_rows.visible = not options.is_empty()
	for option in options:
		var row = Label.new()
		row.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		row.add_theme_font_size_override("font_size", 25)
		row.add_theme_constant_override("line_spacing", 5)
		var style = StyleBoxFlat.new()
		style.set_content_margin_all(15)
		style.bg_color = Color("192823") if move_rows.get_child_count() % 2 == 0 else Color("121e1b")
		style.border_color = Color("506c61")
		style.border_width_top = 2
		if option.played or option.selected:
			style.bg_color = Color("103a2d")
			style.border_color = Color("87edb1")
			style.border_width_left = 5
			row.add_theme_color_override("font_color", Color("87edb1"))
		row.add_theme_stylebox_override("normal", style)
		var status = tr("Eligible") if option.eligible else tr("Avoidable pickup")
		if option.played:
			status += " · " + tr("Played")
		if option.selected:
			status += " · " + tr("Highest value")
		row.text = "%s\n%s  %.6f\n%s" % [card_text(option.label), tr("Score"), option.score, status]
		move_rows.add_child(row)

func show_decision(index: int) -> void:
	var d = report.decisions[index]
	details.clear()
	details.text = tr("Hand when choosing: %s\nPile: %s\nEffective rank: %s\n%s\nIllegal hand cards: %s\nThe model chooses the highest value among eligible moves. This is not a probability.") % [names(d.hand), names(d.pile), str(d.effective_rank), tr("Proposed, not played yet") if d.pending else tr("Recorded move: ") + card_text(d.played), names(d.illegal)]
	if d.get("automatic", false):
		details.text = tr("Forced pickup: no valid card. No model score.") + "\n" + tr("Hand before pickup: %s\nFace-up: %s\nPile: %s\nEffective rank: %s") % [names(d.hand), names(d.faceup), names(d.pile), str(d.effective_rank)]
	var context = human_context(d.get("last_human"))
	if d.get("result") is Dictionary:
		context += pile_result(d.result) + "\n\n"
	details.text = context + details.text
	if Locale.mobile_view:
		decision_scroll.scroll_vertical = 0
		show_mobile_moves([] if d.get("automatic", false) else d.options)
		return
	table.clear()
	var root = table.create_item()
	for option in d.options:
		var item = table.create_item(root)
		item.set_text(0, card_text(option.label))
		item.set_text(1, "—" if option.score == null else "%.6f" % option.score)
		item.set_text(2, tr("Move") if option.played else tr("Highest value") if option.selected else "")
		item.set_text(3, tr("Eligible") if option.eligible else tr("Avoidable pickup"))
		if option.played or option.selected:
			for column in range(4):
				item.set_custom_color(column, Color(0.55, 0.95, 0.7))

func show_training(state: Dictionary) -> void:
	var text = Locale.text(str(state.get("message", tr("No training information.")))) + "\n\n"
	for key in ["state", "eligible_matches", "archived_matches", "human_matches", "human_examples", "model", "previous_model", "activated", "mse_before", "mse_after"]:
		if state.has(key):
			text += "%s: %s\n" % [Locale.text({"model": "Weight version", "previous_model": "Previously accepted weights"}.get(key, key.replace("_", " "))), Locale.text(str(state[key]))]
	text += "\n" + tr("Local engine · Python: %s") % Locale.python_command()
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
	ranking.name = tr("Models and weight versions")
	ranking.selection_enabled = true
	tabs.add_child(ranking)
	var comparison = VBoxContainer.new()
	comparison.name = tr("Comparison")
	tabs.add_child(comparison)
	comparison_button = Button.new()
	comparison_button.text = tr("Simulate 1,000 games: base vs learned")
	comparison_button.pressed.connect(func(): comparison_requested.emit())
	comparison.add_child(comparison_button)
	comparison_label = RichTextLabel.new()
	comparison_label.size_flags_vertical = Control.SIZE_EXPAND_FILL
	comparison.add_child(comparison_label)
	var history = VBoxContainer.new()
	history.name = tr("History")
	tabs.add_child(history)
	history_label = Label.new()
	history_label.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	history.add_child(history_label)
	history_limit = OptionButton.new()
	for label in ["Low · 10 MiB", "Medium · 100 MiB", "High · 500 MiB"]:
		history_limit.add_item(label)
	history.add_child(history_limit)
	var save_limit = Button.new()
	save_limit.text = tr("Save history limit")
	save_limit.pressed.connect(func():
		if history_limit.selected < 3:
			history_limit_requested.emit(["low", "medium", "high"][history_limit.selected]))
	history.add_child(save_limit)
	var open = Button.new()
	open.text = tr("Open history folder")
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
		history_limit.add_item(tr("Previous limit: %d MiB") % int(data.limit_mib))
		selected = 3
	history_limit.select(selected)
	history_label.text = tr("Saved games: %d\nUsage: %.2f MiB\nThe limit applies only to game history. No data is deleted: new games are not saved when full.\nModels, comparisons and exports use separate storage.") % [int(data.matches), float(data.used_bytes) / 1048576.0]

func show_comparison(data: Dictionary) -> void:
	comparison_button.disabled = data.get("state", "idle") in ["queued", "running"]
	var text = tr("Simulations do not train or replace your active weights. Games reaching the turn limit are counted separately.") + "\n\n"
	if data.get("experimental", false):
		text += tr("Candidate weights: trained on your games, but not activated in the game.") + "\n\n"
	for key in ["state", "played", "total", "base_wins", "learned_wins", "truncated", "candidate", "identical_weights", "seconds", "error"]:
		if data.has(key): text += "%s: %s\n" % [Locale.text({"model": "Weight version", "previous_model": "Previously accepted weights"}.get(key, key.replace("_", " "))), str(data[key])]
	for mode in data.get("by_rules", {}):
		var counts = data.by_rules[mode]
		text += "\n%s: base %d · learned %d · limit %d" % [mode, int(counts.base_wins), int(counts.learned_wins), int(counts.truncated)]
	comparison_label.text = text

func show_ranking(data: Dictionary) -> void:
	if data.has("error"):
		ranking.text = str(data.error)
		return
	var text = tr("BASE VS ESTRATEGA") + "\n\n"
	var position = 1
	for model in data.models:
		var finished = int(model.wins) + int(model.losses)
		var rate = 100.0 * float(model.wins) / maxi(1, finished)
		text += tr("%d. %s · %d wins · %d losses · %.1f %%") % [position, model.name, int(model.wins), int(model.losses), rate] + "\n\n"
		position += 1
	text += tr("%d games · %d unfinished at the %d-turn limit.") % [int(data.games), int(data.truncated), int(data.max_turns)] + "\n\n"
	text += tr("Percentages use completed games. Identical deals with models swapping seats, across decks and variants. This is the result of this benchmark, not an Elo rating.")
	ranking.text = text
