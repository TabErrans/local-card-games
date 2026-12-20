extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	root.get_node("Locale").choose("en")
	var scene = load("res://scenes/brisca.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	await process_frame
	assert(scene.catalog.get_card_count() == 40)
	for index in range(3):
		scene.kind.select(index)
		scene.show_deck()
		assert(scene.catalog.get_card_count() == [40,48,52][index])
		for card in scene.catalog._held_cards:
			assert(card.front_face_texture.texture != null)
		await process_frame
	scene.change_mode("game")
	for i in range(40):
		scene.advance(1)
		await process_frame
	assert(scene.step == 40)
	assert(scene.play_button.disabled)
	assert(scene.data.states[40].points[0] + scene.data.states[40].points[1] == 120)
	scene.advance(-1)
	assert(scene.step == 39 and not scene.play_button.disabled)
	scene.replay()
	assert(not scene.timer.is_stopped())
	scene.pause()
	assert(scene.timer.is_stopped())
	print("OK: textured 40/48/52-card decks, 40 moves, stepping and replay.")
	quit()
