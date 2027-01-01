extends Node2D
## Walks to the right, and hits what it meets.

@export var stats: EnemyStats

@onready var health: int = stats.max_health


func _process(delta: float) -> void:
	position.x += stats.speed * delta


func take_damage(amount: int) -> void:
	health = maxi(health - amount, 0)


## The damage one blow does.
func blow() -> int:
	return stats.damage
