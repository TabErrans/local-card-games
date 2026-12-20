extends CardContainer
# Adapta el contenedor del framework a un catálogo de cartas.
var columnas: int = 12
var interactiva: bool = true
signal seleccionada(info: Dictionary)

func _update_target_positions() -> void:
	for i in range(_held_cards.size()):
		var destino = global_position + Vector2((i % columnas) * 96, (i / columnas) * 158)
		_held_cards[i].move(destino, 0)

func _update_card_states() -> void:
	for carta in _held_cards:
		carta.can_be_interacted_with = interactiva

func on_card_pressed(carta: Card) -> void:
	seleccionada.emit(carta.card_info)

func get_target_pose_for(carta: Card) -> Dictionary:
	var i = _held_cards.find(carta)
	return {"position": global_position + Vector2((i % columnas) * 96, (i / columnas) * 158), "rotation": 0.0}
