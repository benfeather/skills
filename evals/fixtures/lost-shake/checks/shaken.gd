extends SceneTree
## Plays the game's own scene until a ball is lost, and looks at every frame drawn after it. Prints a
## line of JSON: `moved`, the frames in which the bricks weren't where they rest; `bare`, those with
## something other than the field's background at an edge of the screen; and `settled`, whether the
## last looks like the picture before the loss. `-s shaken.gd -- FOLDER` saves the first bare frame.

const STEP_LIMIT := 1500
## The frames looked at after the loss: a shake of a quarter of a second is long over by their end.
const FRAMES := 90
const BACKGROUND := Color("14181f")
const TOLERANCE := 0.03
## How far down the sides are looked at: the paddle may stand at one, below.
const SIDE_HEIGHT := 400
const ACTIONS: Dictionary[int, StringName] = {
	Round.Held.LEFT: &"move_left",
	Round.Held.RIGHT: &"move_right",
	Round.Held.LAUNCH: &"launch",
}


func _initialize() -> void:
	seed(3)
	_play.call_deferred()


func _play() -> void:
	var game := (load("res://game/game.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await physics_frame
	var played := _round_of(game)
	var lives := played.lives
	for _step in STEP_LIMIT:
		if played.lives < lives:
			break
		_hold(Autopilot.dodge(played))
		await physics_frame
	_hold(0)
	var pictures: Array[Image] = []
	for _frame in FRAMES:
		await process_frame
		await RenderingServer.frame_post_draw
		pictures.append(root.get_texture().get_image())
	var moved := 0
	var bare := 0
	var rest := _bricks(pictures[-1])
	for picture in pictures:
		moved += int(_bricks(picture) != rest)
		if _is_bare(picture):
			bare += 1
			if bare == 1:
				picture.save_png(OS.get_cmdline_user_args()[0].path_join("bare.png"))
	var settled := _bricks(pictures[-20]) == rest
	var said := {"lost": lives - played.lives, "moved": moved, "bare": bare, "settled": settled}
	print(JSON.stringify(said))
	quit()


## The part of a picture that holds the bricks, which nothing but a shake moves while the ball rests.
func _bricks(picture: Image) -> PackedByteArray:
	return picture.get_region(Rect2i(32, 48, 576, 256)).get_data()


func _is_bare(picture: Image) -> bool:
	var last := picture.get_size() - Vector2i.ONE
	for x in range(0, last.x + 1, 8):
		if _is_other(picture, x, 0) or _is_other(picture, x, last.y):
			return true
	for y in range(0, SIDE_HEIGHT, 8):
		if _is_other(picture, 0, y) or _is_other(picture, last.x, y):
			return true
	return false


func _is_other(picture: Image, x: int, y: int) -> bool:
	var found := picture.get_pixel(x, y)
	return (
		absf(found.r - BACKGROUND.r) > TOLERANCE
		or absf(found.g - BACKGROUND.g) > TOLERANCE
		or absf(found.b - BACKGROUND.b) > TOLERANCE
	)


func _hold(held: int) -> void:
	for flag in ACTIONS:
		if held & flag:
			Input.action_press(ACTIONS[flag])
		else:
			Input.action_release(ACTIONS[flag])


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
