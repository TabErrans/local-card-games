extends CardContainer
# Adapt the framework container to a card catalog.
var columns: int = 12
var interactive: bool = true
signal selected_card(info: Dictionary)

func _update_target_positions() -> void:
	for i in range(_held_cards.size()):
		var destination = global_position + Vector2((i % columns) * 96, (i / columns) * 158)
		_held_cards[i].move(destination, 0)

func _update_card_states() -> void:
	for card in _held_cards:
		card.can_be_interacted_with = interactive

func on_card_pressed(card: Card) -> void:
	selected_card.emit(card.card_info)

func get_target_pose_for(card: Card) -> Dictionary:
	var i = _held_cards.find(card)
	return {"position": global_position + Vector2((i % columns) * 96, (i / columns) * 158), "rotation": 0.0}
