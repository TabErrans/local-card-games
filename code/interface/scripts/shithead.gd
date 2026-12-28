extends Control

const Zone = preload("res://scripts/card_zone.gd")
const Hand = preload("res://scripts/hand_zone.gd")
const DeckShuffle = preload("res://scripts/deck_shuffle.gd")
var shuffle_effect: Node2D
const LocalCard = preload("res://scripts/selectable_card.gd")
const CARD_BACK = "res://assets/spanish/card_back.svg"
var manager: CardManager
var zones: Dictionary = {}
var textures: Dictionary = {}
var live: Dictionary = {}
var moves: Array = []
var seed: int
var selection: Array = []
var blind: int = -1
var busy: bool = false
var current_deck: String = "french"
const RULES = "blocked-faceup-v8"
var current_variant: String = "classic"
var variant_selector: OptionButton
var three_selector: OptionButton
var three_mode: String = "transparent"
const DIFFICULTIES = ["easy", "medium", "hard", "adaptive"]
var difficulty: String = "adaptive"
var difficulty_selector: OptionButton
var swap: Dictionary = {}
var arranging: bool = false
var instructions: Label
var deck_selector: OptionButton
var persist: bool = DisplayServer.get_name() != "headless"
var timer: Timer
var learning_timer: Timer
var message: Label
var turn: Label
var counts: Label
var learning_state: Dictionary = {}
var menu: Control
var stock_view: VBoxContainer
var stock_counter: Label
var show_stock: CheckButton
var opponent: Label
var phase: Label
var play: Button
var pickup: Button
var block: Button
var repetitions: Label
var hand_scroll: ScrollContainer
var swipe_cards: Array = []
var swipe_zone := ""
var swap_target: Control
var swipe_preview: Control
var swipe_ready := false
var hand_canvas: Control
var help_dialog: AcceptDialog
var developer_window: Window
var comparison_timer: Timer
var desktop_labels: Array[Label] = []
var menu_button: Button
var pile_button: Button
var pile_popup: AcceptDialog
var pile_content: VBoxContainer
var reveal_seconds: float = 1.6
var history_window: AcceptDialog

func label(text: String, pos: Vector2, font_size: int = 18) -> Label:
	var l = Label.new()
	l.text = text
	l.position = pos
	l.add_theme_font_size_override("font_size", font_size)
	manager.add_child(l)
	return l

func button(text: String, pos: Vector2, action: Callable) -> Button:
	var b = Button.new()
	b.text = text
	b.position = pos
	b.custom_minimum_size = Vector2(150, 40)
	b.pressed.connect(action)
	manager.add_child(b)
	return b

