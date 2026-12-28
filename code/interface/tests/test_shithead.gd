extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	root.get_node("Locale").choose("en")
	var scene = load("res://scenes/shithead.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	await process_frame
	scene.timer.stop()
	assert(scene.difficulty == "adaptive")
	assert(scene.difficulty_selector.selected == 3)
	scene.seed = 800000
	scene.moves = []
	scene.request_action("state")
	assert(scene.live.turn == 0)
	assert(scene.live.hand.size() == 3)
	assert(scene.zones.face_up.position.x == scene.zones.face_down.position.x)
	assert(scene.zones.face_up.position.y < scene.zones.face_down.position.y)
	assert(scene.zones.face_up.z_index > scene.zones.face_down.z_index)
	assert(scene.zones.opponent_face_up.z_index > scene.zones.opponent_face_down.z_index)
	assert(scene.zones.hand.columns == 9)
	assert(not scene.pickup.visible)
	assert(scene.stock_counter.text == "%d left to draw" % int(scene.live.stock))
	scene.show_stock.button_pressed = false
	assert(not scene.stock_view.visible)
	scene.show_stock.button_pressed = true
	assert(scene.stock_view.visible)
	assert(not scene.deck_selector.is_visible_in_tree())
	scene.menu.popup()
	await process_frame
	assert(scene.deck_selector.is_visible_in_tree())
	scene.menu.hide()
	assert(scene.zones.opponent_face_down.get_card_count() == 3)
	assert(scene.live.preparing)
	assert(not scene.play.disabled)
	assert(scene.play.text == "Arrange cards")
	assert(not scene.message.visible and not scene.turn.visible)
	scene.play_selection()
	assert(scene.moves.is_empty())
	assert(scene.play.text == "Start  ▶")
	var hand_original = int(scene.live.hand[0].id)
	var visible_original = int(scene.live.face_up[0][0].id)
	scene.select_card("hand", scene.live.hand[0])
	scene.select_card("face_up", scene.live.face_up[0][0])
	assert(int(scene.live.hand[0].id) == visible_original)
	assert(int(scene.live.face_up[0][0].id) == hand_original)
	scene.play_selection()
	scene.timer.stop()
	assert(scene.moves.size() == 1)
	assert(scene.moves[0].kind == "setup")
	assert(scene.live.preparing)
	scene.request_action("agent")
	scene.timer.stop()
	assert(scene.moves.size() == 2)
	assert(not scene.live.preparing)
	scene.open_developer()
	assert(scene.developer_window.visible)
	assert(not scene.developer_window.training.text.is_empty())
	assert(scene.timer.is_stopped())
	assert(scene.developer_window.report.initial.size() == 2)
	assert(scene.developer_window.report.start.winner == scene.live.turn)
	assert(not scene.developer_window.report.decisions.is_empty())
	scene.developer_window.close_requested.emit()
	scene.timer.stop()
	while scene.live.turn == 1:
		scene.request_action("agent")
		scene.timer.stop()
	var before = scene.moves.size()
	var action = scene.live.legal_actions[0]
	for id in action.cards:
		for info in scene.live.hand:
			if info.id == id:
				scene.select_card("hand", info)
	assert(not scene.play.disabled)
	scene.play_selection()
	scene.timer.stop()
	assert(scene.moves.size() == before + 1)
	for deck in ["spanish", "spanish48"]:
		scene.current_deck = deck
		scene.seed = 800002
		scene.moves = []
		scene.request_action("state")
		assert(scene.live.deck == deck)
		assert(scene.live.stock == (22 if deck == "spanish" else 30))
		for info in scene.live.hand:
			assert(info.image.begins_with("res://assets/spanish/"))
	scene.live.finished = true
	scene.variant_selector.select(1)
	scene.change_variant(1)
	scene.timer.stop()
	assert(scene.live.variant == "auto_four")
	assert(scene.live.preparing)
	scene.open_developer()
	assert(scene.developer_window.report.variant == "auto_four")
	scene.developer_window.close_requested.emit()
	scene.timer.stop()
	scene.live.finished = true
	scene.change_three(1)
	assert(scene.live.three_mode == "copy_effect")
	assert(scene.play.text == "Arrange cards")
	scene.live.finished = true
	scene.change_difficulty(1)
	scene.timer.stop()
	assert(scene.live.model == "estratega_v1")
	assert(scene.live.opponent_name == "Estratega")
	scene.live.finished = true
	scene.change_difficulty(2)
	scene.timer.stop()
	assert(scene.live.model == "maestro_v1")
	assert(scene.live.opponent_name == "Maestro")
	scene.live.finished = true
	scene.change_difficulty(3)
	scene.timer.stop()
	assert(scene.live.difficulty == "adaptive")
	assert(scene.live.model == "maestro_v1")
	assert(scene.live.opponent_name == "Adaptive · Maestro")
	scene.open_developer()
	assert("542" in scene.developer_window.ranking.text)
	assert("286" in scene.developer_window.ranking.text)
	scene.developer_window.close_requested.emit()
	scene.timer.stop()
	scene.live.preparing = false
	scene.live.repetitions = 2
	scene.live.can_claim_block = false
	scene.update_buttons()
	assert(scene.block.visible and scene.block.disabled)
	scene.live.repetitions = 3
	scene.live.can_claim_block = true
	scene.update_buttons()
	assert(not scene.block.disabled)
	scene.live.finished = true
	scene.live.blocked = true
	scene.live.winner = null
	scene.render_state()
	assert(scene.turn.text == "Draw by repetition · no winner")
	assert(scene.play.text == "Play again  ↻")
	assert(not scene.block.visible)
	# Maestro completes the human pair of fives and must lead the new pile.
	scene.seed = 97
	scene.current_deck = "french"
	scene.current_variant = "classic"
	scene.three_mode = "transparent"
	scene.difficulty = "hard"
	scene.moves = [{"kind":"setup","face_up":[2,28,35]}, {"kind":"setup","face_up":[7,15,20]}, {"kind":"play","cards":[4,30]}]
	scene.request_action("state")
	scene.timer.stop()
	scene.request_action("agent")
	assert(scene.live.turn == 1 and scene.live.pile_size == 0 and scene.live.burned == 4)
	assert(not scene.play.visible and scene.message.text.contains("AI’s turn"))
	assert(scene.message.visible and scene.message.text.contains("Pile cleared"))
	assert(scene.message.text.contains("AI played 5 of diamonds, 5 of spades"))
	assert(not scene.timer.is_stopped())
	scene.timer.stop()
	scene.timer.timeout.emit()
	assert(scene.moves.size() == 5 and scene.live.pile_size == 1 and scene.live.turn == 0)
	scene.open_developer()
	var locale = root.get_node("Locale")
	locale.choose("es")
	assert(scene.developer_window.names(["5 of clubs"]) == "5 de tréboles")
	for deck in ["spanish", "spanish48"]:
		scene.developer_window.report.deck = deck
		assert(scene.developer_window.names(["5 of clubs"]) == "5 de bastos")
	locale.choose("en")
	assert(scene.developer_window.names(["5 of clubs"]) == "5 of clubs")
	print("OK: initial swaps, confirmation, neural setup, moves and three decks.")
	quit()
