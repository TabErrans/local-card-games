extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	root.get_node("Locale").choose("en")
	var locale = root.get_node("Locale")
	locale.mobile_view = true
	locale.apply_view()
	var scene = load("res://scenes/shithead.tscn").instantiate()
	scene.persist = false
	root.add_child(scene)
	current_scene = scene
	await process_frame
	scene.timer.stop()
	scene.toggle_menu()
	assert(scene.menu.visible)
	assert(scene.menu.find_child("GameVersion", true, false).text == "Shithead · v" + ProjectSettings.get_setting("application/config/version"))
	assert(scene.deck_selector.custom_minimum_size.y >= 88)
	assert(scene.deck_selector.get_theme_font_size("font_size") >= 30)
	scene.toggle_menu()
	assert(not scene.menu.visible)
	scene.toggle_menu()
	var before_selection = scene.selection.duplicate()
	var release = InputEventMouseButton.new()
	release.button_index = MOUSE_BUTTON_LEFT
	release.pressed = false
	scene.menu.backdrop.gui_input.emit(release)
	assert(not scene.menu.visible)
	assert(scene.selection == before_selection)
	var panel = scene.get_history_window()
	panel.show_stats({"wins": 2, "losses": 1, "draws": 1, "played": 4})
	assert(panel.content.get_child(0).text.contains("2"))
	panel.hide()
	panel.show_export({"path": "/tmp/example.json", "name": "example.json", "matches": 4})
	assert(panel.content.get_child(0).text.contains("4"))
	panel.hide()
	var path = ProjectSettings.globalize_path("res://../games/shithead/fixtures/failed_hidden_reveal.json")
	var fixture = root.get_node("Locale").decode_json(FileAccess.get_file_as_string(path))
	# This replay expects Base to reveal the first hidden card.
	scene.difficulty = "easy"
	scene.seed = fixture.seed
	scene.moves = fixture.moves
	scene.request_action("state")
	scene.timer.stop()
	assert(scene.live.turn == 1)
	var moves_before = scene.moves.size()
	scene.reveal_seconds = 0.1
	scene.request_action("agent")
	assert(scene.busy)
	assert(scene.menu_button.disabled)
	assert(scene.play.disabled)
	assert(scene.zones.pile._held_cards.size() == 1)
	assert(not scene.live.face_down[1][0])
	await create_timer(0.2).timeout
	assert(not scene.busy)
	assert(scene.moves.size() == moves_before + 1)
	assert(scene.live.pile_size == 0)
	assert(scene.message.visible and scene.message.text.contains("AI revealed"))
	assert(scene.message.text.contains("AI picked up the pile") and scene.message.text.contains("Your turn"))
	var explanation = scene.message.text
	scene.request_action("state")
	assert(scene.message.text == explanation)
	assert(not scene.menu_button.disabled)
	scene.timer.stop()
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
	path = path.get_base_dir().path_join("human_hidden_swipe.json")
	fixture = root.get_node("Locale").decode_json(FileAccess.get_file_as_string(path))
	scene.seed = fixture.seed
	scene.moves = fixture.moves
	scene.request_action("state")
	scene.timer.stop()
	await create_timer(0.35).timeout
	assert(scene.live.phase == "face_down" and not scene.play.visible)
	var hidden = scene.zones.face_down._held_cards
	assert(hidden.size() == 2 and int(hidden[1].card_info.index) == 2)
	moves_before = scene.moves.size()
	var down = InputEventScreenTouch.new()
	down.pressed = true
	down.position = hidden[1].get_global_rect().get_center()
	var drag = InputEventScreenDrag.new()
	drag.position = down.position - Vector2(0, 165)
	var up = InputEventScreenTouch.new()
	for commit in [false, true]:
		root.push_input(down, true)
		root.push_input(drag, true)
		assert(scene.swipe_ready and scene.moves.size() == moves_before)
		assert(scene.swipe_preview.get_child(0).texture == scene.texture(scene.CARD_BACK))
		up.position = drag.position if commit else down.position
		root.push_input(up, true)
		if not commit:
			assert(not scene.busy and scene.moves.size() == moves_before)
	assert(scene.busy and scene.live.face_down[0][1] and not scene.live.face_down[0][2])
	await create_timer(0.2).timeout
	scene.timer.stop()
	assert(scene.moves.size() == moves_before + 1 and not scene.play.visible)
	assert(scene.moves[-1].kind == "blind" and int(scene.moves[-1].index) == 2)
	print("OK: menu dismiss/toggle, touch sizes, stats/export panels, reveal before pickup without extra action.")
	quit()