func _ready() -> void:
	Locale.apply_view()
	manager = CardManager.new()
	manager.card_size = Vector2(78, 120)
	manager.card_factory_scene = preload("res://scenes/card_factory.tscn")
	add_child(manager)
	desktop_labels.append(label(tr("SHITHEAD · TWO PLAYERS · OFFLINE"), Vector2(28, 12), 14))
	desktop_labels.append(label(tr("Get rid of your cards"), Vector2(28, 35), 30))
	menu_button = button(tr("Menu ▾"), Vector2(28, 84), toggle_menu)
	deck_selector = OptionButton.new()
	deck_selector.position = Vector2(192, 84)
	deck_selector.size = Vector2(270, 40)
	for title in [tr("French · 52 cards"), tr("Spanish · 40 cards"), tr("Spanish · 48 cards")]:
		deck_selector.add_item(title)
	deck_selector.item_selected.connect(change_deck)
	manager.add_child(deck_selector)
	variant_selector = OptionButton.new()
	variant_selector.position = Vector2(660, 136)
	variant_selector.size = Vector2(570, 32)
	variant_selector.add_item(tr("Classic · four matching table cards clear the pile"))
	variant_selector.add_item(tr("Variant · four matching hand cards leave the game"))
	variant_selector.item_selected.connect(change_variant)
	manager.add_child(variant_selector)
	three_selector = OptionButton.new()
	three_selector.add_item(tr("3 · Transparent (base)"))
	three_selector.add_item(tr("3 · Copy rank and effect"))
	three_selector.item_selected.connect(change_three)
	manager.add_child(three_selector)
	difficulty_selector = OptionButton.new()
	for label in [tr("Easy · Base"), tr("Medium · Estratega"), tr("Hard · Maestro"), tr("Adaptive · your games")]:
		difficulty_selector.add_item(label)
	difficulty_selector.select(DIFFICULTIES.find(difficulty))
	difficulty_selector.item_selected.connect(change_difficulty)
	manager.add_child(difficulty_selector)
	create_menu()
	create_stock()
	opponent = label(tr("Neural player"), Vector2(28, 140), 21)
	desktop_labels.append(label(tr("Opponent's table · face-up over face-down"), Vector2(28, 174), 15))
	desktop_labels.append(label(tr("Opponent's hand"), Vector2(360, 174), 15))
	create_zone("opponent_face_down", manager, Vector2(28, 218), 3)
	create_zone("opponent_face_up", manager, Vector2(28, 200), 3)
	zones.opponent_face_up.z_index = 2
	create_zone("opponent_hand", manager, Vector2(360, 200), 3)
	counts = label("", Vector2(28, 350), 18)
	counts.size.x = 450
	counts.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	create_zone("pile", manager, Vector2(530, 344), 4)
	pile_button = button("", Vector2(530, 344), show_pile)
	pile_button.flat = true
	pile_button.size = Vector2(90, 130)
	pile_button.tooltip_text = tr("View pile")
	pile_popup = AcceptDialog.new()
	pile_popup.title = tr("Pile")
	pile_popup.get_ok_button().custom_minimum_size = Vector2(140, 64)
	pile_popup.get_ok_button().add_theme_font_size_override("font_size", 26)
	pile_popup.confirmed.connect(resume_after_pile)
	pile_popup.canceled.connect(resume_after_pile)
	add_child(pile_popup)
	turn = label("", Vector2(28, 442), 20)
	message = label("", Vector2(28, 476), 17)
	message.size = Vector2(1200, 46)
	message.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	desktop_labels.append(label(tr("Your table · face-up over face-down"), Vector2(28, 533), 16))
	create_zone("face_down", manager, Vector2(28, 583), 3)
	create_zone("face_up", manager, Vector2(28, 565), 3)
	zones.face_up.z_index = 2
	phase = label(tr("Your hand"), Vector2(360, 533), 16)
	hand_scroll = load("res://scripts/hand_scroll.gd").new()
	hand_scroll.position = Vector2(360, 565)
	hand_scroll.size = Vector2(890, 250)
	hand_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	hand_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	manager.add_child(hand_scroll)
	hand_scroll.swipe_started.connect(begin_swipe)
	hand_scroll.swipe_moved.connect(move_swipe)
	hand_scroll.swipe_ended.connect(end_swipe)
	hand_canvas = Control.new()
	hand_canvas.custom_minimum_size = Vector2(855, 130)
	hand_scroll.add_child(hand_canvas)
	create_zone("hand", hand_canvas, Vector2(5, 6), 9)
	play = button(tr("Play selection"), Vector2(28, 740), play_selection)
	play.custom_minimum_size = Vector2(280, 58)
	play.add_theme_font_size_override("font_size", 23)
	for state in ["normal", "hover", "pressed", "disabled"]:
		var style = StyleBoxFlat.new()
		style.bg_color = Color("246b55") if state == "normal" else Color("328b6e") if state == "hover" else Color("184b3d") if state == "pressed" else Color("263c34")
		style.set_corner_radius_all(12)
		play.add_theme_stylebox_override(state, style)
	pickup = button(tr("Pick up pile"), Vector2(210, 740), pickup_pile)
	block = button(tr("Claim blocked-game draw"), Vector2(28, 810), claim_block)
	block.custom_minimum_size = Vector2(280, 40)
	repetitions = label("", Vector2(330, 825), 15)
	instructions = label(tr("Play a legal card. If none is playable, the pile is picked up automatically. Face-down cards are revealed blindly."), Vector2(28, 840), 16)
	help_dialog = AcceptDialog.new()
	help_dialog.title = tr("Rules for this version")
	help_dialog.dialog_text = tr("French (52) or Spanish (40/48). Get rid of all your cards to win.\n\nEach player has 3 face-down, 3 face-up and 3 hand cards. Swap hand and face-up cards before confirming Start game. The lowest sorted hand starts; 2 and 3 count last. The starter may play any legal card.\n\nPlay matching cards equal to or above the pile. Ace is high.\n2 resets. 3 is transparent: it keeps the previous rank without repeating its effect.\n10 (Spanish jack) clears the pile and lets you play again.\n2, 3 and 10 can always be played.\n7 allows 7 or below. 8 requires the same player to continue with 8 or above, or 2/3/10; otherwise pick up the pile.\nClassic: four consecutive matching cards clear the pile and grant another turn; the move must be legal.\nVariant: four matching cards in hand leave the game automatically without spending a turn or clearing the pile. Four matching table cards clear the pile when both players contributed (1+3, 2+2, 1+2+1…).\n\nDraw up to three while the deck has cards, before an extra turn. Winning with your final card takes precedence.\nWhen your hand and deck are empty, use face-up cards, then face-down cards blindly. An illegal blind card must be picked up along with the pile.\n\nCompleted games train the model locally. The model stays fixed during each game.\nIf a legal card is available you must play. Otherwise pick up automatically and pass the turn. Blocked face-up cards stay on the table when picking up the pile.")
	help_dialog.dialog_text += "\n\n" + tr("Optional three variant: copy the previous rank and effect. On an eight you must keep playing. Only printed ranks count for clearing four of a kind.")
	add_child(help_dialog)
	timer = Timer.new()
	timer.one_shot = true
	timer.wait_time = 1.0
	timer.timeout.connect(func(): request_action("agent"))
	add_child(timer)
	learning_timer = Timer.new()
	learning_timer.wait_time = 3
	learning_timer.timeout.connect(poll_learning)
	add_child(learning_timer)
	comparison_timer = Timer.new()
	comparison_timer.wait_time = 1
	comparison_timer.timeout.connect(refresh_comparison)
	add_child(comparison_timer)
	if Locale.mobile_view:
		configure_mobile()
	learning_timer.start()
	if persist and FileAccess.file_exists("user://shithead_actual.json"):
		var saved = Locale.decode_json(FileAccess.get_file_as_string("user://shithead_actual.json"))
		if saved is Dictionary and saved.get("rules", "base-v1") != RULES:
			DirAccess.make_dir_recursive_absolute("user://archive")
			var path_file = "user://archive/game-previous-%s-%s.json" % [str(saved.get("seed", 0)), str(Time.get_unix_time_from_system())]
			var file_previous = FileAccess.open(path_file, FileAccess.WRITE)
			if file_previous:
				file_previous.store_string(JSON.stringify(saved))
				file_previous.close()
				new_game()
				message.text = tr("Previous game archived. Blocked face-up cards stay on the table when picking up.")
			else:
				message.text = tr("Could not archive the previous game; it has been preserved unchanged.")
		elif saved is Dictionary and saved.has("seed") and saved.has("moves"):
			difficulty = saved.get("difficulty", "adaptive")
			difficulty_selector.select(DIFFICULTIES.find(difficulty))
			seed = int(saved.seed)
			three_mode = saved.get("three_mode", "transparent")
			three_selector.select(1 if three_mode == "copy_effect" else 0)
			current_variant = saved.get("variant", "classic")
			variant_selector.select(1 if current_variant == "auto_four" else 0)
			current_deck = saved.get("deck", "french")
			deck_selector.select(["french", "spanish", "spanish48"].find(current_deck))
			moves = saved.moves
			request_action("state")
		else:
			new_game()
	else:
		new_game()

	if not Locale.table_view_state.is_empty():
		var restored = Locale.table_view_state
		Locale.table_view_state = {}
		if int(restored.seed) == seed:
			live = restored.live
			arranging = restored.arranging
			render_state()

