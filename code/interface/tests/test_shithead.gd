extends SceneTree

func _initialize() -> void:
	comprobar.call_deferred()

func comprobar() -> void:
	var escena = load("res://scenes/shithead.tscn").instantiate()
	root.add_child(escena)
	current_scene = escena
	await process_frame
	escena.temporizador.stop()
	escena.semilla = 800000
	escena.movimientos = []
	escena.solicitar("estado")
	assert(escena.vivo.turno == 0)
	assert(escena.vivo.mano.size() == 3)
	assert(escena.zonas.visibles.position.x == escena.zonas.ocultas.position.x)
	assert(escena.zonas.visibles.position.y < escena.zonas.ocultas.position.y)
	assert(escena.zonas.visibles.z_index > escena.zonas.ocultas.z_index)
	assert(escena.zonas.rival_visibles.z_index > escena.zonas.rival_ocultas.z_index)
	assert(escena.zonas.mano.columnas == 9)
	assert(not escena.recoger.visible)
	assert(escena.mazo_contador.text == "%d por robar" % int(escena.vivo.mazo))
	escena.mostrar_mazo.button_pressed = false
	assert(not escena.mazo_visual.visible)
	escena.mostrar_mazo.button_pressed = true
	assert(escena.mazo_visual.visible)
	assert(not escena.selector_baraja.is_visible_in_tree())
	escena.menu.popup()
	await process_frame
	assert(escena.selector_baraja.is_visible_in_tree())
	escena.menu.hide()
	assert(escena.zonas.rival_ocultas.get_card_count() == 3)
	assert(escena.vivo.preparando)
	assert(not escena.jugar.disabled)
	assert(escena.jugar.text == "Colocar cartas")
	assert(not escena.mensaje.visible and not escena.turno.visible)
	escena.jugar_seleccion()
	assert(escena.movimientos.is_empty())
	assert(escena.jugar.text == "Empezar  ▶")
	var mano_original = int(escena.vivo.mano[0].id)
	var visible_original = int(escena.vivo.visibles[0][0].id)
	escena.seleccionar("mano", escena.vivo.mano[0])
	escena.seleccionar("visibles", escena.vivo.visibles[0][0])
	assert(int(escena.vivo.mano[0].id) == visible_original)
	assert(int(escena.vivo.visibles[0][0].id) == mano_original)
	escena.jugar_seleccion()
	escena.temporizador.stop()
	assert(escena.movimientos.size() == 1)
	assert(escena.movimientos[0].tipo == "preparar")
	assert(escena.vivo.preparando)
	escena.solicitar("agente")
	escena.temporizador.stop()
	assert(escena.movimientos.size() == 2)
	assert(not escena.vivo.preparando)
	escena.abrir_developer()
	assert(escena.developer_window.visible)
	assert(not escena.developer_window.training.text.is_empty())
	assert(escena.temporizador.is_stopped())
	assert(escena.developer_window.report.initial.size() == 2)
	assert(escena.developer_window.report.start.winner == escena.vivo.turno)
	assert(not escena.developer_window.report.decisions.is_empty())
	escena.developer_window.close_requested.emit()
	escena.temporizador.stop()
	while escena.vivo.turno == 1:
		escena.solicitar("agente")
		escena.temporizador.stop()
	var antes = escena.movimientos.size()
	var accion = escena.vivo.legales[0]
	for id in accion.cartas:
		for info in escena.vivo.mano:
			if info.id == id:
				escena.seleccionar("mano", info)
	assert(not escena.jugar.disabled)
	escena.jugar_seleccion()
	escena.temporizador.stop()
	assert(escena.movimientos.size() == antes + 1)
	for baraja in ["espanola", "espanola48"]:
		escena.baraja_actual = baraja
		escena.semilla = 800002
		escena.movimientos = []
		escena.solicitar("estado")
		assert(escena.vivo.baraja == baraja)
		assert(escena.vivo.mazo == (22 if baraja == "espanola" else 30))
		for info in escena.vivo.mano:
			assert(info.imagen.begins_with("res://assets/spanish/"))
	escena.vivo.terminada = true
	escena.selector_variante.select(1)
	escena.cambiar_variante(1)
	escena.temporizador.stop()
	assert(escena.vivo.variante == "auto_four")
	assert(escena.vivo.preparando)
	escena.abrir_developer()
	assert(escena.developer_window.report.variante == "auto_four")
	escena.developer_window.close_requested.emit()
	escena.temporizador.stop()
	escena.vivo.terminada = true
	escena.cambiar_tres(1)
	assert(escena.vivo.three_mode == "copy_effect")
	assert(escena.jugar.text == "Colocar cartas")
	escena.vivo.terminada = true
	escena.cambiar_dificultad(1)
	escena.temporizador.stop()
	assert(escena.vivo.modelo == "estratega_v1")
	assert(escena.vivo.opponent_name == "Estratega")
	escena.abrir_developer()
	assert("542" in escena.developer_window.ranking.text)
	assert("286" in escena.developer_window.ranking.text)
	escena.developer_window.close_requested.emit()
	escena.temporizador.stop()
	escena.vivo.preparando = false
	escena.vivo.repetitions = 2
	escena.vivo.can_claim_block = false
	escena.actualizar_botones()
	assert(escena.bloquear.visible and escena.bloquear.disabled)
	escena.vivo.repetitions = 3
	escena.vivo.can_claim_block = true
	escena.actualizar_botones()
	assert(not escena.bloquear.disabled)
	escena.vivo.terminada = true
	escena.vivo.bloqueada = true
	escena.vivo.ganador = null
	escena.mostrar()
	assert(escena.turno.text == "Tablas por bloqueo · nadie gana")
	assert(escena.jugar.text == "Volver a jugar  ↻")
	assert(not escena.bloquear.visible)
	print("OK: intercambio inicial, confirmación, preparación neuronal, jugadas y tres barajas.")
	quit()
