/*
 * Feuille Glacée (Frozen Leaf) : attaque signature de Torterra Solstice.
 * Attention : uniquement des commentaires comme celui-ci, car Cobblemon met le script
 * sur une seule ligne.
 */
({
  name: "Frozen Leaf",
  type: "Grass",
  category: "Physical",
  basePower: 90,
  accuracy: 100,
  pp: 10,
  priority: 0,
  target: "normal",
  flags: { protect: 1, mirror: 1 },
  secondary: { chance: 20, status: "frz" }
})
