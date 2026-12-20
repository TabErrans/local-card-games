extends SceneTree

func _initialize() -> void:
	comprobar.call_deferred()

func comprobar() -> void:
	var escena = load("res://scenes/brisca.tscn").instantiate()
	root.add_child(escena)
	current_scene = escena
	await process_frame
	escena.entrar()
	assert(escena.modo == "humano")
	assert(escena.vivo.mano.size() == 3)
	assert(escena.zonas[0].get_card_count() == 3)
	for carta in escena.zonas[0]._held_cards:
		assert(carta.card_info.nombre == "Carta oculta")
	escena.jugar_carta(escena.vivo.mano[0])
	escena.espera_red.stop()
	assert(escena.movimientos.size() == 1)
	assert(escena.vivo.turno == 1)
	escena.solicitar("agente")
	escena.espera_red.stop()
	assert(escena.movimientos.size() == 2)
	assert(escena.vivo.bazas == 1)
	escena.cambiar_modo("catalogo")
	assert(escena.espera_red.is_stopped())
	escena.entrar()
	assert(escena.movimientos.size() == 2)
	escena.espera_red.stop()
	print("OK: humano, cartas ocultas, jugada, respuesta neuronal y reanudación local.")
	quit()
