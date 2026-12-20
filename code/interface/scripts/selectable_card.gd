extends Card

var pressed_at: Vector2
var was_pressed: bool = false

func _handle_mouse_pressed() -> void:
	pressed_at = get_global_mouse_position()
	was_pressed = true

func _handle_mouse_released() -> void:
	if not was_pressed:
		return
	was_pressed = false
	if pressed_at.distance_to(get_global_mouse_position()) > 12:
		return
	if card_container:
		var scroll = card_container.get_parent().get_parent()
		if scroll is ScrollContainer and scroll.get("did_drag") == true:
			return
		card_container.on_card_pressed(self)