func create_zone(name: String, parent: Node, pos: Vector2, columns: int) -> void:
	var z = Hand.new() if name == "hand" else Zone.new()
	z.position = pos
	z.columns = columns
	z.enable_drop_zone = false
	parent.add_child(z)
	zones[name] = z
	z.selected_card.connect(func(info): select_card(name, info))

func texture(path: String) -> Texture2D:
	if not textures.has(path):
		textures[path] = load(path)
	return textures[path]

func card(info: Dictionary, z: CardContainer) -> void:
	var c = LocalCard.new()
	for name in ["FrontFace", "BackFace"]:
		var face = Control.new()
		face.name = name
		face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var image = TextureRect.new()
		image.name = "TextureRect"
		image.mouse_filter = Control.MOUSE_FILTER_IGNORE
		image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		face.add_child(image)
		c.add_child(face)
	var dimensions = manager.card_size
	if Locale.mobile_view and not live.preparing and not live.finished and z in [zones.hand, zones.face_up, zones.face_down]:
		dimensions = Vector2(144, 222)
	c.card_size = dimensions
	c.size = dimensions
	c.card_info = info
	c.card_name = info.name
	c.tooltip_text = Locale.text(info.name + " " + info.get("suit", ""), current_deck)
	z.cards_node.add_child(c)
	c.set_faces(texture(info.image), texture(CARD_BACK))
	z.add_card(c)
	if z == zones.get("hand"):
		var shadow = Panel.new()
		shadow.size = dimensions
		shadow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var style = StyleBoxFlat.new()
		style.bg_color = Color("fffdf1")
		style.shadow_color = Color(0, 0, 0, 0.6)
		style.shadow_size = 7
		style.shadow_offset = Vector2(0, 5)
		style.set_corner_radius_all(5)
		shadow.add_theme_stylebox_override("panel", style)
		c.get_node("FrontFace").add_child(shadow)
		c.get_node("FrontFace").move_child(shadow, 0)
		var badge = Label.new()
		var rank = int(info.value)
		badge.text = "A" if rank == 1 else "J" if rank == 11 else "Q" if rank == 12 else "K" if rank == 13 else str(rank)
		if current_deck != "french" and rank != 1:
			badge.text = str(rank)
		badge.position = Vector2(3, 3)
		badge.add_theme_font_size_override("font_size", 32 if Locale.mobile_view else 23)
		var background = StyleBoxFlat.new()
		background.bg_color = Color("193f35")
		background.set_content_margin_all(4)
		background.set_corner_radius_all(4)
		badge.add_theme_stylebox_override("normal", background)
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.get_node("FrontFace").add_child(badge)

func hidden_card(index: int) -> Dictionary:
	return {"name": tr("Face-down card"), "image": CARD_BACK, "index": index}

func change_deck(index: int) -> void:
	menu.hide()
	var chosen = ["french", "spanish", "spanish48"][index]
	if chosen == current_deck:
		return
	if live.is_empty() or live.finished:
		current_deck = chosen
		new_game()
		return
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("Change deck")
	dialog.dialog_text = tr("Changing the deck starts a new game. Continue?")
	add_child(dialog)
	dialog.confirmed.connect(func(): current_deck = chosen; new_game(); dialog.queue_free())
	dialog.canceled.connect(func(): deck_selector.select(["french", "spanish", "spanish48"].find(current_deck)); dialog.queue_free())
	dialog.popup_centered()

func change_variant(index: int) -> void:
	menu.hide()
	var chosen = "auto_four" if index == 1 else "classic"
	if chosen == current_variant:
		return
	if live.is_empty() or live.finished:
		current_variant = chosen
		new_game()
		return
	timer.stop()
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("Change variant")
	dialog.dialog_text = tr("The variant applies to a new game. Deal again?")
	add_child(dialog)
	dialog.confirmed.connect(func(): current_variant = chosen; new_game(); dialog.queue_free())
	dialog.canceled.connect(func():
		variant_selector.select(1 if current_variant == "auto_four" else 0)
		if not live.finished and live.turn == 1:
			timer.start()
		dialog.queue_free())
	dialog.popup_centered()

func confirm_new_game() -> void:
	if live.is_empty() or live.finished:
		new_game()
		return
	timer.stop()
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("New game")
	dialog.dialog_text = tr("Leave this unfinished game and deal again? Only finished games train the model.")
	add_child(dialog)
	dialog.confirmed.connect(func(): new_game(); dialog.queue_free())
	dialog.canceled.connect(func():
		if not live.finished and live.turn == 1:
			timer.start()
		dialog.queue_free())
	dialog.popup_centered()

func new_game() -> void:
	timer.stop()
	seed = randi()
	moves = []
	arranging = false
	selection = []
	blind = -1
	request_action("state")
	if not live.is_empty() and live.get("preparing", false) and Locale.table_view_state.is_empty():
		shuffle_effect = DeckShuffle.new(self)
		shuffle_effect.position = get_viewport_rect().size * 0.5
		shuffle_effect.completed.connect(finish_shuffle)
		add_child(shuffle_effect)
		stock_view.modulate.a = 0.0
		phase.hide()
		opponent.hide()

func finish_shuffle() -> void:
	if not is_instance_valid(shuffle_effect):
		return
	for card_node in shuffle_effect.destinations:
		card_node.show()
	shuffle_effect.hide()
	shuffle_effect.queue_free()
	shuffle_effect = null
	stock_view.modulate.a = 1.0
	phase.show()
	opponent.show()

func execute_request(request: Dictionary) -> Dictionary:
	return Locale.local_request("shithead", request)

