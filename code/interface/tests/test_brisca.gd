extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	root.get_node("Locale").choose("en")
	var scene = load("res://scenes/brisca.tscn").instantiate()
	root.add_child(scene)
	current_scene = scene
	await process_frame
	scene.enter_game()
	assert(scene.mode == "human")
	assert(scene.live.hand.size() == 3)
	assert(scene.zones[0].get_card_count() == 3)
	for card in scene.zones[0]._held_cards:
		assert(card.card_info.name == "Face-down card")
	scene.play_card(scene.live.hand[0])
	scene.waiting_for_network.stop()
	assert(scene.moves.size() == 1)
	assert(scene.live.turn == 1)
	scene.request_action("agent")
	scene.waiting_for_network.stop()
	assert(scene.moves.size() == 2)
	assert(scene.live.tricks == 1)
	scene.change_mode("catalog")
	assert(scene.waiting_for_network.is_stopped())
	scene.enter_game()
	assert(scene.moves.size() == 2)
	scene.waiting_for_network.stop()
	print("OK: human play, hidden cards, neural response and local resume.")
	quit()
