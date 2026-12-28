extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	root.get_node("Locale").choose("en")
	var language = root.get_node("Locale")
	language.choose("en")
	assert(TranslationServer.translate("New game") == "New game")
	assert(language.text("The model plays 1 × Rey.") == "The model plays 1 × King.")
	var legacy = language.decode_json('{"semilla": 123, "baraja": "espanola48", "movimientos": [{"tipo": "jugar", "cartas": [4]}]}')
	assert(legacy.seed == 123 and legacy.deck == "spanish48")
	assert(legacy.moves[0].kind == "play")
	assert(legacy.moves[0].cards.size() == 1 and int(legacy.moves[0].cards[0]) == 4)
	var startup = load("res://scenes/startup.tscn").instantiate()
	root.add_child(startup)
	current_scene = startup
	await process_frame
	await process_frame
	assert(startup.language_panel.visible)
	assert(not startup.setup_panel.visible)
	startup.choose_language("en")
	assert(startup.checked)
	assert(not startup.proceed.disabled)
	startup.queue_free()
	await process_frame
	var game = load("res://scenes/shithead.tscn").instantiate()
	game.persist = false
	root.add_child(game)
	current_scene = game
	await process_frame
	game.timer.stop()
	assert(is_instance_valid(game.shuffle_effect))
	var opening = game.live.hand.duplicate(true)
	var deal = game.shuffle_effect
	assert(deal.destinations.size() == 18 and deal.remaining == 34)
	assert(game.stock_view.modulate.a == 0.0)
	for c in deal.destinations:
		assert(not c.visible)
	for row in range(3):
		deal._process(deal.START + (row + 1) * deal.ROUND_TIME - 0.04 - deal.elapsed)
		assert(deal.landed == (row + 1) * 6)
		for index in range(18):
			assert(deal.destinations[index].visible == (index < deal.landed))
		assert(game.stock_view.modulate.a == 0.0)
	deal._process(0.7)
	await process_frame
	assert(not is_instance_valid(game.shuffle_effect))
	assert(game.stock_view.modulate.a == 1.0)
	assert(game.live.hand == opening and game.moves.is_empty())
	game.request_action("state")
	assert(not is_instance_valid(game.shuffle_effect))
	for deck in ["spanish", "spanish48", "french"]:
		game.current_deck = deck
		game.new_game()
		var animation = game.shuffle_effect
		assert(animation.remaining == {"spanish":22, "spanish48":30, "french":34}[deck])
		for i in range(18):
			var hidden = i < 6 or (i >= 12 and i % 2 == 1)
			assert((animation.faces[i] == animation.back) == hidden)
		game.finish_shuffle()
		for c in animation.destinations:
			assert(c.visible)
	assert(game.play.text == "Arrange cards")
	game.play_selection()
	assert(game.arranging)
	assert(game.play.text.begins_with("Start"))
	assert("left to draw" in game.stock_counter.text)
	game.open_developer()
	assert(not game.developer_window.training.text.is_empty())
	assert(game.developer_window.history_limit.item_count >= 3)
	game.developer_window.close_requested.emit()
	language.choose("es")
	assert(TranslationServer.translate("New game") == "Nueva partida")
	print("OK: first-run requirements, English gameplay, Spanish switching, history and developer tabs.")
	quit()
