extends Control

signal about_to_popup
signal closed
var panel: PanelContainer
var backdrop: ColorRect

func _init() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	z_index = 1000
	add_to_group("table_modal")
	mouse_filter = Control.MOUSE_FILTER_STOP
	backdrop = ColorRect.new()
	backdrop.color = Color(0, 0, 0, 0.3)
	backdrop.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	backdrop.mouse_filter = Control.MOUSE_FILTER_STOP
	backdrop.gui_input.connect(func(event):
		backdrop.accept_event()
		if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and not event.pressed:
			hide())
	add_child(backdrop)
	panel = PanelContainer.new()
	var style = StyleBoxFlat.new()
	style.bg_color = Color("193b31")
	style.set_corner_radius_all(16)
	panel.add_theme_stylebox_override("panel", style)
	panel.mouse_filter = Control.MOUSE_FILTER_STOP
	add_child(panel)
	visibility_changed.connect(func():
		if not visible: closed.emit())
	hide()

func popup(rect: Rect2i = Rect2i()) -> void:
	if rect.size == Vector2i.ZERO:
		rect = Rect2i(24, 100, 672, 1200) if get_node("/root/Locale").mobile_view else Rect2i(28, 128, 620, 700)
	panel.position = rect.position
	panel.size = rect.size
	about_to_popup.emit()
	show()
