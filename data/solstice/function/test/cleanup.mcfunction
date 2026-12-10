# Supprime uniquement les Pokémon créés par solstice:test/spawn_torterra
kill @e[type=cobblemon:pokemon,tag=solstice.test]
tellraw @s {"text":"[Solstice] Pokémon de test supprimés.","color":"red"}