func request_action(action: String, move: Dictionary = {}) -> void:
	if busy:
		return
	finish_shuffle()
	busy = true
	var r = execute_request({"action": action, "seed": seed, "deck": current_deck, "rules": RULES, "variant": current_variant, "three_mode": three_mode, "difficulty": difficulty, "moves": moves, "move": move})
	busy = false
	if r.has("error"):
		message.show()
		message.text = r.error
		return
	if persist:
		var file = FileAccess.open("user://shithead_actual.json", FileAccess.WRITE)
		if file:
			file.store_string(JSON.stringify({"seed": seed, "deck": current_deck, "rules": RULES, "variant": current_variant, "three_mode": three_mode, "difficulty": difficulty, "moves": r.moves}))
			file.close()
	if r.get("revelation") is Dictionary and not live.is_empty():
		await animate_reveal(r.revelation)
	apply_result(r)

func apply_result(result: Dictionary) -> void:
	live = result
	difficulty = live.get("difficulty", difficulty)
	difficulty_selector.select(DIFFICULTIES.find(difficulty))
	swap.clear()
	moves = live.moves
	selection = []
	blind = -1
	busy = false
	menu_button.disabled = false
	pile_button.disabled = false
	render_state()
	if OS.get_name() == "Android" and "--cards-ci-smoke" in OS.get_cmdline_user_args():
		print("CARDS_ANDROID_SMOKE_OK")

func animate_reveal(event: Dictionary) -> void:
	busy = true
	live = live.duplicate(true)
	live.pile_event = null
	live.pile = [event.card]
	live.full_pile = event.pile
	live.pile_size = event.pile.size()
	live.face_down[int(event.player)][int(event.index)] = false
	render_state()
	timer.stop()
	for zone in zones.values():
		zone.interactive = false
		zone._update_card_states()
	play.disabled = true
	block.disabled = true
	menu_button.disabled = true
	pile_button.disabled = true
	await get_tree().create_timer(reveal_seconds).timeout

func toggle_menu() -> void:
	if busy: return
	if menu.visible: menu.hide()
	else: menu.popup()

func resume_table() -> void:
	if busy or menu.visible or live.is_empty(): return
	for child in get_children():
		if child is Window and child.visible: return
	if not live.finished and live.turn == 1:
		timer.start()

func get_history_window() -> AcceptDialog:
	if not is_instance_valid(history_window):
		history_window = load("res://scripts/history_panel.gd").new()
		add_child(history_window)
		history_window.confirmed.connect(func(): resume_table.call_deferred())
		history_window.canceled.connect(func(): resume_table.call_deferred())
	return history_window

func open_stats() -> void:
	menu.hide()
	timer.stop()
	get_history_window().show_stats(execute_request({"action": "player_stats"}))

func open_export() -> void:
	menu.hide()
	timer.stop()
	get_history_window().show_export(execute_request({"action": "history_export"}))

func poll_learning() -> void:
	if busy:
		return
	var r = execute_request({"action": "learning"})
	if not r.has("error"):
		learning_state = r
		update_developer_learning()
		if r.state in ["ready", "error"]:
			learning_timer.stop()

func layout_player_area() -> void:
	var expanded = not live.preparing and not live.finished
	if not Locale.mobile_view:
		message.size.y = 70 if expanded else 46
		return
	message.size.y = 145 if expanded else 98
	zones.face_up.position.y = 835 if expanded else 785
	zones.face_down.position.y = zones.face_up.position.y + 18
	for zone in [zones.face_up, zones.face_down]:
		zone.step.x = 164 if expanded else 138
	phase.position.y = 1090 if expanded else 1005
	hand_scroll.position.y = 1140 if expanded else 1050
	hand_scroll.size.y = 276 if expanded else 250
	zones.hand.card_width = 144 if expanded else 120
	zones.hand.step.y = 230 if expanded else 205

func render_state() -> void:
	finish_shuffle()
	hand_scroll.cancel_gesture()
	layout_player_area()
	Card.hovering_card_count = 0
	Card.holding_card_count = 0
	for z in zones.values():
		z.clear_cards()
		z.interactive = false
	var human = live.turn == 0 and not live.finished
	for name in ["hand", "face_up", "face_down"]:
		zones[name].interactive = human and (live.phase == name or (live.get("preparing", false) and arranging and name in ["hand", "face_up"]))
	for info in live.face_up[1]:
		card(info, zones.opponent_face_up)
	for i in range(3):
		if live.face_down[1][i]:
			card(hidden_card(i), zones.opponent_face_down)
	for i in range(mini(3, int(live.opponent_hand))):
		card(hidden_card(i), zones.opponent_hand)
	if not live.pile.is_empty():
		card(live.pile[-1], zones.pile)
	for info in live.face_up[0]:
		card(info, zones.face_up)
	for i in range(3):
		if live.face_down[0][i]:
			card(hidden_card(i), zones.face_down)
	for info in sorted_hand():
		card(info, zones.hand)
	hand_canvas.custom_minimum_size = Vector2(zones.hand.content_width(), zones.hand.content_height())
	opponent.text = tr("%s · Hand: %d cards · Total left: %d") % [Locale.text(live.get("opponent_name", "Neural player")), live.opponent_hand, live.remaining[1]]
	counts.text = tr("Pile: %d cards\nRemoved: %d") % [live.pile_size, live.burned]
	stock_counter.text = tr("%d left to draw") % int(live.stock)
	turn.text = (tr("You won!") if live.winner == 0 else tr("The neural player wins")) if live.finished else (tr("Your turn · play from ") + Locale.text(live.phase) if human else tr("The neural player is choosing…"))
	if live.get("blocked", false):
		turn.text = tr("Draw by repetition · no winner")
	turn.visible = live.finished
	message.visible = false
	counts.hide()
	instructions.visible = false
	if live.get("preparing", false):
		turn.text = tr("Setup · swap hand and face-up cards") if human else tr("The neural player is arranging its cards…")
		instructions.text = tr("Click a hand card and a face-up card to swap them. Repeat, then press Start game.")
	else:
		instructions.text = tr("Play a legal card. If none is playable, the pile is picked up automatically. Face-down cards are revealed blindly.")
	message.text = Locale.text(live.message, current_deck)
	timer.wait_time = 1.0
	if not live.finished and live.get("pile_event") is Dictionary:
		var event = live.pile_event
		var outcome = tr("Pile cleared")
		if event.collector != null:
			outcome = (tr("You picked up the pile (%d)") if event.collector == 0 else tr("AI picked up the pile (%d)")) % int(event.size)
		message.text = Locale.pile_action(event, current_deck) + "\n" + outcome + " · " + (tr("Your turn") if human else tr("AI’s turn"))
		message.show()
		timer.wait_time = 2.4
	if live.get("history") is Dictionary and not live.history.get("saved", true):
		message.show()
		message.text = tr("History full: this game was not saved or used for training. Check Developer → History.")
	learning_state = live.learning
	update_developer_learning()
	update_buttons()
	if Locale.mobile_view:
		opponent.text = (tr("Opponent · %d")) % live.opponent_hand
		counts.text = (tr("Pile · %d")) % live.pile_size
		stock_counter.text = str(int(live.stock))
	if live.finished or live.learning.state == "training":
		learning_timer.start()
	else:
		learning_timer.stop()
	if not live.finished and live.turn == 1:
		timer.start()

