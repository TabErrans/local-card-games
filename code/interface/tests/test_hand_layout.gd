extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	root.get_node("Locale").choose("en")
	var game = load("res://scenes/shithead.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	await process_frame
	game.timer.stop()
	var sample: Array = []
	for rank in [4, 8, 8, 8, 13, 13, 6, 1, 2, 3]:
		sample.append({"id": sample.size(), "value": rank, "name": str(rank), "suit": "hearts", "image": "res://assets/french/hearts_%02d.png" % rank})
	game.live.hand = sample
	game.render_state()
	game.timer.stop()
	assert(game.live.hand == sample)
	var sorted_ranks = []
	for c in game.zones.hand._held_cards:
		sorted_ranks.append(int(c.card_info.value))
	assert(sorted_ranks == [2, 3, 4, 6, 8, 8, 8, 13, 13, 1])
	var positions = game.zones.hand.positions()
	assert(positions[5].x - positions[4].x == 28)
	assert(positions[6].x - positions[5].x == 28)
	assert(is_equal_approx(positions[7].x - positions[6].x, 78 * 0.68))
	assert(positions[4].y == positions[6].y)
	# IDs are still the original cards; selection works after visual sorting.
	game.live.preparing = false
	game.live.turn = 0
	game.live.phase = "hand"
	game.select_card("hand", game.zones.hand._held_cards[4].card_info)
	game.select_card("hand", game.zones.hand._held_cards[5].card_info)
	assert(game.selection == [1, 2])
	print("OK: ascending hand, ace high, compact same-rank groups and ID-based selection.")
	quit()
