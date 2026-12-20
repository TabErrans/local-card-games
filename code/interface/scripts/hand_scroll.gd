extends ScrollContainer

var tracking: bool = false
var did_drag: bool = false
var origin: Vector2
var initial_scroll: int

func _input(event: InputEvent) -> void:
	for modal in get_tree().get_nodes_in_group("table_modal"):
		if modal.visible:
			tracking = false
			return
	if not is_visible_in_tree():
		return
	var press = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT
	var touch = event is InputEventScreenTouch
	if press or touch:
		var point: Vector2 = event.position
		if event.pressed:
			if not tracking and get_global_rect().has_point(point):
				tracking = true
				did_drag = false
				origin = point
				initial_scroll = scroll_horizontal
		elif tracking:
			tracking = false
			if did_drag:
				get_viewport().set_input_as_handled()
	elif tracking and (event is InputEventMouseMotion or event is InputEventScreenDrag):
		var distance: float = event.position.x - origin.x
		if absf(distance) > 12:
			did_drag = true
		if did_drag:
			scroll_horizontal = initial_scroll - int(distance)
			get_viewport().set_input_as_handled()
