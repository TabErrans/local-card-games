extends Control

const Zona = preload("res://scripts/card_zone.gd")
const Mano = preload("res://scripts/hand_zone.gd")
const CartaLocal = preload("res://scripts/selectable_card.gd")
const REVERSO = "res://assets/spanish/card_back.svg"
var gestor: CardManager
var zonas: Dictionary = {}
var texturas: Dictionary = {}
var vivo: Dictionary = {}
var movimientos: Array = []
var semilla: int
var seleccion: Array = []
var ciega: int = -1
var ocupado: bool = false
var baraja_actual: String = "francesa"
const RULES = "blocked-faceup-v8"
var variante_actual: String = "classic"
var selector_variante: OptionButton
var selector_tres: OptionButton
var three_mode: String = "transparent"
var difficulty: String = "easy"
var selector_difficulty: OptionButton
var intercambio: Dictionary = {}
var colocando: bool = false
var instrucciones: Label
var selector_baraja: OptionButton
var persistir: bool = DisplayServer.get_name() != "headless"
var temporizador: Timer
var revisar_aprendizaje: Timer
var mensaje: Label
var turno: Label
var conteos: Label
var aprendizaje_estado: Dictionary = {}
var menu: Control
var mazo_visual: VBoxContainer
var mazo_contador: Label
var mostrar_mazo: CheckButton
var rival: Label
var fase: Label
var jugar: Button
var recoger: Button
var bloquear: Button
var repeticiones: Label
var mano_scroll: ScrollContainer
var mano_lienzo: Control
var ayuda: AcceptDialog
var developer_window: Window
var comparison_timer: Timer
var desktop_labels: Array[Label] = []
var menu_button: Button
var pile_button: Button
var pile_popup: AcceptDialog
var pile_content: VBoxContainer
var reveal_seconds: float = 1.6
var history_window: AcceptDialog

func etiqueta(texto: String, pos: Vector2, tam: int = 18) -> Label:
	var l = Label.new()
	l.text = texto
	l.position = pos
	l.add_theme_font_size_override("font_size", tam)
	gestor.add_child(l)
	return l

func boton(texto: String, pos: Vector2, accion: Callable) -> Button:
	var b = Button.new()
	b.text = texto
	b.position = pos
	b.custom_minimum_size = Vector2(150, 40)
	b.pressed.connect(accion)
	gestor.add_child(b)
	return b

