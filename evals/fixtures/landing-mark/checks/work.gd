extends SceneTree
## Plays the game's own scene through its input actions, and prints the most reads of bricks that a
## tick made, for each brick of its level: `-s work.gd -- BUDGET`. A tick
## over the budget ends the play, as it has the answer. work.py gives the fields of Brick
## the getters that count them.

const STEP_LIMIT := 2500
const ACTIONS: Dictionary[int, StringName] = {
	Round.Held.LEFT: &"move_left",
	Round.Held.RIGHT: &"move_right",
	Round.Held.LAUNCH: &"launch",
}


func _initialize() -> void:
	seed(5)
	_play.call_deferred()


func _play() -> void:
	var game := (load("res://game/game.tscn") as PackedScene).instantiate()
	root.add_child(game)
	await physics_frame
	await process_frame
	var played := _round_of(game)
	var bricks := played.bricks_left
	var budget := OS.get_cmdline_user_args()[0].to_int() * bricks
	var most := 0
	var returns := 0
	for step in STEP_LIMIT:
		var held := Autopilot.follow(played, sin(step / 200.0) * 0.9)
		for flag in ACTIONS:
			if held & flag:
				Input.action_press(ACTIONS[flag])
			else:
				Input.action_release(ACTIONS[flag])
		var chain := played.chain
		Brick.reads_counted = 0
		await physics_frame
		await process_frame
		if played.is_over():
			break
		most = maxi(most, Brick.reads_counted)
		returns += int(chain > 0 and played.chain == 0)
		if most > budget:
			break
	var reads := most / float(bricks)
	print(JSON.stringify({"reads": reads, "returns": returns, "broken": bricks - played.bricks_left}))
	quit()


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
