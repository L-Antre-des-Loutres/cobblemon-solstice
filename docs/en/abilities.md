# Cobblemon Solstice abilities

<!-- English version of docs/talents.md, published on the wiki: keep both in step. -->

| Ability | Identifier | Pokémon |
|---|---|---|
| [Polar Night](#polar-night) | `polarnight` | Solstice Torterra |
| [Summer Sun](#summer-sun) | `summersun` | Solstice Primarina |
| [Cracked Plumes](#cracked-plumes) | `crackedplumes` | Solstice Archeops |
| [Deep Roots](#deep-roots) | `deeproots` | Solstice Carracosta |
| [Simoom](#simoom) | `simoom` | Solstice Emboar |
| [Hibernation](#hibernation) | `hibernation` | Solstice Slaking |

## Polar Night

> Brings snow that lasts as long as the Pokémon is in battle. Weakens Fire-type moves.

Signature ability of **Solstice Torterra** (Grass/Ice), in place of Overgrow. Solstice Turtwig and Grotle
keep Overgrow, which becomes Polar Night when they evolve into Torterra. The Hidden Ability is still
Shell Armor.

### Effects

| When | Effect |
|---|---|
| On entering battle | Snow starts falling and replaces sun, rain or a sandstorm. |
| While it is on the field | The snow never stops, and no ordinary weather can replace it. |
| While it is snowing | Fire-type moves used by **any** Pokémon lose 50% of their power. Without snow, Fire goes back to its normal power. |
| When it switches out or faints | Everything stops, including the snow. |

The snow also gives its usual bonus: +50% Defense for Ice types, and therefore for Torterra.

### Special cases

- **Extreme weather** (Desolate Land, Primordial Sea, Delta Stream): it replaces the snow, and Fire is no
  longer weakened. When it ends, the sky stays clear: the snow, and the weakening of Fire, only come back
  the next time a Pokémon with Polar Night enters battle.
- **Cloud Nine and Air Lock**: they cancel the Defense bonus from the snow, but Fire is still weakened.
- **Two Polar Nights in play**: Fire stays at 50%, and the snow keeps falling if only one of them leaves.
- **Mold Breaker** does not ignore Polar Night.
- **Against [Summer Sun](#summer-sun)**: the last ability to activate sets its weather. If both Pokémon
  enter together, that is the slower one's. When the sun replaces the snow, Fire is no longer weakened by
  Polar Night.
- **Icy Rock** does nothing with this ability, since the snow is already permanent.

### Battle messages

- On entering battle: "Polar night falls over the battle!"

## Summer Sun

> Brings harsh sunlight that lasts as long as the Pokémon is in battle. The sunlight gradually heals it and
> doesn't weaken its Water-type moves. Weakens Grass-type moves.

Signature ability of **Solstice Primarina** (Water/Rock), in place of Torrent. It is the summer counterpart
of Polar Night, and it covers Solstice Primarina's double weakness to Grass. Solstice Popplio and Brionne
keep Torrent, which becomes Summer Sun when they evolve into Primarina. The Hidden Ability is Solid Rock
for the whole family.

### Effects

| When | Effect |
|---|---|
| On entering battle | The sun comes out and replaces rain, snow or a sandstorm. |
| While it is on the field | The sunlight never stops, and no ordinary weather can replace it. |
| While the sun is shining | Grass-type moves used by **any** Pokémon lose 50% of their power. Without sun, Grass goes back to its normal power. |
| While the sun is shining | The **holder's** Water-type moves keep their normal power instead of losing 50%. |
| At the end of each turn in the sun | The **holder** recovers 1/16 of its max HP, like Rain Dish in the rain. Its corals live on light. |
| When it switches out or faints | Everything stops, including the sunlight. |

The sun keeps its usual effects for everyone: +50% to Fire-type moves, no freezing, Solar Beam without
charging. Solar Beam is still fast, then, but it also loses 50%.

### Special cases

- **Against [Polar Night](#polar-night)**: the last ability to activate sets its weather. If both Pokémon
  enter together, that is the slower one's. When its holder leaves, the other one's weather does not come
  back. In the snow, Grass is no longer weakened by Summer Sun.
- **Extreme weather**: it replaces the sun, which only comes back the next time the holder enters battle.
  Desolate Land is a sun too: Grass is still weakened and the healing goes on. Under Primordial Sea or Delta
  Stream, then under a clear sky, Grass gets its power back and the holder is no longer healed.
- **Cloud Nine and Air Lock**: they cancel the effects of the sun, including the healing. Water-type moves
  stay normal and Grass is still weakened, because the sun keeps shining.
- **Utility Umbrella**: its holder is not healed.
- **Two Summer Suns in play**: Grass stays at 50%, and the sun keeps shining if only one of them leaves.
- **Mold Breaker** does not ignore Summer Sun.
- **Hydro Steam** is already boosted by the sun: the ability adds nothing to it.
- **Heat Rock** does nothing with this ability, since the sun is already permanent.

### Battle messages

- On entering battle: "The summer sun blazes over the battle!"

## Cracked Plumes

> The Pokémon's icy plumes crack with each attack, costing it HP.

Signature ability and **only ability** of **Solstice Archeops** (Rock/Ice), which has no Hidden Ability. It is
a drawback, like the Defeatist it replaces: it makes up for its very high Attack and Speed. Instead of
getting weaker when hurt, Archeops wears itself out with every hit. Solstice Archen keeps Defeatist, which
becomes Cracked Plumes when it evolves.

### Effects

| When | Effect |
|---|---|
| After a move that dealt damage | It loses 1/8 of its max HP: it only lasts for 8 successful attacks. |

The ability does not power up its moves: it is purely a drawback.

### Special cases

- **Only one loss per move**, even if the move hits several times (Icicle Spear, Dual Chop…) or hits several
  targets.
- **No loss** with a status move, or if the move misses, is blocked (Protect…) or deals no damage. If it
  knocks the target out, Archeops still loses its HP.
- **With Life Orb**, both losses add up: 1/8 + 1/10 of its HP with each attack, for +30% damage.
- **Healing** (Leftovers, Roost…) makes up for the lost HP as usual.
- **Mold Breaker** does not ignore Cracked Plumes.
- **A failed Glacial Dive**: only the crash (half its HP) applies, not the Cracked Plumes loss.

### Battle messages

- After each attack: "…'s icy plumes cracked!"

## Deep Roots

> When the Pokémon lays its roots, its Attack and Defense stats rise. Its roots also restore more HP.

Signature ability of **Solstice Carracosta** (Rock/Grass). Solstice Tirtouga has Sturdy, which
becomes Deep Roots when it evolves. Carracosta's Hidden Ability is Sturdy.

### Effects

| When | Effect |
|---|---|
| When it takes root | +1 stage in Attack and +1 stage in Defense (×1.5 each), like a physical Calm Mind. |
| If it is already rooted | No further boost. |
| At the end of each turn, while it is rooted | Its roots heal it 50% more: about 9% of its max HP instead of 6%. |

It takes root with [Summer Bloom](moves.md#summer-bloom) or with the move Ingrain. In return, it can no longer
switch out, except with Flip Turn.

### Special cases

- **The first hit of Summer Bloom** is not boosted: the roots grow after the damage.
- **These are real stat stages**: they show in battle, add to those of Curse or Iron Defense, and Haze removes them.
  They do not come back while the roots stay in place.
- **Flip Turn** switches it out despite its roots. It then loses its roots and its stages, but gets the boost again
  if it takes root after coming back.
- **Special Defense** is not boosted.
- **Unaware** ignores these stages, like any others. **Mold Breaker** does not ignore them.
- **Rapid Spin** does not remove the user's roots.

### Battle messages

- When the roots grow: "… grows stronger thanks to its Deep Roots ability!", then the rise of both stats.

## Simoom

> Whips up a sandstorm that lasts as long as the Pokémon is in battle. The sandstorm boosts its Sp. Def stat if it is a Ground type. Weakens Water-type moves.

Signature ability of **Solstice Emboar** (Ground/Fire). It is the desert counterpart of Polar Night and Summer
Sun, and it covers Solstice Emboar's double weakness to Water.

### Effects

| When | Effect |
|---|---|
| On entering battle | A sandstorm kicks up and replaces sun, rain or snow. |
| While it is on the field | The sandstorm never stops, and no ordinary weather can replace it. |
| While the sandstorm rages | The **holder's** Special Defense rises by 50%, as long as it is a **Ground type**. |
| While the sandstorm rages | Water-type moves used by **any** Pokémon lose 50% of their power. Without a sandstorm, Water goes back to its normal power. |
| When it switches out or faints | Everything stops, including the sandstorm. |

Both effects add up: a special Water-type move only deals a third of its damage to the holder, and a physical
one half. The sandstorm keeps its usual effects: every turn it hurts Pokémon that are not Ground, Rock or Steel,
allies included, and it gives Rock types +50% Special Defense.

### Special cases

- **Against [Polar Night](#polar-night) and [Summer Sun](#summer-sun)**: the last ability to activate sets its
  weather. When the sandstorm is replaced, Water is no longer weakened by Simoom and the boost is gone.
- **Extreme weather** (Desolate Land, Primordial Sea, Delta Stream): it replaces the sandstorm, which only comes
  back the next time a Pokémon with Simoom enters battle.
- **Cloud Nine and Air Lock**: they cancel the Special Defense boost, but Water is still weakened.
- **Two Simooms in play**: Water stays at 50%, and the sandstorm keeps raging if only one of them leaves.
- **Holder that is not a Ground type** (copied or swapped ability, type changed by Soak, Terastallization…): it
  does not get the Special Defense boost, but the rest of the ability still works.
- **Ground/Rock holder**: it already gets the sandstorm's boost, and Simoom does not double it.
- **Mold Breaker** does not ignore Simoom.
- **Smooth Rock** does nothing with this ability, since the sandstorm is already permanent.

### Battle messages

- On entering battle: "The simoom sweeps over the battle!"

## Hibernation

> The Pokémon sleeps while it snows and stores up energy. Once awake, it spends that energy to attack every turn with more power. Without energy, it only acts every other turn.

Signature ability and **only ability** of **Solstice Slaking** (Normal/Ice), with no Hidden Ability. Like Truant,
which it replaces, it is the price of its very high stats (670 in total): it has to sleep to earn its attacking turns.

### Effects

| When | Effect |
|---|---|
| It is snowing and it has no energy | It falls asleep at once and gains 1 energy for each turn spent sleeping, up to 4. |
| Awake, with energy | It acts every turn and spends 1 energy. Its moves gain 30% power, and nothing can put it to sleep: not snow, Spore or Rest. |
| Awake, without energy | It is drowsy: it acts every other turn, **even in the sun**. |
| When it leaves the field | It keeps all its energy for its return, but gains none while waiting. |

**Four things wake it up:**

- **Full energy**, so after 4 full turns of sleep, even if it is still snowing.
- **The end of the snow.**
- **The sun.** As long as it shines, nothing can put it to sleep, not even Rest.
- **A super effective hit**, if it has energy.

If it wakes up while it is still snowing, it stays up until it has spent everything, then falls asleep again.

Snow also gives it its usual boost: +50% Defense for Ice types.

### Special cases

- **If it still has energy when it uses Long Winter** or comes back in the snow, it stays up. It only falls asleep again
  once it has spent everything.
- **In every new battle**, it starts with no energy.
- **When it spends its last energy**, it is drowsy on the next turn.
- **Rest fails** while it has energy left, but works if it spends its last one on it.
- **Spent energy is lost**, even if the move misses or the target protects itself.
- **Sleep Talk and Snore** work while it is asleep, but that turn gives it no energy.
- **Ordinary sleep** (Rest, Spore…) without snow gives it no energy.
- **Burn, poison, paralysis**: as with Rest, sleep replaces them, so it is cured.
- **Lum Berry, Chesto Berry, Heal Bell**: they wake it up. It falls asleep again at once if it is still snowing
  and it has no energy.
- **Misty Terrain and Electric Terrain** keep it from sleeping: in snow, it therefore gains no energy.
- **Cloud Nine, Air Lock**, and **Utility Umbrella** in the sun: the weather no longer affects it.
- **With [Summer Sun](#summer-sun)**: the sun is permanent, so it never sleeps and can only spend energy gained
  beforehand.
- **With [Polar Night](#polar-night)**: the snow is permanent, so it alternates on its own between 4 turns of sleep and
  4 turns of attacks.
- **The ability cannot be copied or swapped**, but Gastro Acid suppresses it.

### Battle messages

- When it falls asleep in the snow: "… is hibernating under the snow..."
- After each turn of sleep: "… is storing up energy in its sleep (1/4)!"
- When it loses its turn: "… is drowsing..."
