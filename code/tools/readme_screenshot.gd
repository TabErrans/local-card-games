extends SceneTree

func _initialize() -> void:
	capture.call_deferred()

func capture() -> void:
	var locale = root.get_node("Locale")
	locale.language = "es"
	TranslationServer.set_locale("es")
	locale.mobile_view = true
	locale.apply_view()
	var scene = load("res://scenes/shithead.tscn").instantiate()
	scene.persist = false
	root.add_child(scene)
	current_scene = scene
	await process_frame
	scene.timer.stop()
	var path = ProjectSettings.globalize_path("res://../games/shithead/fixtures/failed_hidden_reveal.json")
	var fixture = JSON.parse_string(FileAccess.get_file_as_string(path))
	scene.seed = fixture.seed
	scene.moves = fixture.moves.slice(0, 12)
	scene.request_action("state")
	scene.timer.stop()
	await create_timer(0.5).timeout
	await RenderingServer.frame_post_draw
	var destination = ProjectSettings.globalize_path("res://../docs/images")
	DirAccess.make_dir_recursive_absolute(destination)
	root.get_texture().get_image().save_png(destination.path_join("mobile-game.png"))
	quit()
