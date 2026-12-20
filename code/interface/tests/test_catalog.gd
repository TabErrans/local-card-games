extends SceneTree

func _initialize() -> void:
	comprobar.call_deferred()

func comprobar() -> void:
	var escena = load("res://scenes/brisca.tscn").instantiate()
	root.add_child(escena)
	current_scene = escena
	await process_frame
	assert(escena.catalogo.get_card_count() == 40)
	for indice in range(3):
		escena.tipo.select(indice)
		escena.mostrar_baraja()
		assert(escena.catalogo.get_card_count() == [40,48,52][indice])
		for carta in escena.catalogo._held_cards:
			assert(carta.front_face_texture.texture != null)
		await process_frame
	escena.cambiar_modo("partida")
	for i in range(40):
		escena.avanzar(1)
		await process_frame
	assert(escena.paso == 40)
	assert(escena.boton_play.disabled)
	assert(escena.datos.estados[40].puntos[0] + escena.datos.estados[40].puntos[1] == 120)
	escena.avanzar(-1)
	assert(escena.paso == 39 and not escena.boton_play.disabled)
	escena.reproducir()
	assert(not escena.temporizador.is_stopped())
	escena.pausar()
	assert(escena.temporizador.is_stopped())
	print("OK: 40/48/52 cartas con textura, 40 jugadas, avance/retroceso y reproducción.")
	quit()
