extends "res://scripts/catalog.gd"

var semilla: int = 0
var movimientos: Array = []
var vivo: Dictionary = {}
var ocupado: bool = false
var espera_red: Timer
var nueva: Button
var reglas: Label

func _ready() -> void:
	super._ready()
	boton(tr("Jugar contra la red"), Vector2(940, 45), entrar)
	boton("Shithead", Vector2(720, 45), func(): get_tree().change_scene_to_file("res://scenes/shithead.tscn"))
	nueva = boton(tr("Nueva partida"), Vector2(1030, 100), nueva_partida)
	nueva.hide()
	reglas = texto(capa_partida, tr("As: 11 · Tres: 10 · Rey: 4 · Caballo: 3 · Sota: 2 · Resto: 0"), Vector2(32, 862), 16)
	reglas.hide()
	espera_red = Timer.new()
	espera_red.one_shot = true
	espera_red.wait_time = 1.3
	espera_red.timeout.connect(func(): solicitar("agente"))
	add_child(espera_red)
	zonas[2].seleccionada.connect(func(info):
		if modo == "humano" and not ocupado and not vivo.get("terminada", true) and vivo.turno == 0:
			ocupado = true
			jugar_carta.call_deferred(info))

	if "--jugar" in OS.get_cmdline_user_args():
		entrar.call_deferred()

func jugar_carta(info: Dictionary) -> void:
	solicitar("jugar", info)

func cambiar_modo(nuevo: String) -> void:
	if espera_red:
		espera_red.stop()
	if nueva:
		nueva.hide()
	if reglas:
		reglas.hide()
	if zonas.size() > 2:
		zonas[2].interactiva = false
	super.cambiar_modo(nuevo)

func entrar() -> void:
	if vivo.is_empty():
		nueva_partida()
	else:
		mostrar_vivo()

func nueva_partida() -> void:
	pausar()
	if espera_red:
		espera_red.stop()
	semilla = randi()
	movimientos = []
	solicitar("estado")

func solicitar(accion: String, carta: Dictionary = {}) -> void:
	ocupado = true
	var peticion = {"semilla": semilla, "movimientos": movimientos, "accion": accion, "carta": carta}
	var respuesta = Locale.local_request("brisca", peticion)
	ocupado = false
	if respuesta.has("error"):
		push_error("Motor local: " + str(respuesta))
		detalle.text = tr("No se pudo ejecutar el motor local. Comprueba Python, NumPy y el modelo.")
		return
	vivo = respuesta
	movimientos = vivo.movimientos
	mostrar_vivo()

func mostrar_vivo() -> void:
	pausar()
	modo = "humano"
	capa_catalogo.hide()
	capa_partida.show()
	tipo.hide()
	boton_atras.hide()
	boton_play.hide()
	boton_siguiente.hide()
	nueva.show()
	reglas.show()
	Card.hovering_card_count = 0
	Card.holding_card_count = 0
	for zona in zonas:
		zona.clear_cards()
	zonas[2].interactiva = not vivo.terminada and vivo.turno == 0
	for i in range(vivo.cartas_rival):
		agregar_carta({"nombre": tr("Carta oculta"), "palo": "rival", "imagen": "res://assets/spanish/card_back.svg"}, zonas[0])
	for jugada in vivo.mesa:
		agregar_carta(jugada.carta, zonas[1])
	for carta in vivo.mano:
		agregar_carta(carta, zonas[2])
	puntos_a.text = tr("Red neuronal · %d puntos") % vivo.puntos[1]
	puntos_b.text = tr("Tú · %d puntos") % vivo.puntos[0]
	informacion.text = tr("Triunfo: %s\nMazo: %d · Bazas: %d/20") % [Locale.text(vivo.triunfo), vivo.mazo, vivo.bazas]
	estado.text = Locale.text(vivo.mensaje)
	detalle.text = tr("Partida terminada") if vivo.terminada else tr("Tu turno: pulsa una carta de abajo") if vivo.turno == 0 else tr("Turno de la red neuronal local…")
	if not vivo.terminada and vivo.turno == 1:
		espera_red.start()