func _ready() -> void:
	Locale.apply_view()
	gestor = CardManager.new()
	gestor.card_size = Vector2(78, 120)
	gestor.card_factory_scene = preload("res://scenes/card_factory.tscn")
	add_child(gestor)
	desktop_labels.append(etiqueta(tr("SHITHEAD · DOS JUGADORES · LOCAL"), Vector2(28, 12), 14))
	desktop_labels.append(etiqueta(tr("Quédate sin cartas"), Vector2(28, 35), 30))
	menu_button = boton(tr("Menú ▾"), Vector2(28, 84), toggle_menu)
	selector_baraja = OptionButton.new()
	selector_baraja.position = Vector2(192, 84)
	selector_baraja.size = Vector2(270, 40)
	for titulo in [tr("Francesa · 52 cartas"), tr("Española · 40 cartas"), tr("Española · 48 cartas")]:
		selector_baraja.add_item(titulo)
	selector_baraja.item_selected.connect(cambiar_baraja)
	gestor.add_child(selector_baraja)
	selector_variante = OptionButton.new()
	selector_variante.position = Vector2(660, 136)
	selector_variante.size = Vector2(570, 32)
	selector_variante.add_item(tr("Clásica · cuatro iguales en mesa barren"))
	selector_variante.add_item(tr("Variante · cuatro iguales en mano salen del juego"))
	selector_variante.item_selected.connect(cambiar_variante)
	gestor.add_child(selector_variante)
	selector_tres = OptionButton.new()
	selector_tres.add_item(tr("3 · Transparente (base)"))
	selector_tres.add_item(tr("3 · Copia valor y efecto"))
	selector_tres.item_selected.connect(cambiar_tres)
	gestor.add_child(selector_tres)
	selector_difficulty = OptionButton.new()
	for label in [tr("Fácil · Base"), tr("Difícil · Estratega"), tr("Adaptativo · tus partidas")]:
		selector_difficulty.add_item(label)
	selector_difficulty.item_selected.connect(cambiar_dificultad)
	gestor.add_child(selector_difficulty)
	crear_menu()
	crear_mazo()
	rival = etiqueta(tr("Red neuronal"), Vector2(28, 140), 21)
	desktop_labels.append(etiqueta(tr("Mesa del rival · visibles sobre ocultas"), Vector2(28, 174), 15))
	desktop_labels.append(etiqueta(tr("Mano del rival"), Vector2(360, 174), 15))
	crear_zona("rival_ocultas", gestor, Vector2(28, 218), 3)
	crear_zona("rival_visibles", gestor, Vector2(28, 200), 3)
	zonas.rival_visibles.z_index = 2
	crear_zona("rival_mano", gestor, Vector2(360, 200), 3)
	conteos = etiqueta("", Vector2(28, 350), 18)
	conteos.size.x = 450
	conteos.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	crear_zona("monton", gestor, Vector2(530, 344), 4)
	pile_button = boton("", Vector2(530, 344), show_pile)
	pile_button.flat = true
	pile_button.size = Vector2(90, 130)
	pile_button.tooltip_text = "Ver montón" if Locale.language == "es" else "View pile"
	pile_popup = AcceptDialog.new()
	pile_popup.title = "Montón" if Locale.language == "es" else "Pile"
	pile_popup.get_ok_button().custom_minimum_size = Vector2(140, 64)
	pile_popup.get_ok_button().add_theme_font_size_override("font_size", 26)
	pile_popup.confirmed.connect(resume_after_pile)
	pile_popup.canceled.connect(resume_after_pile)
	add_child(pile_popup)
	turno = etiqueta("", Vector2(28, 442), 20)
	mensaje = etiqueta("", Vector2(28, 476), 17)
	mensaje.size = Vector2(1200, 46)
	mensaje.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	desktop_labels.append(etiqueta(tr("Tu mesa · visibles sobre ocultas"), Vector2(28, 533), 16))
	crear_zona("ocultas", gestor, Vector2(28, 583), 3)
	crear_zona("visibles", gestor, Vector2(28, 565), 3)
	zonas.visibles.z_index = 2
	fase = etiqueta(tr("Tu mano"), Vector2(360, 533), 16)
	mano_scroll = load("res://scripts/hand_scroll.gd").new()
	mano_scroll.position = Vector2(360, 565)
	mano_scroll.size = Vector2(890, 250)
	mano_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	mano_scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	gestor.add_child(mano_scroll)
	mano_lienzo = Control.new()
	mano_lienzo.custom_minimum_size = Vector2(855, 130)
	mano_scroll.add_child(mano_lienzo)
	crear_zona("mano", mano_lienzo, Vector2(5, 6), 9)
	jugar = boton(tr("Jugar selección"), Vector2(28, 740), jugar_seleccion)
	jugar.custom_minimum_size = Vector2(280, 58)
	jugar.add_theme_font_size_override("font_size", 23)
	for state in ["normal", "hover", "pressed", "disabled"]:
		var style = StyleBoxFlat.new()
		style.bg_color = Color("246b55") if state == "normal" else Color("328b6e") if state == "hover" else Color("184b3d") if state == "pressed" else Color("263c34")
		style.set_corner_radius_all(12)
		jugar.add_theme_stylebox_override(state, style)
	recoger = boton(tr("Recoger montón"), Vector2(210, 740), recoger_monton)
	bloquear = boton(tr("Terminar en bloqueo"), Vector2(28, 810), reclamar_bloqueo)
	bloquear.custom_minimum_size = Vector2(280, 40)
	repeticiones = etiqueta("", Vector2(330, 825), 15)
	instrucciones = etiqueta(tr("Juega una carta válida. Si no tienes ninguna, recoges automáticamente. Las ocultas se revelan a ciegas."), Vector2(28, 840), 16)
	ayuda = AcceptDialog.new()
	ayuda.title = tr("Reglas de esta versión")
	ayuda.dialog_text = tr("Francesa (52) o española (40/48). Gana quien se queda sin cartas.\n\nCada jugador recibe 3 ocultas, 3 visibles y 3 en mano.\nAntes de empezar puedes intercambiar mano y visibles. Confirma con Empezar partida.\nEl rival también elige sus visibles; después empieza quien tiene la combinación más baja en mano.\n\nJuega una o varias cartas iguales, de valor igual o mayor al montón.\nAs alto. El 2 reinicia. El 3 es transparente: conserva el valor anterior sin repetir efectos.\nEl 10 (sota española) se juega siempre: quema y repites turno.\nClásica: cuatro iguales consecutivas barren y repites, si la jugada es legal.\nVariante: cuatro iguales juntas en mano salen automáticamente sin gastar turno ni barrer.\nEn mesa barren al completar cuatro consecutivas entre ambos jugadores (1+3, 2+2, 1+2+1…).\nEl 7 permite 7 o menos. El 8 obliga a jugar otra carta de 8 o más.\nEl 2, el 3 y el 10 se pueden jugar siempre. Si no puedes seguir al ocho, recoges.\nSe roba hasta tres antes del turno extra; si era tu última carta, ganas.\n\nRoba hasta tener 3 en mano mientras quede mazo.\nSin mano ni mazo, juegas las visibles; después las ocultas a ciegas.\nSi no tienes ninguna carta válida, recoges automáticamente y pasa el turno. Las visibles bloqueadas permanecen en la mesa al recoger.\nSi una oculta no supera, recoges el montón junto con esa carta.\n\nLa red aprende al terminar partidas. El modelo no cambia a mitad de juego.")
	ayuda.dialog_text += "\n\n" + tr("Variante opcional del 3: copia el valor y el efecto anteriores. Sobre un 8 obliga a seguir jugando. Para barrer cuatro iguales cuentan solo los números impresos.")
	add_child(ayuda)
	temporizador = Timer.new()
	temporizador.one_shot = true
	temporizador.wait_time = 1.0
	temporizador.timeout.connect(func(): solicitar("agente"))
	add_child(temporizador)
	revisar_aprendizaje = Timer.new()
	revisar_aprendizaje.wait_time = 3
	revisar_aprendizaje.timeout.connect(consultar_aprendizaje)
	add_child(revisar_aprendizaje)
	comparison_timer = Timer.new()
	comparison_timer.wait_time = 1
	comparison_timer.timeout.connect(refresh_comparison)
	add_child(comparison_timer)
	if Locale.mobile_view:
		configure_mobile()
	revisar_aprendizaje.start()
	if persistir and FileAccess.file_exists("user://shithead_actual.json"):
		var guardada = JSON.parse_string(FileAccess.get_file_as_string("user://shithead_actual.json"))
		if guardada is Dictionary and guardada.get("reglas", "base-v1") != RULES:
			DirAccess.make_dir_recursive_absolute("user://archive")
			var ruta_archivo = "user://archive/game-previous-%s-%s.json" % [str(guardada.get("semilla", 0)), str(Time.get_unix_time_from_system())]
			var archivo_anterior = FileAccess.open(ruta_archivo, FileAccess.WRITE)
			if archivo_anterior:
				archivo_anterior.store_string(JSON.stringify(guardada))
				archivo_anterior.close()
				nueva_partida()
				mensaje.text = tr("Partida anterior archivada. Las visibles bloqueadas se quedan en la mesa al recoger.")
			else:
				mensaje.text = tr("No se pudo archivar la partida anterior; se ha conservado sin cambios.")
		elif guardada is Dictionary and guardada.has("semilla") and guardada.has("movimientos"):
			difficulty = guardada.get("difficulty", "adaptive")
			selector_difficulty.select(["easy", "hard", "adaptive"].find(difficulty))
			semilla = int(guardada.semilla)
			three_mode = guardada.get("three_mode", "transparent")
			selector_tres.select(1 if three_mode == "copy_effect" else 0)
			variante_actual = guardada.get("variante", "classic")
			selector_variante.select(1 if variante_actual == "auto_four" else 0)
			baraja_actual = guardada.get("baraja", "francesa")
			selector_baraja.select(["francesa", "espanola", "espanola48"].find(baraja_actual))
			movimientos = guardada.movimientos
			solicitar("estado")
		else:
			nueva_partida()
	else:
		nueva_partida()

	if not Locale.table_view_state.is_empty():
		var restored = Locale.table_view_state
		Locale.table_view_state = {}
		if int(restored.semilla) == semilla:
			vivo = restored.vivo
			colocando = restored.colocando
			mostrar()