func card_at(zone: String, point: Vector2) -> Control:
	if zone == "hand" and not hand_scroll.get_global_rect().has_point(point):
		return null
	var cards: Array = zones[zone]._held_cards
	for i in range(cards.size() - 1, -1, -1):
		if cards[i].visible and cards[i].get_global_rect().has_point(point):
			return cards[i]
	return null

func begin_swipe(point: Vector2) -> void:
	if busy or live.is_empty() or live.finished or live.turn != 0:
		return
	if live.preparing and not arranging:
		return
	for zone in (["hand", "face_up"] if live.preparing else [live.phase]):
		var c = card_at(zone, point)
		if c:
			swipe_zone = zone
			var id = swipe_id(c)
			swipe_cards = selection.duplicate() if selection.has(id) else [id]
			hand_scroll.has_card = true
			hand_scroll.swapping = live.preparing
			return

func swipe_id(card_node: Control) -> int:
	# Face-down slots keep their original indices even after other slots are used.
	return int(card_node.card_info.index) if swipe_zone == "face_down" else int(card_node.card_info.id)

func swipe_action() -> Dictionary:
	if swipe_zone == "face_down":
		return {"kind":"blind", "index":swipe_cards[0]}
	return {"kind":"play", "cards":swipe_cards}

func other_zone() -> String:
	return "face_up" if swipe_zone == "hand" else "hand"

func highlight_swap(target: Control) -> void:
	if swap_target != null:
		var selected = not swap.is_empty() and int(swap.id) == int(swap_target.card_info.id)
		swap_target.modulate = Color(0.65, 1, 0.73) if selected else Color.WHITE
	swap_target = target
	if target != null:
		target.modulate = Color("87ffc0")

func move_swipe(offset: Vector2) -> void:
	if not is_instance_valid(swipe_preview):
		swipe_preview = Control.new()
		swipe_preview.mouse_filter = Control.MOUSE_FILTER_IGNORE
		swipe_preview.z_index = 500
		add_child(swipe_preview)
		for c in zones[swipe_zone]._held_cards:
			if swipe_id(c) in swipe_cards:
				c.was_pressed = false
				c.modulate.a = 0.25
				var image = TextureRect.new()
				image.mouse_filter = Control.MOUSE_FILTER_IGNORE
				image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
				image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
				image.texture = texture(c.card_info.image)
				image.size = c.size
				swipe_preview.add_child(image)
				image.global_position = c.global_position
	swipe_preview.position = offset
	if live.preparing:
		highlight_swap(card_at(other_zone(), hand_scroll.origin + offset))
		swipe_preview.modulate.a = 0.72
		play.disabled = true
		play.text = tr("Release to swap") if swap_target else tr("Drop on another card")
		return
	var legal = is_legal(swipe_action())
	swipe_ready = legal and -offset.y >= manager.card_size.y * 0.6
	swipe_preview.modulate = Color.WHITE if legal else Color("ff9696")
	if swipe_zone == "face_down":
		phase.text = tr("Release to reveal") if swipe_ready else tr("Swipe up to reveal")
	else:
		phase.text = tr("Release to play") if swipe_ready else tr("Swipe up to play") if legal else tr("Invalid play")

func end_swipe(commit: bool) -> void:
	if not is_instance_valid(swipe_preview):
		swipe_cards = []
		return
	var action = swipe_action()
	swipe_cards = []
	swipe_preview.hide()
	swipe_preview.queue_free()
	swipe_preview = null
	for c in zones[swipe_zone]._held_cards:
		c.modulate.a = 1.0
	if live.preparing:
		var target = swap_target
		highlight_swap(null)
		if commit and target and arranging and not busy and live.turn == 0:
			swap = {"zone": swipe_zone, "id": action.cards[0]}
			select_swap(other_zone(), target.card_info)
		update_buttons()
		return
	var submit = commit and swipe_ready and not busy and live.turn == 0 and not live.finished and is_legal(action)
	swipe_ready = false
	update_buttons()
	if submit:
		request_action("play", action)

func select_card(zone: String, info: Dictionary) -> void:
	if busy or live.finished or live.turn != 0:
		return
	if live.get("preparing", false):
		if arranging:
			select_swap(zone, info)
		return
	if zone != live.phase:
		return
	if zone == "face_down":
		blind = int(info.index)
	else:
		var id = int(info.id)
		if selection.has(id):
			selection.erase(id)
		else:
			var face_up = live.hand if zone == "hand" else live.face_up[0]
			for c in face_up:
				if selection.has(int(c.id)) and c.value != info.value:
					selection.clear()
					break
			selection.append(id)
		selection.sort()
	for c in zones[zone]._held_cards:
		var highlighted = int(c.card_info.index) == blind if zone == "face_down" else selection.has(int(c.card_info.id))
		c.modulate = Color(0.65, 1, 0.73) if highlighted else Color.WHITE
		c.get_node("FrontFace").position.y = -10 if highlighted else 0
	update_buttons()

