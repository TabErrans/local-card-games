extends Control

const Grid = preload("res://scripts/card_grid.gd")
var datos: Dictionary
var gestor: CardManager
var catalogo: CardContainer
var zonas: Array[CardContainer] = []
var tipo: OptionButton
var estado: Label
var detalle: Label
var puntos_a: Label
var puntos_b: Label
var informacion: Label
var boton_play: Button
var boton_atras: Button
var boton_siguiente: Button
var capa_catalogo: Control
var capa_partida: Control
var temporizador: Timer
var paso: int = 0
var modo: String = "catalogo"
var texturas: Dictionary = {}

func texto(contenedor: Node, contenido: String, pos: Vector2, tam: int = 18) -> Label:
	var label = Label.new()
	label.text = contenido
	label.position = pos
	label.add_theme_font_size_override("font_size", tam)
	contenedor.add_child(label)
	return label

func boton(contenido: String, pos: Vector2, accion: Callable) -> Button:
	var b = Button.new()
	b.text = contenido
	b.position = pos
	b.custom_minimum_size = Vector2(150, 42)
	b.pressed.connect(accion)
	gestor.add_child(b)
	return b

func _ready() -> void:
	Locale.apply_view(true)
	datos = JSON.parse_string(FileAccess.get_file_as_string("res://data/brisca_replay.json"))
	gestor = CardManager.new()
	gestor.card_size = Vector2(86, 133)
	gestor.card_factory_scene = preload("res://scenes/card_factory.tscn")
	add_child(gestor)
	texto(gestor, tr("BARAJAS / MESA LOCAL"), Vector2(32, 18), 14)
	texto(gestor, tr("Las cartas, sobre la mesa"), Vector2(32, 45), 30)
	boton(tr("Ver barajas"), Vector2(32, 100), func(): cambiar_modo("catalogo"))
	boton(tr("Partida de brisca"), Vector2(198, 100), func(): cambiar_modo("partida"))
	tipo = OptionButton.new()
	tipo.position = Vector2(390, 100)
	tipo.size = Vector2(260, 42)
	for nombre in [tr("Española · 40 cartas"), tr("Española · 48 cartas"), tr("Francesa · 52 cartas")]:
		tipo.add_item(nombre)
	tipo.item_selected.connect(func(_i): mostrar_baraja())
	gestor.add_child(tipo)
	detalle = texto(gestor, "", Vector2(32, 152), 17)
	capa_catalogo = Control.new()
	gestor.add_child(capa_catalogo)
	catalogo = crear_zona(capa_catalogo, Vector2(32, 202), 10, true)
	catalogo.seleccionada.connect(func(info): detalle.text = tr("%s de %s · Los puntos los define cada juego") % [info.nombre, info.palo])
	capa_partida = Control.new()
	gestor.add_child(capa_partida)
	puntos_a = texto(capa_partida, "", Vector2(32, 212), 24)
	puntos_b = texto(capa_partida, "", Vector2(32, 654), 24)
	informacion = texto(capa_partida, "", Vector2(32, 442), 18)
	zonas.append(crear_zona(capa_partida, Vector2(460, 208), 3, false))
	zonas.append(crear_zona(capa_partida, Vector2(510, 420), 2, false))
	zonas.append(crear_zona(capa_partida, Vector2(460, 650), 3, false))
	estado = texto(capa_partida, "", Vector2(32, 810), 18)
	estado.size.x = 1200
	estado.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	boton_atras = boton(tr("Anterior"), Vector2(690, 100), func(): pausar(); avanzar(-1))
	boton_play = boton(tr("Reproducir"), Vector2(860, 100), reproducir)
	boton_siguiente = boton(tr("Siguiente"), Vector2(1030, 100), func(): pausar(); avanzar(1))
	temporizador = Timer.new()
	temporizador.wait_time = 1.3
	temporizador.timeout.connect(func(): avanzar(1))
	add_child(temporizador)
	mostrar_baraja()
	cambiar_modo("catalogo")

func crear_zona(padre: Node, pos: Vector2, columnas: int, interactiva: bool) -> CardContainer:
	var zona = Grid.new()
	zona.position = pos
	zona.columnas = columnas
	zona.interactiva = interactiva
	zona.enable_drop_zone = false
	padre.add_child(zona)
	return zona

func textura(ruta: String) -> Texture2D:
	if not texturas.has(ruta):
		texturas[ruta] = load(ruta)
	return texturas[ruta]

func agregar_carta(info: Dictionary, zona: CardContainer) -> Card:
	# Reutiliza Card y sus animaciones/arrastre del framework revisado.
	var carta = Card.new()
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
		carta.add_child(cara)
	carta.card_size = gestor.card_size
	carta.size = gestor.card_size
	carta.card_info = info
	carta.card_name = tr("%s de %s") % [info.nombre, info.palo]
	carta.tooltip_text = carta.card_name
	zona.cards_node.add_child(carta)
	carta.set_faces(textura(info.imagen), textura("res://assets/spanish/card_back.svg"))
	zona.add_card(carta)
	return carta

func mostrar_baraja() -> void:
	catalogo.clear_cards()
	Card.hovering_card_count = 0
	Card.holding_card_count = 0
	var clave = ["espanola", "espanola48", "francesa"][tipo.selected]
	catalogo.columnas = [10, 12, 13][tipo.selected]
	for info in datos.barajas[clave]:
		agregar_carta(info, catalogo)
	detalle.text = tr("Todas las cartas · Pulsa para identificar; arrastra y suelta para probar el movimiento")

func cambiar_modo(nuevo: String) -> void:
	pausar()
	modo = nuevo
	var partida = modo == "partida"
	capa_catalogo.visible = not partida
	capa_partida.visible = partida
	tipo.visible = not partida
	boton_play.visible = partida
	boton_atras.visible = partida
	boton_siguiente.visible = partida
	if partida:
		mostrar_paso()
	else:
		detalle.text = tr("Todas las cartas · Pulsa para identificar; arrastra y suelta para probar el movimiento")

func pausar() -> void:
	if temporizador:
		temporizador.stop()
	if boton_play:
		boton_play.text = tr("Reproducir")

func reproducir() -> void:
	if temporizador.is_stopped():
		temporizador.start()
		boton_play.text = tr("Pausar")
	else:
		pausar()

func avanzar(delta: int) -> void:
	paso = clampi(paso + delta, 0, datos.estados.size() - 1)
	mostrar_paso()

func mostrar_paso() -> void:
	var s = datos.estados[paso]
	for zona in zonas:
		zona.clear_cards()
	for info in s.manos[0]:
		agregar_carta(info, zonas[0])
	for jugada in s.mesa:
		agregar_carta(jugada.carta, zonas[1])
	for info in s.manos[1]:
		agregar_carta(info, zonas[2])
	puntos_a.text = tr("Agente A · %d puntos") % s.puntos[0]
	puntos_b.text = tr("Agente B · %d puntos") % s.puntos[1]
	informacion.text = tr("Triunfo: %s\nMazo: %d cartas\nBazas: %d / 20") % [datos.triunfo, s.mazo, s.bazas]
	estado.text = s.mensaje
	detalle.text = tr("Partida calculada por Python · Agentes aleatorios · Reproducción %d / 40") % paso
	boton_atras.disabled = paso == 0
	boton_siguiente.disabled = paso == datos.estados.size() - 1
	boton_play.disabled = boton_siguiente.disabled
	if boton_siguiente.disabled:
		pausar()