func crear_zona(nombre: String, padre: Node, pos: Vector2, columnas: int) -> void:
	var z = Mano.new() if nombre == "mano" else Zona.new()
	z.position = pos
	z.columnas = columnas
	z.enable_drop_zone = false
	padre.add_child(z)
	zonas[nombre] = z
	z.seleccionada.connect(func(info): seleccionar(nombre, info))

func textura(ruta: String) -> Texture2D:
	if not texturas.has(ruta):
		texturas[ruta] = load(ruta)
	return texturas[ruta]

func carta(info: Dictionary, z: CardContainer) -> void:
	var c = CartaLocal.new()
	for nombre in ["FrontFace", "BackFace"]:
		var cara = Control.new()
		cara.name = nombre
		cara.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var imagen = TextureRect.new()
		imagen.name = "TextureRect"
		imagen.mouse_filter = Control.MOUSE_FILTER_IGNORE
		imagen.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		imagen.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		cara.add_child(imagen)
		c.add_child(cara)
	c.card_size = gestor.card_size
	c.size = gestor.card_size
	c.card_info = info
	c.card_name = info.nombre
	c.tooltip_text = Locale.text(info.nombre + " " + info.get("palo", ""))
	z.cards_node.add_child(c)
	c.set_faces(textura(info.imagen), textura(REVERSO))
	z.add_card(c)
	if z == zonas.get("mano"):
		var shadow = Panel.new()
		shadow.size = gestor.card_size
		shadow.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var style = StyleBoxFlat.new()
		style.bg_color = Color("fffdf1")
		style.shadow_color = Color(0, 0, 0, 0.6)
		style.shadow_size = 7
		style.shadow_offset = Vector2(0, 5)
		style.set_corner_radius_all(5)
		shadow.add_theme_stylebox_override("panel", style)
		c.get_node("FrontFace").add_child(shadow)
		c.get_node("FrontFace").move_child(shadow, 0)
		var badge = Label.new()
		var rank = int(info.valor)
		badge.text = "A" if rank == 1 else "J" if rank == 11 else "Q" if rank == 12 else "K" if rank == 13 else str(rank)
		if baraja_actual != "francesa" and rank != 1:
			badge.text = str(rank)
		badge.position = Vector2(3, 3)
		badge.add_theme_font_size_override("font_size", 32 if Locale.mobile_view else 23)
		var background = StyleBoxFlat.new()
		background.bg_color = Color("193f35")
		background.set_content_margin_all(4)
		background.set_corner_radius_all(4)
		badge.add_theme_stylebox_override("normal", background)
		badge.mouse_filter = Control.MOUSE_FILTER_IGNORE
		c.get_node("FrontFace").add_child(badge)

func oculta(indice: int) -> Dictionary:
	return {"nombre": tr("Carta oculta"), "imagen": REVERSO, "indice": indice}

func cambiar_baraja(indice: int) -> void:
	menu.hide()
	var elegida = ["francesa", "espanola", "espanola48"][indice]
	if elegida == baraja_actual:
		return
	if vivo.is_empty() or vivo.terminada:
		baraja_actual = elegida
		nueva_partida()
		return
	var dialogo = ConfirmationDialog.new()
	dialogo.title = tr("Cambiar baraja")
	dialogo.dialog_text = tr("Cambiar de baraja empieza una partida nueva. ¿Continuar?")
	add_child(dialogo)
	dialogo.confirmed.connect(func(): baraja_actual = elegida; nueva_partida(); dialogo.queue_free())
	dialogo.canceled.connect(func(): selector_baraja.select(["francesa", "espanola", "espanola48"].find(baraja_actual)); dialogo.queue_free())
	dialogo.popup_centered()

func cambiar_variante(indice: int) -> void:
	menu.hide()
	var elegida = "auto_four" if indice == 1 else "classic"
	if elegida == variante_actual:
		return
	if vivo.is_empty() or vivo.terminada:
		variante_actual = elegida
		nueva_partida()
		return
	temporizador.stop()
	var dialogo = ConfirmationDialog.new()
	dialogo.title = tr("Cambiar variante")
	dialogo.dialog_text = tr("La variante se aplica a una partida nueva. ¿Repartir otra?")
	add_child(dialogo)
	dialogo.confirmed.connect(func(): variante_actual = elegida; nueva_partida(); dialogo.queue_free())
	dialogo.canceled.connect(func():
		selector_variante.select(1 if variante_actual == "auto_four" else 0)
		if not vivo.terminada and vivo.turno == 1:
			temporizador.start()
		dialogo.queue_free())
	dialogo.popup_centered()

