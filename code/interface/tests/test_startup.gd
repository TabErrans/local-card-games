extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	var language = root.get_node("Locale")
	language.choose("en")
	assert(TranslationServer.translate("Nueva partida") == "New game")
	assert(language.text("La red juega 1 × Rey.") == "The model plays 1 × King.")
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
	game.persistir = false
	root.add_child(game)
	current_scene = game
	await process_frame
	game.temporizador.stop()
	assert(game.jugar.text == "Arrange cards")
	game.jugar_seleccion()
	assert(game.colocando)
	assert(game.jugar.text.begins_with("Start"))
	assert("left to draw" in game.mazo_contador.text)
	game.abrir_developer()
	assert(not game.developer_window.training.text.is_empty())
	assert(game.developer_window.history_limit.item_count >= 3)
	game.developer_window.close_requested.emit()
	language.choose("es")
	assert(TranslationServer.translate("Nueva partida") == "Nueva partida")
	print("OK: first-run requirements, English gameplay, Spanish switching, history and developer tabs.")
	quit()
