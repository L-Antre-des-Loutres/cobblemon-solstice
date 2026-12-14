# Attaques de Cobblemon Solstice

| Attaque | Nom anglais | Identifiant | Pokémon |
|---|---|---|---|
| [Feuille Glacée](#feuille-glacée) | Frozen Leaf | `frozenleaf` | Torterra Solstice (évolution ou N.32) |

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