func confirmar_nueva() -> void:
	if vivo.is_empty() or vivo.terminada:
		nueva_partida()
		return
	temporizador.stop()
	var dialogo = ConfirmationDialog.new()
	dialogo.title = tr("Nueva partida")
	dialogo.dialog_text = tr("¿Dejar esta partida incompleta y repartir otra? Solo las partidas terminadas entrenan la red.")
	add_child(dialogo)
	dialogo.confirmed.connect(func(): nueva_partida(); dialogo.queue_free())
	dialogo.canceled.connect(func():
		if not vivo.terminada and vivo.turno == 1:
			temporizador.start()
		dialogo.queue_free())
	dialogo.popup_centered()

func nueva_partida() -> void:
	temporizador.stop()
	semilla = randi()
	movimientos = []
	colocando = false
	seleccion = []
	ciega = -1
	solicitar("estado")

func ejecutar(peticion: Dictionary) -> Dictionary:
	return Locale.local_request("shithead", peticion)

func solicitar(accion: String, jugada: Dictionary = {}) -> void:
	if ocupado:
		return
	ocupado = true
	var r = ejecutar({"accion": accion, "semilla": semilla, "baraja": baraja_actual, "reglas": RULES, "variante": variante_actual, "three_mode": three_mode, "difficulty": difficulty, "movimientos": movimientos, "jugada": jugada})
	ocupado = false
	if r.has("error"):
		mensaje.show()
		mensaje.text = r.error
		return
	if persistir:
		var archivo = FileAccess.open("user://shithead_actual.json", FileAccess.WRITE)
		if archivo:
			archivo.store_string(JSON.stringify({"semilla": semilla, "baraja": baraja_actual, "reglas": RULES, "variante": variante_actual, "three_mode": three_mode, "difficulty": difficulty, "movimientos": r.movimientos}))
			archivo.close()
	if r.get("revelacion") is Dictionary and not vivo.is_empty():
		await animate_reveal(r.revelacion)
	apply_result(r)

func apply_result(result: Dictionary) -> void:
	vivo = result
	difficulty = vivo.get("difficulty", difficulty)
	selector_difficulty.select(["easy", "hard", "adaptive"].find(difficulty))
	intercambio.clear()
	movimientos = vivo.movimientos
	seleccion = []
	ciega = -1
	ocupado = false
	menu_button.disabled = false
	pile_button.disabled = false
	mostrar()
	if OS.get_name() == "Android" and "--cards-ci-smoke" in OS.get_cmdline_user_args():
		print("CARDS_ANDROID_SMOKE_OK")

func animate_reveal(event: Dictionary) -> void:
	ocupado = true
	vivo = vivo.duplicate(true)
	vivo.monton = [event.carta]
	vivo.monton_completo = event.monton
	vivo.tam_monton = event.monton.size()
	vivo.ocultas[int(event.jugador)][int(event.indice)] = false
	mostrar()
	temporizador.stop()
	for zone in zonas.values():
		zone.interactiva = false
		zone._update_card_states()
	jugar.disabled = true
	bloquear.disabled = true
	menu_button.disabled = true
	pile_button.disabled = true
	await get_tree().create_timer(reveal_seconds).timeout

func toggle_menu() -> void:
	if ocupado: return
	if menu.visible: menu.hide()
	else: menu.popup()

func resume_table() -> void:
	if ocupado or menu.visible or vivo.is_empty(): return
	for child in get_children():
		if child is Window and child.visible: return
	if not vivo.terminada and vivo.turno == 1:
		temporizador.start()

func get_history_window() -> AcceptDialog:
	if not is_instance_valid(history_window):
		history_window = load("res://scripts/history_panel.gd").new()
		add_child(history_window)
		history_window.confirmed.connect(func(): resume_table.call_deferred())
		history_window.canceled.connect(func(): resume_table.call_deferred())
	return history_window

func open_stats() -> void:
	menu.hide()
	temporizador.stop()
	get_history_window().show_stats(ejecutar({"accion": "player_stats"}))

func open_export() -> void:
	menu.hide()
	temporizador.stop()
	get_history_window().show_export(ejecutar({"accion": "history_export"}))

func consultar_aprendizaje() -> void:
	if ocupado:
		return
	var r = ejecutar({"accion": "aprendizaje"})
	if not r.has("error"):
		aprendizaje_estado = r
		actualizar_developer_aprendizaje()
		if r.estado in ["listo", "error"]:
			revisar_aprendizaje.stop()

