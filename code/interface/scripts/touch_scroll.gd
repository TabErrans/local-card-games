extends ScrollContainer

# Delay activation until release so dragging over an OptionButton never opens it.
var pointer := -2
var start: Vector2
var initial_scroll: int
var dragging := false
var target: BaseButton

func _ready() -> void:
	horizontal_scroll_mode = SCROLL_MODE_DISABLED
	visibility_changed.connect(reset)

func reset() -> void:
	pointer = -2
	target = null
	dragging = false

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		reset()

func button_at(point: Vector2) -> BaseButton:
	for child in get_child(0).get_children():
		if child is BaseButton and child.visible and child.get_global_rect().has_point(point):
			return child
	return null

func _input(event: InputEvent) -> void:
	if not is_visible_in_tree():
		return
	var mouse: bool = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT
	var touch := event is InputEventScreenTouch
	if not (mouse or touch or event is InputEventMouseMotion or event is InputEventScreenDrag):
		return
	var id: int = event.index if touch or event is InputEventScreenDrag else -1
	if (mouse or touch) and event.pressed:
		if not get_global_rect().has_point(event.position) or get_v_scroll_bar().get_global_rect().has_point(event.position):
			return
		if pointer == -2:
			pointer = id
			start = event.position
			initial_scroll = scroll_vertical
			target = button_at(start)
		get_viewport().set_input_as_handled()
		return
	if pointer == -2 or pointer != id:
		return
	get_viewport().set_input_as_handled()
	var movement: Vector2 = event.position - start
	if movement.length() > 12:
		dragging = true
	if dragging:
		scroll_vertical = initial_scroll - roundi(movement.y)
	if mouse or touch:
		var button = target
		var tap: bool = not dragging and not event.canceled and is_instance_valid(button) and not button.disabled and button.get_global_rect().has_point(event.position)
		reset()
		if tap:
			if button is OptionButton:
				button.show_popup()
			else:
				if button.toggle_mode:
					button.button_pressed = not button.button_pressed
				button.pressed.emit()
