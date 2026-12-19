/*
 * Feuille Glacée (Frozen Leaf) : attaque signature de Torterra Solstice. Fiche : docs/attaques.md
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