func select_swap(zone: String, info: Dictionary) -> void:
	if zone not in ["hand", "face_up"]:
		return
	if swap.is_empty() or swap.zone == zone:
		if not swap.is_empty() and int(swap.id) == int(info.id):
			swap.clear()
		else:
			swap = {"zone": zone, "id": int(info.id)}
	else:
		var hand_id = int(info.id) if zone == "hand" else int(swap.id)
		var visible_id = int(info.id) if zone == "face_up" else int(swap.id)
		var im = -1
		var iv = -1
		for i in range(live.hand.size()):
			if int(live.hand[i].id) == hand_id:
				im = i
		for i in range(live.face_up[0].size()):
			if int(live.face_up[0][i].id) == visible_id:
				iv = i
		if im >= 0 and iv >= 0:
			var previous = live.hand[im]
			live.hand[im] = live.face_up[0][iv]
			live.face_up[0][iv] = previous
		swap.clear()
		render_state()
	for name in ["hand", "face_up"]:
		for c in zones[name]._held_cards:
			var highlighted = not swap.is_empty() and swap.zone == name and int(c.card_info.id) == int(swap.id)
			c.modulate = Color(0.65, 1, 0.73) if highlighted else Color.WHITE

func action_play() -> Dictionary:
	if live.get("preparing", false):
		var ids: Array = []
		for c in live.face_up[0]:
			ids.append(int(c.id))
		ids.sort()
		return {"kind": "setup", "face_up": ids}
	if live.get("phase", "") == "face_down":
		return {"kind": "blind", "index": blind}
	return {"kind": "play", "cards": selection.duplicate()}

func action_pickup() -> Dictionary:
	return {"kind": "pickup"}

func is_legal(a: Dictionary) -> bool:
	for allowed in live.get("legal_actions", []):
		if allowed.kind != a.kind:
			continue
		if a.kind == "setup":
			var equal = allowed.face_up.size() == a.face_up.size()
			if equal:
				for i in range(a.face_up.size()):
					if int(allowed.face_up[i]) != int(a.face_up[i]):
						equal = false
			if equal:
				return true
		if a.kind == "blind" and int(allowed.index) == int(a.index):
			return true
		if a.kind == "pickup" and int(allowed.get("card", -1)) == int(a.get("card", -1)):
			return true
		if a.kind == "play" and allowed.cards.size() == a.cards.size():
			var equal = true
			for i in range(a.cards.size()):
				if int(allowed.cards[i]) != int(a.cards[i]):
					equal = false
			if equal:
				return true
	return false

func update_buttons() -> void:
	play.visible = live.finished or (live.preparing and live.turn == 0)
	phase.text = (tr("Your hand · %d") if Locale.mobile_view else tr("Your hand · %d cards")) % live.hand.size()
	pickup.visible = false
	var count = int(live.get("repetitions", 0))
	block.visible = not live.finished and count >= 2
	block.disabled = not live.get("can_claim_block", false)
	repetitions.visible = block.visible
	repetitions.text = tr("Same position: %d / 3") % count
	var style = play.get_theme_stylebox("normal") as StyleBoxFlat
	style.bg_color = Color("32966c") if live.finished else Color("246b55")
	style.border_color = Color("a0efc3")
	style.set_border_width_all(2 if live.finished else 0)
	if live.finished:
		play.text = tr("Play again  ↻")
		play.disabled = false
		return
	if live.preparing:
		play.text = tr("Start  ▶") if arranging else tr("Arrange cards")
	elif live.turn == 0:
		if live.phase == "face_down":
			phase.text = tr("Swipe up to reveal")
		elif live.phase == "face_up":
			phase.text = tr("Swipe up to play a face-up card")
		else:
			phase.text += " · " + tr("Swipe up to play")
	play.disabled = not is_legal(action_play())
	pickup.disabled = not is_legal(action_pickup())

func play_selection() -> void:
	if live.finished:
		new_game()
		return
	if live.get("preparing", false) and not arranging:
		arranging = true
		render_state()
		play.tooltip_text = tr("Drag a hand card onto a face-up card or tap both to swap. Then start the game.")
		return
	play.tooltip_text = ""
	request_action("play", action_play())

func pickup_pile() -> void:
	request_action("play", action_pickup())

func open_developer() -> void:
	if busy or live.is_empty():
		return
	timer.stop()
	var result = execute_request({"action": "developer", "rules": RULES, "variant": current_variant, "three_mode": three_mode, "difficulty": difficulty, "seed": seed, "deck": current_deck, "moves": moves})
	if result.has("error"):
		message.show()
		message.text = result.error
		if not live.finished and live.turn == 1:
			timer.start()
		return
	if not is_instance_valid(developer_window):
		developer_window = load("res://scripts/developer.gd").new()
		add_child(developer_window)
		developer_window.comparison_requested.connect(func():
			developer_window.show_comparison(execute_request({"action": "compare_start"}))
			comparison_timer.start())
		developer_window.history_limit_requested.connect(func(capacity): developer_window.show_history(execute_request({"action": "history_limit", "capacity": capacity})))
		developer_window.inspection_closed.connect(func():
			if not live.finished and live.turn == 1:
				timer.start())
	developer_window.load_report(result)
	developer_window.show_ranking(execute_request({"action": "ranking"}))
	developer_window.show_history(execute_request({"action": "history"}))
	refresh_comparison()
	poll_learning()
	update_developer_learning()
	developer_window.popup_centered(Vector2i(672, 1280) if Locale.mobile_view else Vector2i(1050, 720))

