extends Node2D

# Only public faces and backs are animated. The engine has already dealt.
signal completed
const START := 1.15
const INTERVAL := 0.095
const FLIGHT := 0.28
const ROUND_TIME := 0.88
const STOCK_START := START + 3 * ROUND_TIME
const DURATION := STOCK_START + 0.48
var elapsed := 0.0
var back: Texture2D
var card_size: Vector2
var stock: Control
var remaining: int
var destinations: Array[Control] = []
var faces: Array[Texture2D] = []
var landed := 0

func _init(table) -> void:
	back = table.texture(table.CARD_BACK)
	card_size = table.manager.card_size
	stock = table.stock_view.get_child(0)
	remaining = int(table.live.stock)
	z_index = 100
	for row in ["face_down", "face_up", "hand"]:
		for slot in range(3):
			for zone in [row, "opponent_" + row]:
				var card = table.zones[zone]._held_cards[slot]
				card.hide()
				destinations.append(card)
				faces.append(table.texture(card.card_info.image))

func departure(i: int) -> float:
	return START + floori(i / 6.0) * ROUND_TIME + (i % 6) * INTERVAL

func _process(delta: float) -> void:
	elapsed += delta
	while landed < destinations.size() and elapsed >= departure(landed) + FLIGHT:
		destinations[landed].show()
		landed += 1
	if elapsed >= DURATION:
		completed.emit()
	else:
		queue_redraw()

func paint_card(center: Vector2, angle: float, scale_by: Vector2, image: Texture2D) -> void:
	var rect := Rect2(-card_size * 0.5, card_size)
	draw_set_transform(center, angle, scale_by)
	draw_rect(Rect2(rect.position + Vector2(1, 3), card_size), Color(0, 0, 0, 0.15))
	draw_rect(rect, Color("f5f2e7"))
	draw_texture_rect(image, rect.grow(-2), false)

func _draw() -> void:
	var split := smoothstep(0.13, 0.40, elapsed)
	var square := smoothstep(0.93, START, elapsed)
	var slide := smoothstep(STOCK_START, DURATION, elapsed)
	var target := to_local(stock.get_global_rect().get_center())
	var center := target * slide + Vector2.UP * sin(PI * slide) * 32.0
	var fit := minf(stock.size.x / card_size.x, stock.size.y / card_size.y)
	var depth := card_size.y * 0.0028
	var count := remaining + destinations.size()
	var sent := 0
	while sent < destinations.size() and elapsed >= departure(sent):
		sent += 1
	for i in range(count - sent):
		var side := -1.0 if i % 2 == 0 else 1.0
		var level := float(i) / (count - 1)
		var drop := smoothstep(0.40, 0.58, elapsed - level * 0.38)
		var gap := split * (1.0 - drop) + 0.10 * drop * (1.0 - square)
		var lift := sin(PI * drop)
		var offset := Vector2(side * gap * card_size.x * 0.95,
				(count * 0.5 - i) * depth * (1.0 - slide) - lift * card_size.y * 0.16)
		paint_card(center + offset, side * gap * 0.16, Vector2.ONE * (lerpf(1.0, fit, slide) + lift * 0.05), back)
	for i in range(landed, sent):
		var t := clampf((elapsed - departure(i)) / FLIGHT, 0.0, 1.0)
		var end := to_local(destinations[i].get_global_rect().get_center())
		var start := Vector2.UP * (count * 0.5 - i) * depth
		var arc := sin(PI * t)
		var pos := start.lerp(end, 1.0 - (1.0 - t) * (1.0 - t)) + Vector2.UP * arc * 24.0
		var flip := 0.0 if faces[i] == back else smoothstep(0.23, 0.88, t)
		var stretch := Vector2(maxf(0.02, absf(cos(PI * flip))), 1.0) * (1.0 + arc * 0.08)
		paint_card(pos, signf(end.x) * arc * 0.15, stretch, back if flip < 0.5 else faces[i])
