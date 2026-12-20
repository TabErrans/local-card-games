extends SceneTree

func _initialize() -> void:
	check.call_deferred()

func check() -> void:
	var locale = root.get_node("Locale")
	locale.mobile_view = true
	locale.apply_view()
	var scene = load("res://scenes/shithead.tscn").instantiate()
	scene.persistir = false
	root.add_child(scene)
	current_scene = scene
	await process_frame
	scene.temporizador.stop()
	scene.semilla = 800000
	scene.movimientos = []
	scene.solicitar("estado")
	assert(root.content_scale_size == Vector2i(720, 1440))
	assert(scene.gestor.card_size == Vector2(120, 185))
	assert(scene.jugar.position.y + scene.jugar.size.y <= 1440)
	assert(scene.mano_scroll.position.x + scene.mano_scroll.size.x <= 720)
	for label in scene.desktop_labels:
		assert(not label.visible)
	scene.jugar_seleccion()
	assert(scene.colocando)
	scene.seleccionar("mano", scene.vivo.mano[0])
	scene.seleccionar("visibles", scene.vivo.visibles[0][0])
	assert(scene.es_legal(scene.accion_jugar()))
	# A large hand stays in one horizontal row, wider than the viewport.
	var cards = scene.vivo.mano.duplicate(true)
	for i in range(24):
		var card = cards[i % cards.size()].duplicate()
		card.id = 200 + i
		card.valor = 4 + i / 2
		scene.vivo.mano.append(card)
	scene.mostrar()
	var positions = scene.zonas.mano.positions()
	for pos in positions:
		assert(pos.y == 12)
	assert(scene.mano_lienzo.custom_minimum_size.x > scene.mano_scroll.size.x)
	await process_frame
	var press = InputEventMouseButton.new()
	press.button_index = MOUSE_BUTTON_LEFT
	press.pressed = true
	press.position = scene.mano_scroll.global_position + Vector2(220, 60)
	scene.mano_scroll._input(press)
	var move = InputEventMouseMotion.new()
	move.position = press.position - Vector2(160, 0)
	scene.mano_scroll._input(move)
	assert(scene.mano_scroll.did_drag)
	assert(scene.mano_scroll.scroll_horizontal > 0)
	press.pressed = false
	press.position = move.position
	scene.mano_scroll._input(press)
	scene.vivo.mano = cards
	scene.mostrar()
	await process_frame
	await process_frame
	assert(scene.mano_scroll.scroll_horizontal == 0)
	scene.vivo.monton = cards.duplicate()
	scene.vivo.monton_completo = cards + cards + cards
	scene.vivo.tam_monton = 9
	scene.mostrar()
	assert(scene.zonas.monton._held_cards.size() == 1)
	assert(not scene.conteos.visible)
	assert(not scene.mensaje.visible)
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