func create_menu() -> void:
	menu = load("res://scripts/table_menu.gd").new()
	add_child(menu)
	var margin = MarginContainer.new()
	for edge in ["left", "right", "top", "bottom"]:
		margin.add_theme_constant_override("margin_" + edge, 14)
	menu.panel.add_child(margin)
	var items = VBoxContainer.new()
	items.add_theme_constant_override("separation", 16 if Locale.mobile_view else 10)
	var scroll = preload("res://scripts/touch_scroll.gd").new() if Locale.mobile_view else ScrollContainer.new()
	scroll.name = "MenuScroll"
	scroll.custom_minimum_size = Vector2(620, 1120) if Locale.mobile_view else Vector2(580, 660)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	margin.add_child(scroll)
	items.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(items)
	menu.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 20)
	menu.about_to_popup.connect(func():
		finish_shuffle()
		if is_instance_valid(timer): timer.stop())
	menu.closed.connect(func(): resume_table.call_deferred())
	var view = OptionButton.new()
	view.add_item(tr("Desktop view"))
	view.add_item(tr("Mobile · portrait"))
	view.select(1 if Locale.mobile_view else 0)
	view.item_selected.connect(func(index):
		menu.hide()
		Locale.table_view_state = {"live": live.duplicate(true), "arranging": arranging, "seed": seed}
		Locale.choose_view(index == 1)
		get_tree().reload_current_scene.call_deferred())
	items.add_child(view)
	var new_game = Button.new()
	new_game.text = tr("New game")
	new_game.pressed.connect(func(): menu.hide(); confirm_new_game())
	items.add_child(new_game)
	for pair in [[tr("Player stats"), open_stats], [tr("Export history"), open_export]]:
		var action_button = Button.new()
		action_button.text = pair[0]
		action_button.pressed.connect(pair[1])
		items.add_child(action_button)
	var lang = OptionButton.new()
	lang.add_item("Idioma · Español")
	lang.add_item("Language · English")
	lang.select(1 if Locale.language == "en" else 0)
	lang.item_selected.connect(func(index):
		Locale.choose("en" if index == 1 else "es")
		menu.hide()
		get_tree().reload_current_scene.call_deferred())
	items.add_child(lang)
	var capacity_title = Label.new()
	capacity_title.text = tr("Game history capacity")
	items.add_child(capacity_title)
	var capacity = OptionButton.new()
	for label in ["Low · 10 MiB", "Medium · 100 MiB", "High · 500 MiB"]:
		capacity.add_item(label)
	var current = execute_request({"action": "history"})
	var level = ["low", "medium", "high"].find(current.get("capacity", "medium"))
	if level < 0:
		capacity.add_item(tr("Previous limit: %d MiB") % int(current.get("limit_mib", 100)))
		level = 3
	capacity.select(level)
	menu.about_to_popup.connect(func():
		var saved = execute_request({"action": "history"})
		var index = ["low", "medium", "high"].find(saved.get("capacity", "custom"))
		if index >= 0: capacity.select(index))
	capacity.item_selected.connect(func(index):
		if index < 3:
			var result = execute_request({"action": "history_limit", "capacity": ["low", "medium", "high"][index]})
			if result.has("error"):
				message.show()
				message.text = result.error
		menu.hide())
	items.add_child(capacity)
	var game_name = OptionButton.new()
	game_name.add_item(tr("Game · Shithead"))
	game_name.add_item(tr("Game · Brisca / decks"))
	game_name.item_selected.connect(func(index):
		if index == 1:
			menu.hide()
			timer.stop()
			get_tree().change_scene_to_file("res://scenes/brisca.tscn"))
	items.add_child(game_name)
	for pair in [[tr("Difficulty"), difficulty_selector], [tr("Deck"), deck_selector], [tr("Variant"), variant_selector], [tr("Three rule"), three_selector]]:
		var title = Label.new()
		title.text = pair[0]
		items.add_child(title)
		pair[1].reparent(items)
		pair[1].item_selected.connect(func(_index): menu.hide())
	show_stock = CheckButton.new()
	show_stock.text = tr("Show draw pile and remaining cards")
	show_stock.button_pressed = true
	items.add_child(show_stock)
	show_stock.toggled.connect(func(enabled):
		stock_view.visible = enabled
		if persist:
			var settings = ConfigFile.new()
			settings.load("user://interface.cfg")
			settings.set_value("table", "show_deck", enabled)
			settings.save("user://interface.cfg"))
	for pair in [[tr("Rules"), func(): help_dialog.popup_centered(Vector2i(700, 500))], ["Developer", open_developer]]:
		var b = Button.new()
		b.text = pair[0]
		var action: Callable = pair[1]
		b.pressed.connect(func(): menu.hide(); action.call())
		items.add_child(b)
	var version_label = Label.new()
	version_label.name = "GameVersion"
	version_label.text = "Shithead · v%s" % ProjectSettings.get_setting("application/config/version")
	version_label.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	version_label.modulate = Color("b8d7ca")
	items.add_child(version_label)
	if Locale.mobile_view:
		variant_selector.set_item_text(0, tr("Classic · four on pile"))
		variant_selector.set_item_text(1, tr("Remove four in hand"))
	for item in items.get_children():
		if item is Label:
			item.add_theme_font_size_override("font_size", 26 if Locale.mobile_view else 20)
		if item is BaseButton:
			item.custom_minimum_size.y = 88 if Locale.mobile_view else 48
			item.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 20)
			if item is OptionButton:
				item.fit_to_longest_item = false
				item.clip_text = true
				item.get_popup().add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 20)
				item.get_popup().add_theme_constant_override("v_separation", 24 if Locale.mobile_view else 10)

func create_stock() -> void:
	stock_view = VBoxContainer.new()
	stock_view.position = Vector2(1080, 330)
	stock_view.add_theme_constant_override("separation", 6)
	manager.add_child(stock_view)
	var card_back = TextureRect.new()
	card_back.texture = texture(CARD_BACK)
	card_back.custom_minimum_size = Vector2(90, 110)
	card_back.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	card_back.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	card_back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	stock_view.add_child(card_back)
	stock_counter = Label.new()
	stock_counter.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	stock_view.add_child(stock_counter)
	if persist:
		var settings = ConfigFile.new()
		if settings.load("user://interface.cfg") == OK:
			show_stock.button_pressed = settings.get_value("table", "show_deck", true)
	stock_view.visible = show_stock.button_pressed

