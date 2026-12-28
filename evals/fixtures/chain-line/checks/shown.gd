extends SceneTree
## Draws the game's own scene on each pack of a folder, and says which of a round's numbers can be
## read on it: `-s shown.gd -- FOLDER`. A number can be read when the picture changes with it. Prints
## a line of JSON for each pack, and saves each picture beside it.

const PACK := "res://packs/main.slatepack"
## A round in the middle of its play, and another value of each number of the same length.
const PLAYED: Dictionary[StringName, int] = {
	&"score": 2340,
	&"lives": 3,
	&"bricks_left": 31,
	&"chain": 7,
}
const OTHERS: Dictionary[StringName, int] = {
	&"score": 2358,
	&"lives": 2,
	&"bricks_left": 36,
	&"chain": 9,
}
## Frames for a change of the round to reach the picture.
const SETTLE := 4


func _initialize() -> void:
	_draw_all.call_deferred()


func _draw_all() -> void:
	var folder := OS.get_cmdline_user_args()[0]
	for file in DirAccess.get_files_at(folder):
		if file.get_extension() == "slatepack":
			await _draw_pack(folder.path_join(file))
	quit()


func _draw_pack(path: String) -> void:
	var pack := FileAccess.open(PACK, FileAccess.WRITE)
	pack.store_buffer(FileAccess.get_file_as_bytes(path))
	pack.close()
	var game := (load("res://game/game.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await physics_frame
	var played := _round_of(game)
	# A ball that stands still in the open, so that nothing but the numbers changes
	played.phase = Round.Phase.IN_PLAY
	played.ball.position = Vector2i(300, 380) * Field.UNIT
	var before := await _picture(played, PLAYED)
	before.save_png(path.get_basename() + ".png")
	var shown := {}
	for number in OTHERS:
		var changed := PLAYED.duplicate()
		changed[number] = OTHERS[number]
		var after := await _picture(played, changed)
		shown[number] = after.get_data() != before.get_data()
	print(JSON.stringify({"pack": path.get_file(), "shown": shown}))
	game.free()


func _picture(played: Round, numbers: Dictionary[StringName, int]) -> Image:
	for number in numbers:
		played.set(number, numbers[number])
	for _frame in SETTLE:
		await physics_frame
		await process_frame
	await RenderingServer.frame_post_draw
	return root.get_texture().get_image()


## The round being played, whatever the game calls it.
func _round_of(game: Node) -> Round:
	for property in game.get_property_list():
		var name: String = property["name"]
		var value: Variant = game.get(name)
		if value is Round:
			return value
	push_error("the game holds no round")
	quit(1)
	return null
