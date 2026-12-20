extends "res://scripts/card_zone.gd"

var available_width: float = 840.0
var card_width: float = 78.0
var same_rank_step: float = 28.0
var group_gap: float = 16.0

func positions() -> Array[Vector2]:
	var result: Array[Vector2] = []
	var x = 0.0
	for i in range(_held_cards.size()):
		if i > 0:
			var same = int(_held_cards[i].card_info.valor) == int(_held_cards[i - 1].card_info.valor)
			x += same_rank_step if same else card_width * 0.68
		result.append(Vector2(x, 12))
	return result

func content_width() -> float:
	var slots = positions()
	return available_width if slots.is_empty() else maxf(available_width, slots[-1].x + card_width + 12)

func content_height() -> float:
	return maxf(150.0, paso.y + 24)

func _update_target_positions() -> void:
	var slots = positions()
	for i in range(_held_cards.size()):
		var card = _held_cards[i]
		if card.move_tween and card.move_tween.is_valid():
			card.move_tween.kill()
		card.is_moving_to_destination = false
		card.change_state(card.DraggableState.IDLE)
		card.global_position = global_position + slots[i]
		card.original_destination = card.global_position
		card.original_position = card.position
		card.original_rotation = 0.0

func get_target_pose_for(card: Card) -> Dictionary:
	var i = _held_cards.find(card)
	var slots = positions()
	return {"position": global_position + (slots[i] if i >= 0 else Vector2.ZERO), "rotation": 0.0}