func update_developer_learning() -> void:
	if is_instance_valid(developer_window):
		developer_window.show_training(learning_state)

func refresh_comparison() -> void:
	if not is_instance_valid(developer_window):
		return
	var result = execute_request({"action": "compare_status"})
	developer_window.show_comparison(result)
	if result.get("state", "idle") in ["queued", "running"]:
		if comparison_timer.is_stopped(): comparison_timer.start()
	else:
		comparison_timer.stop()

func sorted_hand() -> Array:
	var cards: Array = live.hand.duplicate()
	cards.sort_custom(func(a, b):
		var ra = 14 if int(a.value) == 1 else int(a.value)
		var rb = 14 if int(b.value) == 1 else int(b.value)
		return int(a.id) < int(b.id) if ra == rb else ra < rb)
	return cards

func change_three(index: int) -> void:
	menu.hide()
	var selected = "copy_effect" if index == 1 else "transparent"
	if selected == three_mode:
		return
	if live.is_empty() or live.finished:
		three_mode = selected
		new_game()
		return
	timer.stop()
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("Three rule")
	dialog.dialog_text = tr("The variant applies to a new game. Deal again?")
	add_child(dialog)
	dialog.confirmed.connect(func(): three_mode = selected; new_game(); dialog.queue_free())
	dialog.canceled.connect(func():
		three_selector.select(1 if three_mode == "copy_effect" else 0)
		if not live.finished and live.turn == 1:
			timer.start()
		dialog.queue_free())
	dialog.popup_centered()

func change_difficulty(index: int) -> void:
	menu.hide()
	var selected = DIFFICULTIES[index]
	if selected == difficulty:
		return
	if live.is_empty() or live.finished:
		difficulty = selected
		new_game()
		return
	timer.stop()
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("Difficulty")
	dialog.dialog_text = tr("Changing difficulty starts a new game. Continue?")
	add_child(dialog)
	dialog.confirmed.connect(func(): difficulty = selected; new_game(); dialog.queue_free())
	dialog.canceled.connect(func():
		difficulty_selector.select(DIFFICULTIES.find(difficulty))
		if not live.finished and live.turn == 1:
			timer.start()
		dialog.queue_free())
	dialog.popup_centered()

func claim_block() -> void:
	if busy or not live.get("can_claim_block", false):
		return
	timer.stop()
	request_action("blocked")

func configure_mobile() -> void:
	manager.card_size = Vector2(120, 185)
	for label in desktop_labels:
		label.hide()
	menu_button.position = Vector2(24, 24)
	menu_button.custom_minimum_size = Vector2(180, 64)
	menu_button.add_theme_font_size_override("font_size", 28)
	opponent.position = Vector2(24, 110)
	opponent.add_theme_font_size_override("font_size", 28)
	var locations = {
		"opponent_face_up": Vector2(24, 160), "opponent_face_down": Vector2(24, 178),
		"opponent_hand": Vector2(480, 160), "pile": Vector2(24, 455),
		"face_up": Vector2(24, 785), "face_down": Vector2(24, 803)
	}
	for name in locations:
		zones[name].position = locations[name]
		zones[name].step = Vector2(138, 200)
	zones.opponent_hand.step.x = 40
	zones.pile.position = Vector2(270, 450)
	pile_button.position = zones.pile.position
	pile_button.size = Vector2(120, 185)
	zones.pile.step.x = 112
	counts.position = Vector2(24, 420)
	counts.add_theme_font_size_override("font_size", 26)
	stock_view.position = Vector2(552, 440)
	stock_view.get_child(0).custom_minimum_size = Vector2(120, 185)
	stock_counter.add_theme_font_size_override("font_size", 28)
	turn.position = Vector2(24, 365)
	turn.size = Vector2(672, 44)
	turn.add_theme_font_size_override("font_size", 28)
	message.position = Vector2(24, 675)
	message.size = Vector2(672, 98)
	message.add_theme_font_size_override("font_size", 25)
	phase.position = Vector2(24, 1005)
	phase.add_theme_font_size_override("font_size", 27)
	hand_scroll.position = Vector2(24, 1050)
	hand_canvas.custom_minimum_size = Vector2(650, 200)
	hand_scroll.size = Vector2(672, 250)
	zones.hand.available_width = 640
	zones.hand.card_width = 120
	zones.hand.same_rank_step = 44
	zones.hand.group_gap = 16
	zones.hand.step.y = 205
	play.position = Vector2(24, 1320)
	play.custom_minimum_size = Vector2(672, 88)
	play.add_theme_font_size_override("font_size", 32)
	block.position = Vector2(360, 24)
	block.custom_minimum_size = Vector2(336, 64)
	repetitions.position = Vector2(400, 100)

func resume_after_pile() -> void:
	if not live.is_empty() and not live.finished and live.turn == 1:
		timer.start()

func show_pile() -> void:
	timer.stop()
	if is_instance_valid(pile_content):
		pile_popup.remove_child(pile_content)
		pile_content.queue_free()
	pile_content = VBoxContainer.new()
	pile_content.add_theme_constant_override("separation", 14)
	var count = Label.new()
	count.text = (tr("%d cards")) % int(live.get("pile_size", 0))
	count.add_theme_font_size_override("font_size", 28)
	pile_content.add_child(count)
	var scroll = ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(600, 650) if Locale.mobile_view else Vector2(600, 400)
	var grid = GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	scroll.add_child(grid)
	for info in live.get("full_pile", live.get("pile", [])):
		var face = TextureRect.new()
		face.texture = texture(info.image)
		face.custom_minimum_size = Vector2(126, 194)
		face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		grid.add_child(face)
	pile_content.add_child(scroll)
	pile_popup.add_child(pile_content)
	pile_popup.popup_centered()
