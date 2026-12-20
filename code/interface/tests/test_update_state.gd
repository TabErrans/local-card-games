extends SceneTree

func _initialize() -> void:
	assert(DisplayServer.get_name() == "headless")
	assert(ProjectSettings.get_setting("application/config/name").begins_with("LocalCards-CI-"))
	var args = OS.get_cmdline_user_args()
	assert(args.size() == 2)
	for name in ["interface.cfg", "shithead_actual.json"]:
		var expected = FileAccess.get_file_as_string(args[1].path_join(name))
		var target = "user://" + name
		if args[0] == "write":
			var file = FileAccess.open(target, FileAccess.WRITE)
			assert(file != null)
			file.store_string(expected)
			file.close()
		else:
			assert(FileAccess.get_file_as_string(target) == expected, name + " changed during update")
	print("OK: user language, portrait preference and saved game ", args[0])
	quit()
