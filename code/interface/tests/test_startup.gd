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
