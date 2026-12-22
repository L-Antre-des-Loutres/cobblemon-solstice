/*
 * Étau Ardent (Blazing Vise) : attaque signature de Roitiflam Solstice.
 * Ses défenses brûlantes frappent la cible puis se referment sur elle : elle ne peut plus être changée et
 * perd des PV à chaque tour, comme avec Étreinte. Fiche : docs/attaques.md
 */
({
  name: "Blazing Vise",
  type: "Fire",
  category: "Physical",
  basePower: 70,
  accuracy: 90,
  pp: 10,
  priority: 0,
  target: "normal",
  flags: { contact: 1, protect: 1, mirror: 1, metronome: 1 },
  /* L'effet d'Étreinte : 1/8 des PV max par tour pendant 4 ou 5 tours, tant que le lanceur reste au combat. */
  volatileStatus: "partiallytrapped",
  secondary: null
})