func mostrar() -> void:
	Card.hovering_card_count = 0
	Card.holding_card_count = 0
	for z in zonas.values():
		z.clear_cards()
		z.interactiva = false
	var humano = vivo.turno == 0 and not vivo.terminada
	for nombre in ["mano", "visibles", "ocultas"]:
		zonas[nombre].interactiva = humano and (vivo.fase == nombre or (vivo.get("preparando", false) and colocando and nombre in ["mano", "visibles"]))
	for info in vivo.visibles[1]:
		carta(info, zonas.rival_visibles)
	for i in range(3):
		if vivo.ocultas[1][i]:
			carta(oculta(i), zonas.rival_ocultas)
	for i in range(mini(3, int(vivo.mano_rival))):
		carta(oculta(i), zonas.rival_mano)
	if not vivo.monton.is_empty():
		carta(vivo.monton[-1], zonas.monton)
	for info in vivo.visibles[0]:
		carta(info, zonas.visibles)
	for i in range(3):
		if vivo.ocultas[0][i]:
			carta(oculta(i), zonas.ocultas)
	for info in mano_ordenada():
		carta(info, zonas.mano)
	mano_lienzo.custom_minimum_size = Vector2(zonas.mano.content_width(), zonas.mano.content_height())
	rival.text = tr("%s · Mano: %d cartas · Total restante: %d") % [Locale.text(vivo.get("opponent_name", "Red neuronal")), vivo.mano_rival, vivo.restantes[1]]
	conteos.text = tr("Montón: %d cartas\nQuemadas: %d") % [vivo.tam_monton, vivo.quemadas]
	mazo_contador.text = tr("%d por robar") % int(vivo.mazo)
	turno.text = (tr("¡Has ganado!") if vivo.ganador == 0 else tr("Gana la red")) if vivo.terminada else (tr("Tu turno · juega desde ") + Locale.text(vivo.fase) if humano else tr("La red está eligiendo…"))
	if vivo.get("bloqueada", false):
		turno.text = tr("Tablas por bloqueo · nadie gana")
	turno.visible = vivo.terminada
	mensaje.visible = false
	conteos.hide()
	instrucciones.visible = false
	if vivo.get("preparando", false):
		turno.text = tr("Preparación · intercambia mano y visibles") if humano else tr("La red está preparando sus cartas…")
		instrucciones.text = tr("Pulsa una carta de mano y una visible para intercambiarlas. Repite y pulsa Empezar partida.")
	else:
		instrucciones.text = tr("Juega una carta válida. Si no tienes ninguna, recoges automáticamente. Las ocultas se revelan a ciegas.")
	fase.text = tr("Tu mano · %d cartas") % vivo.mano.size()
	mensaje.text = Locale.text(vivo.mensaje)
	if vivo.get("history") is Dictionary and not vivo.history.get("saved", true):
		mensaje.show()
		mensaje.text = tr("Historial lleno: esta partida no se ha guardado ni usado para entrenar. Revisa Developer → Historial.")
	aprendizaje_estado = vivo.aprendizaje
	actualizar_developer_aprendizaje()
	actualizar_botones()
	if Locale.mobile_view:
		rival.text = ("Rival · %d" if Locale.language == "es" else "Opponent · %d") % vivo.mano_rival
		conteos.text = ("Montón · %d" if Locale.language == "es" else "Pile · %d") % vivo.tam_monton
		mazo_contador.text = str(int(vivo.mazo))
		fase.text = ("Tu mano · %d" if Locale.language == "es" else "Your hand · %d") % vivo.mano.size()
	if vivo.terminada or vivo.aprendizaje.estado == "entrenando":
		revisar_aprendizaje.start()
	else:
		revisar_aprendizaje.stop()
	if not vivo.terminada and vivo.turno == 1:
		temporizador.start()

func seleccionar(zona: String, info: Dictionary) -> void:
	if ocupado or vivo.terminada or vivo.turno != 0:
		return
	if vivo.get("preparando", false):
		if colocando:
			seleccionar_intercambio(zona, info)
		return
	if zona != vivo.fase:
		return
	if zona == "ocultas":
		ciega = int(info.indice)
	else:
		var id = int(info.id)
		if seleccion.has(id):
			seleccion.erase(id)
		else:
			var visibles = vivo.mano if zona == "mano" else vivo.visibles[0]
			for c in visibles:
				if seleccion.has(int(c.id)) and c.valor != info.valor:
					seleccion.clear()
					break
			seleccion.append(id)
		seleccion.sort()
	for c in zonas[zona]._held_cards:
		var marcado = int(c.card_info.indice) == ciega if zona == "ocultas" else seleccion.has(int(c.card_info.id))
		c.modulate = Color(0.65, 1, 0.73) if marcado else Color.WHITE
		c.get_node("FrontFace").position.y = -10 if marcado else 0
	actualizar_botones()

func seleccionar_intercambio(zona: String, info: Dictionary) -> void:
	if zona not in ["mano", "visibles"]:
		return
	if intercambio.is_empty() or intercambio.zona == zona:
		if not intercambio.is_empty() and int(intercambio.id) == int(info.id):
			intercambio.clear()
		else:
			intercambio = {"zona": zona, "id": int(info.id)}
	else:
		var mano_id = int(info.id) if zona == "mano" else int(intercambio.id)
		var visible_id = int(info.id) if zona == "visibles" else int(intercambio.id)
		var im = -1
		var iv = -1
		for i in range(vivo.mano.size()):
			if int(vivo.mano[i].id) == mano_id:
				im = i
		for i in range(vivo.visibles[0].size()):
			if int(vivo.visibles[0][i].id) == visible_id:
				iv = i
		if im >= 0 and iv >= 0:
			var anterior = vivo.mano[im]
			vivo.mano[im] = vivo.visibles[0][iv]
			vivo.visibles[0][iv] = anterior
		intercambio.clear()
		mostrar()
	for nombre in ["mano", "visibles"]:
		for c in zonas[nombre]._held_cards:
			var marcado = not intercambio.is_empty() and intercambio.zona == nombre and int(c.card_info.id) == int(intercambio.id)
			c.modulate = Color(0.65, 1, 0.73) if marcado else Color.WHITE

func accion_jugar() -> Dictionary:
	if vivo.get("preparando", false):
		var ids: Array = []
		for c in vivo.visibles[0]:
			ids.append(int(c.id))
		ids.sort()
		return {"tipo": "preparar", "visibles": ids}
	if vivo.get("fase", "") == "ocultas":
		return {"tipo": "ciega", "indice": ciega}
	return {"tipo": "jugar", "cartas": seleccion.duplicate()}

func accion_recoger() -> Dictionary:
	return {"tipo": "recoger"}

