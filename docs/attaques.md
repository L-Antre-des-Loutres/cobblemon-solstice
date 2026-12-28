# Attaques de Cobblemon Solstice

| Attaque | Nom anglais | Identifiant | Pokémon |
|---|---|---|---|
| [Feuille Glacée](#feuille-glacée) | Frozen Leaf | `frozenleaf` | Torterra (évolution ou N.32) |
| [Cascade Corail](#cascade-corail) | Coral Cascade | `coralcascade` | Oratoria Solstice (évolution ou N.34) |
| [Piqué Glacial](#piqué-glacial) | Glacial Dive | `glacialdive` | Aéroptéryx Solstice (évolution ou N.37) |
| [Floraison Estivale](#floraison-estivale) | Summer Bloom | `summerbloom` | Mégapagos Solstice (évolution ou N.37) |
| [Étau Ardent](#étau-ardent) | Blazing Vise | `blazingvise` | Roitiflam Solstice (évolution ou N.37) |
| [Long Hiver](#long-hiver) | Long Winter | `longwinter` | Monaflèmit Solstice (N.36) |

## Feuille Glacée

> Le lanceur projette sur la cible des feuilles couvertes de glace, ce qui peut la geler.

| | |
|---|---|
| Type | Plante |
| Catégorie | Physique, sans contact |
| Puissance / Précision / PP | 90 / 100 % / 10 |
| Effet | 20 % de chances de geler la cible |

Elle touche uniquement comme une attaque Plante : les attaques Glace de Torterra gardent leur rôle.
Comme toujours, les types Glace ne peuvent pas être gelés.

**Animation** : les feuilles de Tranch'Herbe, puis le givre de Laser Glace sur la cible. Pour donner à
un modèle sa propre animation, ajouter `frozenleaf` dans les `animations` de son poser.

## Cascade Corail

> Le lanceur abat sur la cible une vague chargée d'éclats de corail, qui restent plantés autour de l'ennemi comme des picots.

| | |
|---|---|
| Type | Eau |
| Catégorie | Spéciale, sans contact |
| Puissance / Précision / PP | 80 / 100 % / 15 |
| Effet | Pose une rangée de Picots chez l'adversaire à chaque coup réussi (3 au maximum) |

Elle fonctionne comme Vagues à Lames, mais en spécial. Les Picots touchent chaque Pokémon qui entre
chez l'adversaire : 1/8 de ses PV max avec une rangée, 1/6 avec deux, 1/4 avec trois. Les Pokémon Vol, les
porteurs de Lévitation et les Bottes Antidanger y échappent. Tour Rapide et Anti-Brume les retirent.

- Les Picots ne sont posés que si l'attaque touche, et seulement si Oratoria est encore debout après.
- Contre un Clone, les Picots sont quand même posés.
- **Sans Limite** renforce l'attaque mais empêche les Picots, comme pour Vagues à Lames.

Sous le Soleil Estival d'Oratoria, elle garde sa puissance normale au lieu de perdre 50 %.

**Animation** : le jet d'Hydrocanon, puis les éclats de roche d'Éboulement sur la cible. Pour donner à
un modèle sa propre animation, ajouter `coralcascade` dans les `animations` de son poser.

## Piqué Glacial

> Le lanceur fond sur la cible depuis le ciel, enveloppé de glace. S'il échoue, il s'écrase et se blesse gravement.

| | |
|---|---|
| Type | Glace |
| Catégorie | Physique, avec contact |
| Puissance / Précision / PP | 100 / 90 % / 10 |
| Effet | S'il échoue, le lanceur perd la moitié de ses PV max |

Elle fonctionne comme Pied Voltige : la chute s'applique si l'attaque rate, si la cible se protège (Abri…) ou
si elle n'a aucun effet. Garde Magik l'évite. Sous Gravité, elle ne peut pas être utilisée.

Avec [Plumes Fêlées](talents.md#plumes-fêlées), chaque coup réussi coûte aussi 1/8 des PV, et un échec la moitié.

**Animation** : le geste d'Aéropique, puis l'impact de Poing Glace et le givre de Laser Glace sur la cible. Pour
donner à un modèle sa propre animation, ajouter `glacialdive` dans les `animations` de son poser.

## Floraison Estivale

> Le jardin du lanceur fleurit d'un coup et frappe la cible. Le lanceur plante ses racines : il récupère des PV à chaque tour, mais ne peut plus quitter le terrain.

| | |
|---|---|
| Type | Plante |
| Catégorie | Physique, sans contact |
| Puissance / Précision / PP | 85 / 100 % / 10 |
| Effet | Si elle touche, le lanceur reçoit l'effet de Racines |

L'effet est celui de l'attaque Racines : le lanceur récupère 1/16 de ses PV max à la fin de chaque tour, ne peut
plus être changé, et Hurlement ou Cyclone ne le font plus sortir.

- Les racines ne poussent que si l'attaque touche : rien si la cible se protège (Abri…) ou est immunisée
  (Herbivore…). Contre un Clone, elles poussent quand même.
- S'il est déjà enraciné, l'attaque inflige seulement ses dégâts : le soin ne se cumule pas.
- Un lanceur de type Spectre peut quand même être changé. Eau Revoir, que Mégapagos apprend au N.39, le fait aussi
  sortir malgré les racines.
- Avec [Racines Profondes](talents.md#racines-profondes), planter ses racines donne aussi à Mégapagos +1 en Attaque
  et +1 en Défense, et le soin augmente de 50 %.
- Sous le [Soleil Estival](talents.md#soleil-estival) d'Oratoria Solstice, elle perd 50 % de puissance comme toutes
  les attaques Plante. Le soin, lui, ne change pas.

**Animation** : le lanceur saute et s'écrase au sol, comme Plaquage. Le choc secoue la cible dans une explosion de
feuilles, puis des pousses sortent autour du lanceur. Pour donner à un
modèle sa propre animation, ajouter `summerbloom` dans les `animations` de son poser.

## Étau Ardent

> Le lanceur frappe la cible avec ses défenses brûlantes, puis les referme sur elle. Elle ne peut plus s'enfuir et perd des PV pendant quatre à cinq tours.

| | |
|---|---|
| Type | Feu |
| Catégorie | Physique, avec contact |
| Puissance / Précision / PP | 70 / 90 % / 10 |
| Effet | La cible est piégée 4 ou 5 tours : elle ne peut plus être changée et perd 1/8 de ses PV max par tour |

L'effet est celui d'Étreinte. La cible est libérée à la fin des tours, ou dès que Roitiflam quitte le terrain ou tombe K.O.

- Rien ne se passe si l'attaque rate ou si la cible se protège (Abri…).
- Un type Spectre perd les PV à chaque tour, mais peut quand même être changé.
- **Accro Griffe** fait durer l'étau 7 tours. **Bande Étreinte** monte les dégâts à 1/6 des PV max par tour.
- Avec [Simoun](talents.md#simoun), la tempête de sable s'ajoute à l'étau : une cible qui n'est pas Sol, Roche ou Acier
  perd en tout 3/16 de ses PV max par tour, soit environ 19 %.

**Animation** : Roitiflam baisse la tête, fonce, puis relève ses défenses en les refermant et secoue la cible, prise dans
un tourbillon de flammes. Pour donner à un modèle sa propre animation, ajouter `blazingvise` dans les `animations` de son poser.

## Long Hiver

> Le lanceur s'abat de tout son poids sur la cible dans un souffle glacé, puis la neige se met à tomber. Échoue si la météo empêche la neige.

| | |
|---|---|
| Type | Glace |
| Catégorie | Physique, avec contact |
| Puissance / Précision / PP | 130 / 90 % / 5 |
| Effet | Si elle touche, il neige pendant 5 tours |

C'est l'attaque Glace la plus puissante de Monaflèmit Solstice, et la seule qui fait tomber la neige. Avec
[Hibernation](talents.md#hibernation), la neige l'endort aussitôt s'il n'a plus d'énergie : il frappe très fort, puis passe 4 tours à dormir et se réveille avec 4 énergies.

- Si l'attaque rate ou si la cible se protège (Abri…), la neige ne tombe pas et il ne s'endort pas.
- La neige remplace le soleil, la pluie et la tempête de sable ordinaires.
- **Elle échoue** si la neige ne peut pas tomber, à cause d'une météo permanente ([Soleil Estival](talents.md#soleil-estival),
  [Simoun](talents.md#simoun)) ou extrême.
- **Roche Glace** fait durer la neige 8 tours : il fait le plein, puis attaque en gardant
  quelques tours le bonus de Défense.
- **Blabla Dodo** peut la lancer pendant qu'il dort. La neige en cours n'est pas prolongée.

**Animation** : Monaflèmit roule et s'écrase sur la cible dans le souffle de Blizzard, puis le givre de Laser Glace la
recouvre. Pour donner à un modèle sa propre animation, ajouter `longwinter` dans les `animations` de son poser.

## Ajouter une attaque

1. **Le script** : `data/solstice/moves/<identifiant>.js`, au format des attaques Pokémon Showdown. Les
   règles d'écriture sont les mêmes que pour les [talents](talents.md#ajouter-un-talent) : pas de
   commentaires `//`.
2. **Les textes** : `cobblemon.move.<identifiant>` et `cobblemon.move.<identifiant>.desc` dans
   `assets/solstice/lang/fr_fr.json` et `en_us.json`.
3. **Le Pokémon** : l'ajouter aux `moves` de la forme, par exemple `"32:frozenleaf"`. Pour qu'elle soit apprise en
   évoluant, la mettre aussi dans `learnableMoves` de l'évolution, chez la pré-évolution.
4. **L'animation** (facultatif) : `data/cobblemon/action_effects/moves/<identifiant>.json`. Le dossier
   `cobblemon` est obligatoire ici. Sans ce fichier, Cobblemon joue une animation générique.
5. **Cette page** : ajouter l'attaque au tableau du haut, avec sa section, puis la traduire dans
   `docs/en/moves.md` pour le wiki anglais.
