/*
 * Long Hiver (Long Winter) : attaque signature de Monaflèmit Solstice, sa seule attaque Glace.
 * Il s'abat de tout son poids sur la cible et fait tomber la neige, qui l'endort avec Hibernation.
 * Fiche : docs/attaques.md
 */
({
  name: "Long Winter",
  type: "Ice",
  category: "Physical",
  basePower: 130,
  accuracy: 90,
  pp: 5,
  priority: 0,
  target: "normal",
  flags: { contact: 1, protect: 1, mirror: 1, metronome: 1 },
  /* Seulement si l'attaque a touché. Une météo permanente ou extrême empêche la neige, pas les dégâts. */
  onAfterMoveSecondarySelf(source, target, move) {
    this.field.setWeather("snow", source, move);
  },
  secondary: null
})