func es_legal(a: Dictionary) -> bool:
	for permitida in vivo.get("legales", []):
		if permitida.tipo != a.tipo:
			continue
		if a.tipo == "preparar":
			var iguales = permitida.visibles.size() == a.visibles.size()
			if iguales:
				for i in range(a.visibles.size()):
					if int(permitida.visibles[i]) != int(a.visibles[i]):
						iguales = false
			if iguales:
				return true
		if a.tipo == "ciega" and int(permitida.indice) == int(a.indice):
			return true
		if a.tipo == "recoger" and int(permitida.get("carta", -1)) == int(a.get("carta", -1)):
			return true
		if a.tipo == "jugar" and permitida.cartas.size() == a.cartas.size():
			var iguales = true
			for i in range(a.cartas.size()):
				if int(permitida.cartas[i]) != int(a.cartas[i]):
					iguales = false
			if iguales:
				return true
	return false

func actualizar_botones() -> void:
	recoger.visible = false
	var count = int(vivo.get("repetitions", 0))
	bloquear.visible = not vivo.terminada and count >= 2
	bloquear.disabled = not vivo.get("can_claim_block", false)
	repeticiones.visible = bloquear.visible
	repeticiones.text = tr("Misma posición: %d / 3") % count
	var style = jugar.get_theme_stylebox("normal") as StyleBoxFlat
	style.bg_color = Color("32966c") if vivo.terminada else Color("246b55")
	style.border_color = Color("a0efc3")
	style.set_border_width_all(2 if vivo.terminada else 0)
	if vivo.terminada:
		jugar.text = tr("Volver a jugar  ↻")
		jugar.disabled = false
		return
	jugar.text = (tr("Empezar  ▶") if colocando else tr("Colocar cartas")) if vivo.get("preparando", false) else tr("Revelar carta") if vivo.get("fase", "") == "ocultas" else tr("Jugar selección")
	jugar.disabled = not es_legal(accion_jugar())
	recoger.disabled = not es_legal(accion_recoger())

func jugar_seleccion() -> void:
	if vivo.terminada:
		nueva_partida()
		return
	if vivo.get("preparando", false) and not colocando:
		colocando = true
		mostrar()
		jugar.tooltip_text = tr("Pulsa una carta de mano y una visible para intercambiarlas. Después, empieza la partida.")
		return
	jugar.tooltip_text = ""
	solicitar("jugar", accion_jugar())

func recoger_monton() -> void:
	solicitar("jugar", accion_recoger())

func abrir_developer() -> void:
	if ocupado or vivo.is_empty():
		return
	temporizador.stop()
	var result = ejecutar({"accion": "developer", "reglas": RULES, "variante": variante_actual, "three_mode": three_mode, "difficulty": difficulty, "semilla": semilla, "baraja": baraja_actual, "movimientos": movimientos})
	if result.has("error"):
		mensaje.show()
		mensaje.text = result.error
		if not vivo.terminada and vivo.turno == 1:
			temporizador.start()
		return
	if not is_instance_valid(developer_window):
		developer_window = load("res://scripts/developer.gd").new()
		add_child(developer_window)
		developer_window.comparison_requested.connect(func():
			developer_window.show_comparison(ejecutar({"accion": "compare_start"}))
			comparison_timer.start())
		developer_window.history_limit_requested.connect(func(capacity): developer_window.show_history(ejecutar({"accion": "history_limit", "capacity": capacity})))
		developer_window.inspection_closed.connect(func():
			if not vivo.terminada and vivo.turno == 1:
				temporizador.start())
	developer_window.load_report(result)
	developer_window.show_ranking(ejecutar({"accion": "ranking"}))
	developer_window.show_history(ejecutar({"accion": "history"}))
	refresh_comparison()
	consultar_aprendizaje()
	actualizar_developer_aprendizaje()
	developer_window.popup_centered(Vector2i(672, 1280) if Locale.mobile_view else Vector2i(1050, 720))

