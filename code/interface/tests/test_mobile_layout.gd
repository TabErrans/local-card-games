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
	scene.seed = 800000
	scene.moves = []
	scene.request_action("state")
	assert(root.content_scale_size == Vector2i(720, 1440))
	assert(scene.manager.card_size == Vector2(120, 185))
	assert(scene.play.position.y + scene.play.size.y <= 1440)
	assert(scene.hand_scroll.position.x + scene.hand_scroll.size.x <= 720)
	for label in scene.desktop_labels:
		assert(not label.visible)
	scene.play_selection()
	assert(scene.arranging)
	scene.select_card("hand", scene.live.hand[0])
	scene.select_card("face_up", scene.live.face_up[0][0])
	assert(scene.is_legal(scene.action_play()))
	# A large hand stays in one horizontal row, wider than the viewport.
	var cards = scene.live.hand.duplicate(true)
	for i in range(24):
		var card = cards[i % cards.size()].duplicate()
		card.id = 200 + i
		card.value = 4 + i / 2
		scene.live.hand.append(card)
	scene.render_state()
	var positions = scene.zones.hand.positions()
	for pos in positions:
		assert(pos.y == 12)
	assert(scene.hand_canvas.custom_minimum_size.x > scene.hand_scroll.size.x)
	await process_frame
	var press = InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = scene.hand_scroll.global_position + Vector2(220, 60)
	scene.hand_scroll._input(press)
	var move = InputEventMouseMotion.new()
	move.position = press.position - Vector2(160, 0)
	scene.hand_scroll._input(move)
	assert(scene.hand_scroll.did_drag)
	assert(scene.hand_scroll.scroll_horizontal > 0)
	press.pressed = false
	press.position = move.position
	scene.hand_scroll._input(press)
	scene.live.hand = cards
	scene.render_state()
	await process_frame
	await process_frame
	assert(scene.hand_scroll.scroll_horizontal == 0)
	scene.live.pile = cards.duplicate()
	scene.live.full_pile = cards + cards + cards
	scene.live.pile_size = 9
	scene.render_state()
	assert(scene.zones.pile._held_cards.size() == 1)
	assert(not scene.counts.visible)
	assert(not scene.message.visible)
	scene.show_pile()
	await process_frame
	var count = scene.pile_content.get_child(1).get_child(0).get_child_count()
	assert(scene.pile_content.get_child(0).text.begins_with("9"))
	assert(count == 9)
	scene.pile_popup.hide()
	scene.menu.popup(Rect2i(24, 100, 672, 1200))
	await process_frame
	assert(scene.menu.size.x <= 720)
	assert(scene.menu.size.y <= 1440)
	scene.menu.hide()
	if DisplayServer.get_name() != "headless":
		await create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/cards-mobile-preview.png")
		scene.show_pile()
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/cards-pile-preview.png")
	print("OK: portrait bounds, larger cards, swaps, horizontal scrollable hand.")
	quit()
