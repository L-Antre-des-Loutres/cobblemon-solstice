# Talents de Cobblemon Solstice

| Talent | Nom anglais | Identifiant | Pokémon |
|---|---|---|---|
| [Nuit Polaire](#nuit-polaire) | Polar Night | `polarnight` | Torterra Solstice |

## Nuit Polaire

> Fait tomber une neige qui dure tant que le Pokémon est au combat. Affaiblit les capacités Feu et
> fait échouer les capacités prioritaires.

Talent signature de **Torterra Solstice** (Plante/Glace), à la place d'Engrais. Tortipouss et Boskara
Solstice gardent Engrais, qui devient Nuit Polaire à l'évolution en Torterra. Le talent caché reste
Coque Armure.

### Effets

| Quand | Effet |
|---|---|
| À l'entrée au combat | La neige tombe et remplace le soleil, la pluie ou la tempête de sable. |
| Tant qu'il est sur le terrain | La neige ne s'arrête pas et aucune météo ordinaire ne peut la remplacer. |
| Tant qu'il est sur le terrain | Les capacités Feu de **tous** les Pokémon perdent 50 % de puissance. |
| Tant qu'il est sur le terrain et qu'il neige | Les capacités prioritaires qui visent un adversaire échouent, dans **les deux camps**. |
| Quand il sort ou tombe K.O. | Tout s'arrête, y compris la neige. |

La neige donne aussi son bonus habituel : +50 % en Défense aux types Glace, donc à Torterra.

### Cas particuliers

- **Météos extrêmes** (Terre Finale, Mer Primaire, Souffle Delta) : elles remplacent la neige. Les
  priorités refonctionnent, mais le Feu reste affaibli. La neige ne revient qu'à la prochaine entrée
  d'un Pokémon avec Nuit Polaire.
- **Ciel Gris et Air Lock** : ils annulent les effets de la neige, donc les priorités refonctionnent.
- **Abri** et les autres capacités utilisées sur soi-même ne sont pas bloqués.
- **Deux Nuit Polaire en jeu** : le Feu reste à 50 %, et la neige continue si un seul des deux sort.
- **Brise Moule** n'ignore pas Nuit Polaire.
- **Roche Glace** ne sert à rien avec ce talent, puisque la neige est déjà permanente.

### Messages en combat

- À l'entrée : « La nuit polaire tombe sur le combat ! »
- Priorité bloquée : « La nuit polaire empêche X d'utiliser Y ! »

## Ajouter un talent

1. **Le script** : `data/solstice/abilities/<identifiant>.js`, un objet JavaScript au format des
   talents Pokémon Showdown. L'identifiant est le nom anglais en minuscules, sans espace
   (`Polar Night` → `polarnight`). `polarnight.js` peut servir de modèle.
   **Pas de commentaires `//`**, seulement `/* … */` : Cobblemon met le script sur une seule ligne, et un
   `//` désactive toute la suite. Le monde refuse alors de se charger. Terminer aussi chaque
   instruction par `;`.
2. **Le Pokémon** : mettre l'identifiant dans `abilities` de la forme, dans
   `data/solstice/species_additions/`. Le préfixe `h:` en fait un talent caché. À l'évolution, le
   Pokémon prend le talent placé au même endroit dans la liste.
3. **Les textes**, dans `assets/solstice/lang/fr_fr.json` et `en_us.json` :

   | Clé | Texte |
   |---|---|
   | `cobblemon.ability.<identifiant>` | Nom du talent |
   | `cobblemon.ability.<identifiant>.desc` | Description |
   | `cobblemon.battle.activate.<identifiant>` | Message d'activation (`%1$s` = le Pokémon) |
   | `cobblemon.battle.cant.<identifiant>` | Message de blocage (`%1$s` = le Pokémon, `%2$s` = la capacité) |

   Les deux messages de combat ne servent que si le script les déclenche, avec
   `this.add("-activate", …)` ou `this.add("cant", …)`.
4. **Recharger** : quitter et relancer le monde, `/reload` ne suffit pas.
5. **Cette page** : ajouter le talent au tableau du haut, avec sa section.