func crear_menu() -> void:
	menu = load("res://scripts/table_menu.gd").new()
	add_child(menu)
	var margen = MarginContainer.new()
	for edge in ["left", "right", "top", "bottom"]:
		margen.add_theme_constant_override("margin_" + edge, 14)
	menu.panel.add_child(margen)
	var lista = VBoxContainer.new()
	lista.add_theme_constant_override("separation", 16 if Locale.mobile_view else 10)
	var scroll = ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(620, 1120) if Locale.mobile_view else Vector2(580, 660)
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	margen.add_child(scroll)
	lista.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.add_child(lista)
	menu.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 20)
	menu.about_to_popup.connect(func():
		if is_instance_valid(temporizador): temporizador.stop())
	menu.closed.connect(func(): resume_table.call_deferred())
	var view = OptionButton.new()
	view.add_item("Vista PC" if Locale.language == "es" else "Desktop view")
	view.add_item("Móvil · vertical" if Locale.language == "es" else "Mobile · portrait")
	view.select(1 if Locale.mobile_view else 0)
	view.item_selected.connect(func(index):
		menu.hide()
		Locale.table_view_state = {"vivo": vivo.duplicate(true), "colocando": colocando, "semilla": semilla}
		Locale.choose_view(index == 1)
		get_tree().reload_current_scene.call_deferred())
	lista.add_child(view)
	var nueva = Button.new()
	nueva.text = tr("Nueva partida")
	nueva.pressed.connect(func(): menu.hide(); confirmar_nueva())
	lista.add_child(nueva)
	for pair in [["Estadísticas" if Locale.language == "es" else "Player stats", open_stats], ["Exportar historial" if Locale.language == "es" else "Export history", open_export]]:
		var action_button = Button.new()
		action_button.text = pair[0]
		action_button.pressed.connect(pair[1])
		lista.add_child(action_button)
	var lang = OptionButton.new()
	lang.add_item("Idioma · Español")
	lang.add_item("Language · English")
	lang.select(1 if Locale.language == "en" else 0)
	lang.item_selected.connect(func(index):
		Locale.choose("en" if index == 1 else "es")
		menu.hide()
		get_tree().reload_current_scene.call_deferred())
	lista.add_child(lang)
	var capacity_title = Label.new()
	capacity_title.text = tr("Capacidad del historial")
	lista.add_child(capacity_title)
	var capacity = OptionButton.new()
	for label in ["Low · 10 MiB", "Medium · 100 MiB", "High · 500 MiB"]:
		capacity.add_item(label)
	var current = ejecutar({"accion": "history"})
	var level = ["low", "medium", "high"].find(current.get("capacity", "medium"))
	if level < 0:
		capacity.add_item(tr("Límite anterior: %d MiB") % int(current.get("limit_mib", 100)))
		level = 3
	capacity.select(level)
	menu.about_to_popup.connect(func():
		var saved = ejecutar({"accion": "history"})
		var index = ["low", "medium", "high"].find(saved.get("capacity", "custom"))
		if index >= 0: capacity.select(index))
	capacity.item_selected.connect(func(index):
		if index < 3:
			var result = ejecutar({"accion": "history_limit", "capacity": ["low", "medium", "high"][index]})
			if result.has("error"):
				mensaje.show()
				mensaje.text = result.error
		menu.hide())
	lista.add_child(capacity)
	var juego = OptionButton.new()
	juego.add_item(tr("Juego · Shithead"))
	juego.add_item(tr("Juego · Brisca / barajas"))
	juego.item_selected.connect(func(index):
		if index == 1:
			menu.hide()
			temporizador.stop()
			get_tree().change_scene_to_file("res://scenes/brisca.tscn"))
	lista.add_child(juego)
	for pair in [[tr("Dificultad"), selector_difficulty], [tr("Baraja"), selector_baraja], [tr("Variante"), selector_variante], [tr("Regla del tres"), selector_tres]]:
		var titulo = Label.new()
		titulo.text = pair[0]
		lista.add_child(titulo)
		pair[1].reparent(lista)
		pair[1].item_selected.connect(func(_index): menu.hide())
	mostrar_mazo = CheckButton.new()
	mostrar_mazo.text = tr("Mostrar mazo y cartas por robar")
	mostrar_mazo.button_pressed = true
	lista.add_child(mostrar_mazo)
	mostrar_mazo.toggled.connect(func(enabled):
		mazo_visual.visible = enabled
		if persistir:
			var settings = ConfigFile.new()
			settings.load("user://interface.cfg")
			settings.set_value("table", "show_deck", enabled)
			settings.save("user://interface.cfg"))
	for pair in [[tr("Reglas"), func(): ayuda.popup_centered(Vector2i(700, 500))], ["Developer", abrir_developer]]:
		var b = Button.new()
		b.text = pair[0]
		var action: Callable = pair[1]
		b.pressed.connect(func(): menu.hide(); action.call())
		lista.add_child(b)
	if Locale.mobile_view:
		selector_variante.set_item_text(0, "Clásica · cuatro en mesa" if Locale.language == "es" else "Classic · four on pile")
		selector_variante.set_item_text(1, "Retirar cuatro en mano" if Locale.language == "es" else "Remove four in hand")
	for item in lista.get_children():
		if item is Label:
			item.add_theme_font_size_override("font_size", 26 if Locale.mobile_view else 20)
		if item is BaseButton:
			item.custom_minimum_size.y = 88 if Locale.mobile_view else 48
			item.add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 20)
			if item is OptionButton:
				item.fit_to_longest_item = false
				item.clip_text = true
				item.get_popup().add_theme_font_size_override("font_size", 30 if Locale.mobile_view else 20)
				item.get_popup().add_theme_constant_override("v_separation", 24 if Locale.mobile_view else 10)

func crear_mazo() -> void:
	mazo_visual = VBoxContainer.new()
	mazo_visual.position = Vector2(1080, 330)
	mazo_visual.add_theme_constant_override("separation", 6)
	gestor.add_child(mazo_visual)
	var reverso = TextureRect.new()
	reverso.texture = textura(REVERSO)
	reverso.custom_minimum_size = Vector2(90, 110)
	reverso.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	reverso.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	reverso.mouse_filter = Control.MOUSE_FILTER_IGNORE
	mazo_visual.add_child(reverso)
	mazo_contador = Label.new()
	mazo_contador.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	mazo_visual.add_child(mazo_contador)
	if persistir:
		var settings = ConfigFile.new()
		if settings.load("user://interface.cfg") == OK:
			mostrar_mazo.button_pressed = settings.get_value("table", "show_deck", true)
	mazo_visual.visible = mostrar_mazo.button_pressed

func actualizar_developer_aprendizaje() -> void:
	if is_instance_valid(developer_window):
		developer_window.show_training(aprendizaje_estado)

func refresh_comparison() -> void:
	if not is_instance_valid(developer_window):
		return
	var result = ejecutar({"accion": "compare_status"})
	developer_window.show_comparison(result)
	if result.get("state", "idle") in ["queued", "running"]:
		if comparison_timer.is_stopped(): comparison_timer.start()
	else:
		comparison_timer.stop()

func mano_ordenada() -> Array:
	var cards: Array = vivo.mano.duplicate()
	cards.sort_custom(func(a, b):
		var ra = 14 if int(a.valor) == 1 else int(a.valor)
		var rb = 14 if int(b.valor) == 1 else int(b.valor)
		return int(a.id) < int(b.id) if ra == rb else ra < rb)
	return cards

