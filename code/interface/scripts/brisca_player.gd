extends "res://scripts/catalog.gd"

var seed: int = 0
var moves: Array = []
var live: Dictionary = {}
var busy: bool = false
var waiting_for_network: Timer
var new_game_button: Button
var rules: Label

func _ready() -> void:
	super._ready()
	button(tr("Play against the model"), Vector2(940, 45), enter_game)
	button("Shithead", Vector2(720, 45), func(): get_tree().change_scene_to_file("res://scenes/shithead.tscn"))
	new_game_button = button(tr("New game"), Vector2(1030, 100), new_game)
	new_game_button.hide()
	rules = text(game_layer, tr("Ace: 11 · Three: 10 · King: 4 · Knight: 3 · Jack: 2 · Others: 0"), Vector2(32, 862), 16)
	rules.hide()
	waiting_for_network = Timer.new()
	waiting_for_network.one_shot = true
	waiting_for_network.wait_time = 1.3
	waiting_for_network.timeout.connect(func(): request_action("agent"))
	add_child(waiting_for_network)
	zones[2].selected_card.connect(func(info):
		if mode == "human" and not busy and not live.get("finished", true) and live.turn == 0:
			busy = true
			play_card.call_deferred(info))

	if "--play" in OS.get_cmdline_user_args():
		enter_game.call_deferred()

func play_card(info: Dictionary) -> void:
	request_action("play", info)

func change_mode(new_mode: String) -> void:
	if waiting_for_network:
		waiting_for_network.stop()
	if new_game_button:
		new_game_button.hide()
	if rules:
		rules.hide()
	if zones.size() > 2:
		zones[2].interactive = false
	super.change_mode(new_mode)

func enter_game() -> void:
	if live.is_empty():
		new_game()
	else:
		render_live()

func new_game() -> void:
	pause()
	if waiting_for_network:
		waiting_for_network.stop()
	seed = randi()
	moves = []
	request_action("state")

func request_action(action: String, card: Dictionary = {}) -> void:
	busy = true
	var request = {"seed": seed, "moves": moves, "action": action, "card": card}
	var response = Locale.local_request("brisca", request)
	busy = false
	if response.has("error"):
		push_error("Local engine: " + str(response))
		detail.text = tr("Could not run the local engine. Check Python, NumPy and the model.")
		return
	live = response
	moves = live.moves
	render_live()

func render_live() -> void:
	pause()
	mode = "human"
	catalog_layer.hide()
	game_layer.show()
	kind.hide()
	back_button.hide()
	play_button.hide()
	next_button.hide()
	new_game_button.show()
	rules.show()
	Card.hovering_card_count = 0
	Card.holding_card_count = 0
	for zone in zones:
		zone.clear_cards()
	zones[2].interactive = not live.finished and live.turn == 0
	for i in range(live.opponent_cards):
		add_card({"name": tr("Face-down card"), "suit": "opponent", "image": "res://assets/spanish/card_back.svg"}, zones[0])
	for move in live.table:
		add_card(move.card, zones[1])
	for card in live.hand:
		add_card(card, zones[2])
	points_a.text = tr("Neural player · %d points") % live.points[1]
	points_b.text = tr("You · %d points") % live.points[0]
	information.text = tr("Trump: %s\nDraw pile: %d · Tricks: %d/20") % [Locale.text(live.trump), live.stock, live.tricks]
	state.text = Locale.text(live.message)
	detail.text = tr("Game over") if live.finished else tr("Your turn: click a card below") if live.turn == 0 else tr("Local neural player's turn…")
	if not live.finished and live.turn == 1:
		waiting_for_network.start()
