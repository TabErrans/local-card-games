extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	var locale = root.get_node("Locale")
	locale.mobile_view = true
	locale.apply_view()
	var scene = load("res://scenes/shithead.tscn").instantiate()
	scene.persistir = false
	root.add_child(scene)
	current_scene = scene
	await process_frame
	scene.temporizador.stop()
	scene.toggle_menu()
	assert(scene.menu.visible)
	assert(scene.selector_baraja.custom_minimum_size.y >= 88)
	assert(scene.selector_baraja.get_theme_font_size("font_size") >= 30)
	scene.toggle_menu()
	assert(not scene.menu.visible)
	scene.toggle_menu()
	var before_selection = scene.seleccion.duplicate()
	var release = InputEventMouseButton.new()
	release.button_index = MOUSE_BUTTON_LEFT
	release.pressed = false
	scene.menu.backdrop.gui_input.emit(release)
	assert(not scene.menu.visible)
	assert(scene.seleccion == before_selection)
	var panel = scene.get_history_window()
	panel.show_stats({"wins": 2, "losses": 1, "draws": 1, "played": 4})
	assert(panel.content.get_child(0).text.contains("2"))
	panel.hide()
	panel.show_export({"path": "/tmp/example.json", "name": "example.json", "matches": 4})
	assert(panel.content.get_child(0).text.contains("4"))
	panel.hide()
	var path = ProjectSettings.globalize_path("res://../games/shithead/fixtures/failed_hidden_reveal.json")
	var fixture = JSON.parse_string(FileAccess.get_file_as_string(path))
	scene.semilla = fixture.semilla
	scene.movimientos = fixture.movimientos
	scene.solicitar("estado")
	scene.temporizador.stop()
	assert(scene.vivo.turno == 1)
	var moves_before = scene.movimientos.size()
	scene.reveal_seconds = 0.1
	scene.solicitar("agente")
	assert(scene.ocupado)
	assert(scene.menu_button.disabled)
	assert(scene.jugar.disabled)
	assert(scene.zonas.monton._held_cards.size() == 1)
	assert(not scene.vivo.ocultas[1][0])
	await create_timer(0.2).timeout
	assert(not scene.ocupado)
	assert(scene.movimientos.size() == moves_before + 1)
	assert(scene.vivo.tam_monton == 0)
	assert(not scene.menu_button.disabled)
	scene.temporizador.stop()
	if DisplayServer.get_name() != "headless":
		scene.toggle_menu()
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/cards-menu-04.png")
		scene.menu.hide()
		panel.show_stats({"wins": 2, "losses": 1, "draws": 1, "played": 4})
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/cards-stats-04.png")
	print("OK: menu dismiss/toggle, touch sizes, stats/export panels, reveal before pickup without extra action.")
	quit()