func cambiar_tres(index: int) -> void:
	menu.hide()
	var selected = "copy_effect" if index == 1 else "transparent"
	if selected == three_mode:
		return
	if vivo.is_empty() or vivo.terminada:
		three_mode = selected
		nueva_partida()
		return
	temporizador.stop()
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("Regla del tres")
	dialog.dialog_text = tr("La variante se aplica a una partida nueva. ¿Repartir otra?")
	add_child(dialog)
	dialog.confirmed.connect(func(): three_mode = selected; nueva_partida(); dialog.queue_free())
	dialog.canceled.connect(func():
		selector_tres.select(1 if three_mode == "copy_effect" else 0)
		if not vivo.terminada and vivo.turno == 1:
			temporizador.start()
		dialog.queue_free())
	dialog.popup_centered()

func cambiar_dificultad(index: int) -> void:
	menu.hide()
	var selected = ["easy", "hard", "adaptive"][index]
	if selected == difficulty:
		return
	if vivo.is_empty() or vivo.terminada:
		difficulty = selected
		nueva_partida()
		return
	temporizador.stop()
	var dialog = ConfirmationDialog.new()
	dialog.title = tr("Dificultad")
	dialog.dialog_text = tr("Cambiar la dificultad empieza una partida nueva. ¿Continuar?")
	add_child(dialog)
	dialog.confirmed.connect(func(): difficulty = selected; nueva_partida(); dialog.queue_free())
	dialog.canceled.connect(func():
		selector_difficulty.select(["easy", "hard", "adaptive"].find(difficulty))
		if not vivo.terminada and vivo.turno == 1:
			temporizador.start()
		dialog.queue_free())
	dialog.popup_centered()

func reclamar_bloqueo() -> void:
	if ocupado or not vivo.get("can_claim_block", false):
		return
	temporizador.stop()
	solicitar("bloqueo")

func configure_mobile() -> void:
	gestor.card_size = Vector2(120, 185)
	for label in desktop_labels:
		label.hide()
	menu_button.position = Vector2(24, 24)
	menu_button.custom_minimum_size = Vector2(180, 64)
	menu_button.add_theme_font_size_override("font_size", 28)
	rival.position = Vector2(24, 110)
	rival.add_theme_font_size_override("font_size", 28)
	var locations = {
		"rival_visibles": Vector2(24, 160), "rival_ocultas": Vector2(24, 178),
		"rival_mano": Vector2(480, 160), "monton": Vector2(24, 455),
		"visibles": Vector2(24, 785), "ocultas": Vector2(24, 803)
	}
	for name in locations:
		zonas[name].position = locations[name]
		zonas[name].paso = Vector2(138, 200)
	zonas.rival_mano.paso.x = 40
	zonas.monton.position = Vector2(270, 450)
	pile_button.position = zonas.monton.position
	pile_button.size = Vector2(120, 185)
	zonas.monton.paso.x = 112
	conteos.position = Vector2(24, 420)
	conteos.add_theme_font_size_override("font_size", 26)
	mazo_visual.position = Vector2(552, 440)
	mazo_visual.get_child(0).custom_minimum_size = Vector2(120, 185)
	mazo_contador.add_theme_font_size_override("font_size", 28)
	turno.position = Vector2(24, 365)
	turno.size = Vector2(672, 44)
	turno.add_theme_font_size_override("font_size", 28)
	mensaje.position = Vector2(24, 675)
	mensaje.size = Vector2(672, 98)
	mensaje.add_theme_font_size_override("font_size", 25)
	fase.position = Vector2(24, 1005)
	fase.add_theme_font_size_override("font_size", 27)
	mano_scroll.position = Vector2(24, 1050)
	mano_lienzo.custom_minimum_size = Vector2(650, 200)
	mano_scroll.set_deferred("size", Vector2(672, 250))
	zonas.mano.available_width = 640
	zonas.mano.card_width = 120
	zonas.mano.same_rank_step = 44
	zonas.mano.group_gap = 16
	zonas.mano.paso.y = 205
	jugar.position = Vector2(24, 1320)
	jugar.custom_minimum_size = Vector2(672, 88)
	jugar.add_theme_font_size_override("font_size", 32)
	bloquear.position = Vector2(360, 24)
	bloquear.custom_minimum_size = Vector2(336, 64)
	repeticiones.position = Vector2(400, 100)

func resume_after_pile() -> void:
	if not vivo.is_empty() and not vivo.terminada and vivo.turno == 1:
		temporizador.start()

func show_pile() -> void:
	temporizador.stop()
	if is_instance_valid(pile_content):
		pile_popup.remove_child(pile_content)
		pile_content.queue_free()
	pile_content = VBoxContainer.new()
	pile_content.add_theme_constant_override("separation", 14)
	var count = Label.new()
	count.text = ("%d cartas" if Locale.language == "es" else "%d cards") % int(vivo.get("tam_monton", 0))
	count.add_theme_font_size_override("font_size", 28)
	pile_content.add_child(count)
	var scroll = ScrollContainer.new()
	scroll.custom_minimum_size = Vector2(600, 650) if Locale.mobile_view else Vector2(600, 400)
	var grid = GridContainer.new()
	grid.columns = 4
	grid.add_theme_constant_override("h_separation", 14)
	grid.add_theme_constant_override("v_separation", 14)
	scroll.add_child(grid)
	for info in vivo.get("monton_completo", vivo.get("monton", [])):
		var face = TextureRect.new()
		face.texture = textura(info.imagen)
		face.custom_minimum_size = Vector2(126, 194)
		face.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		face.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		grid.add_child(face)
	pile_content.add_child(scroll)
	pile_popup.add_child(pile_content)
	pile_popup.popup_centered()
