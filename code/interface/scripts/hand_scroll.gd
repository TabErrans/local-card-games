extends ScrollContainer

signal swipe_started(point: Vector2)
signal swipe_moved(offset: Vector2)
signal swipe_ended(commit: bool)

var tracking := false
var did_drag := false
var origin: Vector2
var initial_scroll: int
var pointer := -1
var swiping := false
var can_scroll := false
var has_card := false
var swapping := false

func cancel_gesture() -> void:
	if not tracking:
		return
	tracking = false
	swipe_ended.emit(false)

func _notification(what: int) -> void:
	if what == NOTIFICATION_APPLICATION_FOCUS_OUT:
		cancel_gesture()

func _input(event: InputEvent) -> void:
	var mouse: bool = event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT
	var touch := event is InputEventScreenTouch
	if not (mouse or touch or event is InputEventMouseMotion or event is InputEventScreenDrag):
		return
	# A touch can also generate a mouse event. Follow only the original pointer.
	if event.device == InputEvent.DEVICE_ID_EMULATION:
		return
	for modal in get_tree().get_nodes_in_group("table_modal"):
		if modal.visible:
			cancel_gesture()
			return
	var current: int = event.index if touch or event is InputEventScreenDrag else -1
	if (mouse or touch) and event.pressed:
		if tracking or not is_visible_in_tree():
			return
		origin = event.position
		did_drag = false
		swiping = false
		has_card = false
		swapping = false
		can_scroll = get_global_rect().has_point(origin)
		swipe_started.emit(origin)
		tracking = can_scroll or has_card
		initial_scroll = scroll_horizontal
		pointer = current
		return
	if not tracking or pointer != current:
		return
	var offset: Vector2 = event.position - origin
	if not did_drag and offset.length() > 12:
		did_drag = true
		var horizontal_scroll := can_scroll and get_h_scroll_bar().visible and absf(offset.x) > absf(offset.y)
		swiping = has_card and not horizontal_scroll and (swapping or -offset.y > absf(offset.x))
	if swiping:
		swipe_moved.emit(offset)
	elif did_drag and can_scroll:
		scroll_horizontal = initial_scroll - int(offset.x)
	if did_drag:
		get_viewport().set_input_as_handled()
	if mouse or touch:
		tracking = false
		swipe_ended.emit(swiping and not event.canceled)
