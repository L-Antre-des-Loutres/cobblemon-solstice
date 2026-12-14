# Cobblemon Solstice — Addon

Addon (datapack + resource pack) pour **Cobblemon 1.8.3** sur **Minecraft 1.21.1**.
Formats vérifiés sur le wiki Cobblemon et les fichiers officiels du mod (GitLab, branche `main`).

## Installation
Copier ce dossier (ou un .zip de son contenu, `pack.mcmeta` à la racine) **à la fois** dans
`<monde>/datapacks/` et dans `resourcepacks/`, puis activer le resource pack en jeu.
`pack.mcmeta` déclare `supported_formats` 34–48 pour être valide des deux côtés.

⚠️ `/reload` ne recharge pas les données Cobblemon (wiki) : quitter et relancer le monde après
chaque modif de `data/`. Pour les assets : F3+T.

## Structure
```
pack.mcmeta
data/
├─ minecraft/tags/function/        load.json, tick.json
└─ solstice/
   ├─ abilities/                   polarnight.js (talent « Nuit Polaire »)
   ├─ moves/                       frozenleaf.js (attaque « Feuille Glacée »)
   ├─ function/                    load, tick, starter_kit
   ├─ recipe/                      snow_poke_ball.json
   ├─ tags/worldgen/biome/         winter.json, summer.json (prêts pour de futurs spawns)
   ├─ species_features/            solstice.json (aspect « solstice »)
   ├─ species_feature_assignments/ turtwig_family_solstice.json
   └─ species_additions/           snorunt, turtwig, grotle, torterra
assets/
├─ cobblemon/bedrock/pokemon/
│  ├─ resolvers/<n°>_<nom>/        <order>_<nom>_solstice.json
│  └─ models/ animations/ posers/  (vides, pour des modèles Blockbench custom)
├─ cobblemon/textures/pokemon/<n°>_<nom>/   PNG à fournir
└─ solstice/lang/                  fr_fr.json, en_us.json (descriptions Pokédex)
```
Spawns naturels (`data/solstice/spawn_pool_world/`), dans les biomes `#solstice:winter`, en surface,
bucket `ultra-rare`, avec les mêmes poids que la famille normale de Cobblemon :

| Pokémon | Niveaux | Poids |
|---|---|---|
| Tortipouss Solstice | 5-32 | 30 |
| Boskara Solstice | 18-41 | 18 |
| Torterra Solstice | 32-53 | 2 |

## Formes « Solstice »
Montées selon le tutoriel *Regional Forms* du wiki : species feature → assignment →
forme dans `species_additions` (les `forms`/`evolutions` s'**ajoutent** à l'espèce) → resolver.

| Famille | Chaîne | Types actuels | Resolvers |
|---|---|---|---|
| Tortipouss | `turtwig solstice` →N.18→ `grotle solstice` →N.32→ `torterra solstice` | Plante (Torterra **Plante/Glace**) | order 1, **11 pour Torterra** |

La taille et la hitbox sont celles des formes normales.
- **Talent Nuit Polaire** (`polarnight`, sur Torterra uniquement, à la place d'Engrais) : neige permanente tant que le Pokémon
  est au combat, et capacités Feu à 50 % pour tous. Détails dans
  [docs/talents.md](docs/talents.md).
- **Feuille Glacée** (`frozenleaf`, évolution ou N.32) : attaque signature de Torterra, Plante, peut geler. Détails
  dans [docs/attaques.md](docs/attaques.md).
- **Stats** : même total que les formes normales, mais plus de PV, d'Attaque et de Défenses, et moins
  d'Attaque Spéciale et de Vitesse.
- **Movesets** : ceux d'origine de Cobblemon 1.8.4, recopiés dans chaque forme, avec en plus :

  | Attaque | Tortipouss | Boskara | Torterra |
  |---|---|---|---|
  | Éclats Glace | N.15 | N.15 | N.1 |
  | Feuille Glacée | — | — | évolution ou N.32 |
  | Avalanche | N.31 | N.35 | N.36 |
  | Cryo-Pirouette | N.35 | N.40 | N.42 |
  | Chute Glace | N.43 | N.50 | N.54 |
  | Voile Aurore | — | — | N.60 |

  Le champ `moves` d'une forme doit toujours contenir le moveset **complet** (`"1:tackle"`, `"egg:…"`,
  `"tm:…"`, `"tutor:…"`).
- **Torterra** : l'original a 10 variantes d'arbre (aspects `tree=oak`… via objet tenu, resolvers
  order 1 à 10). Boskara Solstice n'évolue que vers `torterra solstice` (sans arbre), et le
  resolver Solstice est en order 11 pour passer après ceux des arbres.
- Évolutions de la famille Tortipouss : laissent tomber une Écaille de tortue, comme l'original.

### Textures à fournir (sinon damier violet/noir)
Dans `assets/cobblemon/textures/pokemon/<n°>_<nom>/` pour turtwig, grotle,
torterra : `<nom>_solstice.png`, `<nom>_solstice_shiny.png`, `<nom>_solstice_alpha.png`.
Les modèles d'origine sont réutilisés : recolorer les textures officielles suffit.

**Modèle custom ?** `<nom>_solstice.geo.json` dans `models/`, animations dans `animations/`,
poser dans `posers/`, puis changer `model` et `poser` dans le resolver.

### Tester
**Utilitaire** (`tools/solstice.py`, Python 3) : vérifie le pack en le comparant au jar Cobblemon
trouvé dans les profils Modrinth (espèces, aspects, modèles, os, posers, textures, tags de biomes,
spawns, fonctions, clés de langue).
```
python tools/solstice.py check                      # vérifie tout
python tools/solstice.py worlds                     # liste les profils Modrinth et leurs mondes
python tools/solstice.py link --profile "<profil>"  # branche le projet dans le profil (jonction, sans copie)
python tools/solstice.py link --profile "<profil>" --undo
python tools/solstice.py build                      # crée dist/cobblemon-solstice.zip
python tools/solstice.py install --profile "<profil>" --world "<monde>"   # copie le zip (au lieu du lien)
```
`link` crée `resourcepacks/cobblemon-solstice` et `saves/<chaque monde>/datapacks/cobblemon-solstice`
qui pointent vers ce dossier : les modifs sont vues directement (F3+T pour les assets, relancer le
monde pour `data/`). À relancer après la création d'un nouveau monde.

**En jeu** : `/function solstice:test/menu` (aussi cliquable au chargement) : faire apparaître
Torterra Solstice normal/shiny/alpha, se le donner, tester l'évolution, `/locate` un biome enneigé,
`/checkspawn ultra-rare`, nettoyer.

## Rappels de format
- Spawns (`spawn_pool_world/`) : depuis Cobblemon 1.7 la clé est **`spawnablePositionType`**
  (et non `context`, encore affiché sur certaines pages du wiki). Pokémon de forme : `"turtwig solstice"`.
- `species_additions` **remplace** les champs existants (sauf `forms` et `evolutions`).
