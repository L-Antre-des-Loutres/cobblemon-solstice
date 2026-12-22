/*
 * Floraison Estivale (Summer Bloom) : attaque signature de Mégapagos Solstice.
 * Son jardin fleurit d'un coup : la cible est frappée et le lanceur plante ses Racines. Fiche : docs/attaques.md
 */
({
  name: "Summer Bloom",
  type: "Grass",
  category: "Physical",
  basePower: 85,
  accuracy: 100,
  pp: 10,
  priority: 0,
  target: "normal",
  flags: { protect: 1, mirror: 1, metronome: 1 },
  /* Racines sur le lanceur, si l'attaque touche. Sans effet s'il est déjà enraciné. */
  self: { volatileStatus: "ingrain" },
  secondary: null
})
