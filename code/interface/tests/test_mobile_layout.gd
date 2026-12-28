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
	# Drag a card onto a specific face-up slot, then swap back in reverse.
	await create_timer(0.35).timeout
	var original = scene.live.hand.duplicate(true)
	var table_cards = scene.live.face_up[0].duplicate(true)
	for source in ["hand", "face_up"]:
		var from_card = scene.zones[source]._held_cards[0 if source == "hand" else 1]
		var to_card = scene.zones.face_up._held_cards[1] if source == "hand" else scene.zones.hand._held_cards[0]
		if source == "face_up":
			for candidate in scene.zones.hand._held_cards:
				if candidate.card_info.id == table_cards[1].id:
					to_card = candidate
		var touch = InputEventScreenTouch.new()
		touch.pressed = true
		touch.position = from_card.global_position + Vector2(12, 50)
		var motion = InputEventScreenDrag.new()
		motion.position = to_card.global_position + Vector2(12, 50)
		if source == "hand":
			var cancel = InputEventScreenTouch.new()
			cancel.position = Vector2(510, 680)
			root.push_input(touch, true)
			root.push_input(cancel, true)
			assert(scene.live.hand == original and scene.live.face_up[0] == table_cards)
			assert(scene.swipe_preview == null)
		root.push_input(touch, true)
		root.push_input(motion, true)
		assert(scene.swap_target == to_card)
		var outgoing = from_card.card_info.id
		touch.pressed = false
		touch.position = motion.position
		root.push_input(touch, true)
		assert(scene.moves.is_empty() and scene.swap.is_empty())
		if source == "hand":
			assert(scene.live.face_up[0][1].id == outgoing)
		await create_timer(0.35).timeout
	assert(scene.live.hand == original and scene.live.face_up[0] == table_cards)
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
	var menu_scroll = scene.menu.find_child("MenuScroll", true, false)
	var picker = menu_scroll.get_child(0).get_child(0)
	var finger = InputEventScreenTouch.new()
	finger.pressed = true
	finger.position = picker.get_global_rect().get_center()
	var pull = InputEventScreenDrag.new()
	pull.position = finger.position - Vector2(0, 250)
	root.push_input(finger, true)
	root.push_input(pull, true)
	finger.pressed = false
	finger.position = pull.position
	root.push_input(finger, true)
	assert(menu_scroll.scroll_vertical > 0 and not picker.get_popup().visible)
	menu_scroll.scroll_vertical = 0
	await process_frame
	finger.position = picker.get_global_rect().get_center()
	finger.pressed = true
	root.push_input(finger, true)
	finger.pressed = false
	root.push_input(finger, true)
	await process_frame
	assert(picker.get_popup().visible)
	picker.get_popup().hide()
	scene.menu.hide()
	if DisplayServer.get_name() != "headless":
		await create_timer(1.0).timeout
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/cards-mobile-preview.png")
		scene.show_pile()
		await process_frame
		await RenderingServer.frame_post_draw
		root.get_texture().get_image().save_png("/tmp/cards-pile-preview.png")
	# A fresh deal where the human can open with two fives.
	scene.seed = 97
	scene.moves = [{"kind":"setup","face_up":[2,28,35]}, {"kind":"setup","face_up":[7,15,20]}]
	scene.request_action("state")
	await process_frame
	assert(not scene.play.visible)
	assert(scene.zones.hand._held_cards[0].size == Vector2(144, 222))
	assert(scene.hand_scroll.position.y + scene.hand_scroll.size.y <= 1440)
	var fives = []
	for c in scene.zones.hand._held_cards:
		if int(c.card_info.value) == 5:
			fives.append(c)
	assert(fives.size() == 2)
	var down = InputEventScreenTouch.new()
	down.pressed = true
	down.position = fives[0].global_position + Vector2(16, 60)
	var drag = InputEventScreenDrag.new()
	drag.position = down.position - Vector2(0, 145)
	var up = InputEventScreenTouch.new()
	up.position = down.position
	root.push_input(down, true)
	root.push_input(drag, true)
	assert(scene.swipe_ready and scene.swipe_preview.visible)
	assert(scene.swipe_cards == [int(fives[0].card_info.id)])
	root.push_input(up, true)
	assert(scene.moves.size() == 2 and scene.swipe_preview == null)
	var legal = scene.live.legal_actions
	scene.live.legal_actions = []
	up.position = drag.position
	root.push_input(down, true)
	root.push_input(drag, true)
	assert(not scene.swipe_ready and scene.phase.text == "Invalid play")
	root.push_input(up, true)
	assert(scene.moves.size() == 2 and scene.selection.is_empty())
	scene.live.legal_actions = legal
	for c in fives:
		scene.select_card("hand", c.card_info)
	root.push_input(down, true)
	root.push_input(drag, true)
	assert(scene.swipe_cards == [4,30])
	up.position = drag.position
	root.push_input(up, true)
	scene.timer.stop()
	assert(scene.moves.size() == 3 and scene.live.pile_size == 2)
	assert(scene.live.turn == 1 and scene.swipe_preview == null)
	# Replay the opening and drag one card with a desktop pointer.
	scene.moves = scene.moves.slice(0, 2)
	scene.request_action("state")
	await process_frame
	press.pressed = true
	press.position = down.position
	root.push_input(press, true)
	move.position = drag.position
	root.push_input(move, true)
	assert(scene.swipe_ready)
	press.pressed = false
	press.position = move.position
	root.push_input(press, true)
	scene.timer.stop()
	assert(scene.moves.size() == 3 and scene.live.pile_size == 1)
	scene.open_developer()
	await process_frame
	var dev = scene.developer_window
	assert(dev.close_button.size.y >= 80 and dev.section_picker.item_count == 6)
	assert(dev.summary.text.contains("Your last move") and dev.summary.text.contains("Pile after play"))
	dev.section_picker.select(1)
	dev.section_picker.item_selected.emit(1)
	await process_frame
	await process_frame
	assert(dev.details.is_visible_in_tree() and not dev.table.visible)
	assert(dev.move_rows.get_child_count() == dev.report.decisions[-1].options.size())
	for row in dev.move_rows.get_children():
		assert(row.text.contains("Score") and row.size.x <= 648)
		assert(row.get_theme_stylebox("normal").border_width_top > 0)
	dev.show_decision(1)
	await process_frame
	await process_frame
	assert(dev.move_rows.get_child_count() == dev.report.decisions[1].options.size())
	assert(dev.move_rows.get_child_count() > 1)
	assert(dev.move_rows.get_child(1).position.y >= dev.move_rows.get_child(0).size.y)
	assert(dev.details.size.x <= 648 and dev.details.size.x > 400)
	assert(dev.close_button.position.x + dev.close_button.size.x <= 648)
	dev.close_button.pressed.emit()
	assert(not dev.visible)
	scene.timer.stop()
	print("OK: portrait bounds, larger cards, swaps, horizontal scrollable hand.")
	quit()
