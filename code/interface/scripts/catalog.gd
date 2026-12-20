extends Control

const Grid = preload("res://scripts/card_grid.gd")
var data: Dictionary
var manager: CardManager
var catalog: CardContainer
var zones: Array[CardContainer] = []
var kind: OptionButton
var state: Label
var detail: Label
var points_a: Label
var points_b: Label
var information: Label
var play_button: Button
var back_button: Button
var next_button: Button
var catalog_layer: Control
var game_layer: Control
var timer: Timer
var step: int = 0
var mode: String = "catalog"
var textures: Dictionary = {}

func text(container: Node, content: String, pos: Vector2, font_size: int = 18) -> Label:
	var label = Label.new()
	label.text = content
	label.position = pos
	label.add_theme_font_size_override("font_size", font_size)
	container.add_child(label)
	return label

func button(content: String, pos: Vector2, action: Callable) -> Button:
	var b = Button.new()
	b.text = content
	b.position = pos
	b.custom_minimum_size = Vector2(150, 42)
	b.pressed.connect(action)
	manager.add_child(b)
	return b

func _ready() -> void:
	Locale.apply_view(true)
	data = Locale.decode_json(FileAccess.get_file_as_string("res://data/brisca_replay.json"))
	manager = CardManager.new()
	manager.card_size = Vector2(86, 133)
	manager.card_factory_scene = preload("res://scenes/card_factory.tscn")
	add_child(manager)
	text(manager, tr("DECKS / LOCAL TABLE"), Vector2(32, 18), 14)
	text(manager, tr("Cards on the table"), Vector2(32, 45), 30)
	button(tr("View decks"), Vector2(32, 100), func(): change_mode("catalog"))
	button(tr("Brisca game"), Vector2(198, 100), func(): change_mode("game"))
	kind = OptionButton.new()
	kind.position = Vector2(390, 100)
	kind.size = Vector2(260, 42)
	for name in [tr("Spanish · 40 cards"), tr("Spanish · 48 cards"), tr("French · 52 cards")]:
		kind.add_item(name)
	kind.item_selected.connect(func(_i): show_deck())
	manager.add_child(kind)
	detail = text(manager, "", Vector2(32, 152), 17)
	catalog_layer = Control.new()
	manager.add_child(catalog_layer)
	catalog = create_zone(catalog_layer, Vector2(32, 202), 10, true)
	catalog.selected_card.connect(func(info): detail.text = tr("%s of %s · Each game defines its points") % [info.name, info.suit])
	game_layer = Control.new()
	manager.add_child(game_layer)
	points_a = text(game_layer, "", Vector2(32, 212), 24)
	points_b = text(game_layer, "", Vector2(32, 654), 24)
	information = text(game_layer, "", Vector2(32, 442), 18)
	zones.append(create_zone(game_layer, Vector2(460, 208), 3, false))
	zones.append(create_zone(game_layer, Vector2(510, 420), 2, false))
	zones.append(create_zone(game_layer, Vector2(460, 650), 3, false))
	state = text(game_layer, "", Vector2(32, 810), 18)
	state.size.x = 1200
	state.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	back_button = button(tr("Previous"), Vector2(690, 100), func(): pause(); advance(-1))
	play_button = button(tr("Play"), Vector2(860, 100), replay)
	next_button = button(tr("Next"), Vector2(1030, 100), func(): pause(); advance(1))
	timer = Timer.new()
	timer.wait_time = 1.3
	timer.timeout.connect(func(): advance(1))
	add_child(timer)
	show_deck()
	change_mode("catalog")

func create_zone(parent: Node, pos: Vector2, columns: int, interactive: bool) -> CardContainer:
	var zone = Grid.new()
	zone.position = pos
	zone.columns = columns
	zone.interactive = interactive
	zone.enable_drop_zone = false
	parent.add_child(zone)
	return zone

func texture(path: String) -> Texture2D:
	if not textures.has(path):
		textures[path] = load(path)
	return textures[path]

func add_card(info: Dictionary, zone: CardContainer) -> Card:
	# Reuse Card and its animations/dragging from the reviewed framework.
	var card = Card.new()
	for name in ["FrontFace", "BackFace"]:
		var face = Control.new()
		face.name = name
		face.mouse_filter = Control.MOUSE_FILTER_IGNORE
		var image = TextureRect.new()
		image.name = "TextureRect"
		image.mouse_filter = Control.MOUSE_FILTER_IGNORE
		image.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		image.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		face.add_child(image)
		card.add_child(face)
	card.card_size = manager.card_size
	card.size = manager.card_size
	card.card_info = info
	card.card_name = tr("%s of %s") % [info.name, info.suit]
	card.tooltip_text = card.card_name
	zone.cards_node.add_child(card)
	card.set_faces(texture(info.image), texture("res://assets/spanish/card_back.svg"))
	zone.add_card(card)
	return card

func show_deck() -> void:
	catalog.clear_cards()
	Card.hovering_card_count = 0
	Card.holding_card_count = 0
	var key = ["spanish", "spanish48", "french"][kind.selected]
	catalog.columns = [10, 12, 13][kind.selected]
	for info in data.decks[key]:
		add_card(info, catalog)
	detail.text = tr("All cards · Click to identify; drag and drop to try moving them")

func change_mode(new_mode: String) -> void:
	pause()
	mode = new_mode
	var game = mode == "game"
	catalog_layer.visible = not game
	game_layer.visible = game
	kind.visible = not game
	play_button.visible = game
	back_button.visible = game
	next_button.visible = game
	if game:
		show_step()
	else:
		detail.text = tr("All cards · Click to identify; drag and drop to try moving them")

func pause() -> void:
	if timer:
		timer.stop()
	if play_button:
		play_button.text = tr("Play")

func replay() -> void:
	if timer.is_stopped():
		timer.start()
		play_button.text = tr("Pause")
	else:
		pause()

func advance(delta: int) -> void:
	step = clampi(step + delta, 0, data.states.size() - 1)
	show_step()

func show_step() -> void:
	var s = data.states[step]
	for zone in zones:
		zone.clear_cards()
	for info in s.hands[0]:
		add_card(info, zones[0])
	for move in s.table:
		add_card(move.card, zones[1])
	for info in s.hands[1]:
		add_card(info, zones[2])
	points_a.text = tr("Agent A · %d points") % s.points[0]
	points_b.text = tr("Agent B · %d points") % s.points[1]
	information.text = tr("Trump: %s\nDraw pile: %d cards\nTricks: %d / 20") % [data.trump, s.stock, s.tricks]
	state.text = s.message
	detail.text = tr("Game calculated by Python · Random agents · Replay %d / 40") % step
	back_button.disabled = step == 0
	next_button.disabled = step == data.states.size() - 1
	play_button.disabled = next_button.disabled
	if next_button.disabled:
		pause()
