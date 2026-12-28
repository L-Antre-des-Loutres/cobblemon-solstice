# Cobblemon Solstice moves

<!-- English version of docs/attaques.md, published on the wiki: keep both in step. -->

| Move | Identifier | Pokémon |
|---|---|---|
| [Frozen Leaf](#frozen-leaf) | `frozenleaf` | Solstice Torterra (evolution or Lv. 32) |
| [Coral Cascade](#coral-cascade) | `coralcascade` | Solstice Primarina (evolution or Lv. 34) |
| [Glacial Dive](#glacial-dive) | `glacialdive` | Solstice Archeops (evolution or Lv. 37) |
| [Summer Bloom](#summer-bloom) | `summerbloom` | Solstice Carracosta (evolution or Lv. 37) |
| [Blazing Vise](#blazing-vise) | `blazingvise` | Solstice Emboar (evolution or Lv. 37) |
| [Long Winter](#long-winter) | `longwinter` | Solstice Slaking (Lv. 36) |

## Frozen Leaf

> The user hurls ice-covered leaves at the target. This may also leave the target frozen.

| | |
|---|---|
| Type | Grass |
| Category | Physical, no contact |
| Power / Accuracy / PP | 90 / 100% / 10 |
| Effect | 20% chance to freeze the target |

It only hits as a Grass-type move: Torterra's Ice-type moves keep their role. As always, Ice types cannot
be frozen.

**Animation**: the leaves of Razor Leaf, then the frost of Ice Beam on the target. To give a model its own
animation, add `frozenleaf` to the `animations` of its poser.

## Coral Cascade

> The user crashes a wave full of coral shards down on the target. The shards stay scattered around the opposing team as spikes.

| | |
|---|---|
| Type | Water |
| Category | Special, no contact |
| Power / Accuracy / PP | 80 / 100% / 15 |
| Effect | Sets a layer of Spikes on the opposing side with each successful hit (3 at most) |

It works like Ceaseless Edge, but as a special move. Spikes hit every Pokémon that enters on the opposing
side: 1/8 of its max HP with one layer, 1/6 with two, 1/4 with three. Flying types, Pokémon with Levitate
and holders of Heavy-Duty Boots are not affected. Rapid Spin and Defog remove them.

- The Spikes are only set if the move hits, and only if Primarina is still standing afterwards.
- Against a Substitute, the Spikes are still set.
- **Sheer Force** powers up the move but prevents the Spikes, as with Ceaseless Edge.

Under Primarina's Summer Sun, it keeps its normal power instead of losing 50%.

**Animation**: the jet of Hydro Pump, then the rock shards of Rock Slide on the target. To give a model its
own animation, add `coralcascade` to the `animations` of its poser.

## Glacial Dive

> The user dives at the target from the sky, wrapped in ice. If it misses, the user crashes and is badly hurt.

| | |
|---|---|
| Type | Ice |
| Category | Physical, makes contact |
| Power / Accuracy / PP | 100 / 95% / 10 |
| Effect | If it fails, the user loses half of its max HP |

It works like High Jump Kick: the crash happens if the move misses, if the target protects itself (Protect…)
or if the move has no effect on it. Magic Guard prevents it. Under Gravity, the move cannot be used.

With [Cracked Plumes](abilities.md#cracked-plumes), each successful hit also costs 1/8 of its HP, and a
failure costs half.

**Animation**: the motion of Aerial Ace, then the impact of Ice Punch and the frost of Ice Beam on the
target. To give a model its own animation, add `glacialdive` to the `animations` of its poser.

## Summer Bloom

> The user's garden bursts into bloom and strikes the target. The user also lays roots that restore its HP every turn, but it can't switch out.

| | |
|---|---|
| Type | Grass |
| Category | Physical, no contact |
| Power / Accuracy / PP | 85 / 100% / 10 |
| Effect | If it hits, the user gains the effect of Ingrain |

The effect is the one of the move Ingrain: the user restores 1/16 of its max HP at the end of each turn, can no
longer switch out, and Roar or Whirlwind can no longer force it out.

- The roots only grow if the move hits: nothing happens if the target protects itself (Protect…) or is immune
  (Sap Sipper…). Against a Substitute, they still grow.
- If the user is already rooted, the move only deals damage: the healing does not stack.
- A Ghost-type user can still switch out. Flip Turn, which Carracosta learns at Lv. 39, also gets it out despite
  the roots.
- With [Deep Roots](abilities.md#deep-roots), taking root also gives Carracosta +1 Attack and +1 Defense,
  and the healing rises by 50%.
- Under the [Summer Sun](abilities.md#summer-sun) of Solstice Primarina, it loses 50% of its power like every
  Grass-type move. The healing does not change.

**Animation**: the user leaps and crashes to the ground, like Body Slam. The shock shakes the target in a burst of
leaves, then sprouts grow around the user. To give a model its own
animation, add `summerbloom` to the `animations` of its poser.

## Blazing Vise

> The user strikes the target with its burning tusks, then clamps them shut. The target can't escape and takes damage for four to five turns.

| | |
|---|---|
| Type | Fire |
| Category | Physical, makes contact |
| Power / Accuracy / PP | 80 / 90% / 10 |
| Effect | The target is trapped for 4 or 5 turns: it can't switch out and loses 1/8 of its max HP every turn |

The effect is the one of the move Bind. The target is freed when the turns run out, or as soon as Emboar leaves the
field or faints.

- Nothing happens if the move misses or if the target protects itself (Protect…).
- A Ghost type loses the HP every turn, but can still switch out.
- **Grip Claw** makes the vise last 7 turns. **Binding Band** raises the damage to 1/6 of max HP per turn.
- With [Simoom](abilities.md#simoom), the sandstorm adds up with the vise: a target that is not Ground, Rock or Steel
  loses 3/16 of its max HP per turn in total, about 19%.

**Animation**: Emboar lowers its head, charges, then swings its tusks up while closing them and shakes the target, caught
in a whirl of flames. To give a model its own animation, add `blazingvise` to the `animations` of its poser.

## Long Winter

> The user crashes down on the target with its full weight in an icy gust, then snow starts to fall. Fails if the weather keeps snow from falling.

| | |
|---|---|
| Type | Ice |
| Category | Physical, makes contact |
| Power / Accuracy / PP | 130 / 90% / 5 |
| Effect | If it hits, it snows for 5 turns |

This is Solstice Slaking's strongest Ice-type move, and the only one that makes snow fall. With
[Hibernation](abilities.md#hibernation), the snow puts it to sleep at once if it has no energy left: it hits very hard, then sleeps for 4 turns and wakes up with 4 energy.

- If the move misses or the target protects itself (Protect…), no snow falls and it does not fall asleep.
- The snow replaces ordinary sun, rain and sandstorms.
- **It fails** if snow cannot fall, because of permanent weather ([Summer Sun](abilities.md#summer-sun),
  [Simoom](abilities.md#simoom)) or extreme weather.
- **Icy Rock** makes the snow last 8 turns: it fills up, then attacks while keeping the Defense boost
  for a few turns.
- **Sleep Talk** can use it while it is asleep. The snow already falling is not extended.

**Animation**: Slaking rolls and crashes onto the target in Blizzard's gust, then Ice Beam's frost covers it. To give a
model its own animation, add `longwinter` to the `animations` of its poser.
