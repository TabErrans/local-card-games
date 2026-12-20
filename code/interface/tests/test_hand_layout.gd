extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	var game = load("res://scenes/shithead.tscn").instantiate()
	root.add_child(game)
	current_scene = game
	await process_frame
	game.temporizador.stop()
	var sample: Array = []
	for rank in [4, 8, 8, 8, 13, 13, 6, 1, 2, 3]:
		sample.append({"id": sample.size(), "valor": rank, "nombre": str(rank), "palo": "corazones", "imagen": "res://assets/french/corazones_%02d.png" % rank})
	game.vivo.mano = sample
	game.mostrar()
	game.temporizador.stop()
	assert(game.vivo.mano == sample)
	var sorted_ranks = []
	for c in game.zonas.mano._held_cards:
		sorted_ranks.append(int(c.card_info.valor))
	assert(sorted_ranks == [2, 3, 4, 6, 8, 8, 8, 13, 13, 1])
	var positions = game.zonas.mano.positions()
	assert(positions[5].x - positions[4].x == 28)
	assert(positions[6].x - positions[5].x == 28)
	assert(is_equal_approx(positions[7].x - positions[6].x, 78 * 0.68))
	assert(positions[4].y == positions[6].y)
	# IDs are still the original cards; selection works after visual sorting.
	game.vivo.preparando = false
	game.vivo.turno = 0
	game.vivo.fase = "mano"
	game.seleccionar("mano", game.zonas.mano._held_cards[4].card_info)
	game.seleccionar("mano", game.zonas.mano._held_cards[5].card_info)
	assert(game.seleccion == [1, 2])
	print("OK: ascending hand, ace high, compact same-rank groups and ID-based selection.")
	quit()
