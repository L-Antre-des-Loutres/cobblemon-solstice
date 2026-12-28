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
  /* Elle échoue si la neige ne peut pas tomber : météo permanente d'un talent Solstice, ou météo extrême. */
  onTry(source) {
    if (this.field.weather === "snow") return;
    if (!this.runEvent("SetWeather", source, source, this.dex.conditions.get("snow"))) return false;
  },
  /* Seulement si l'attaque a touché. */
  onAfterMoveSecondarySelf(source, target, move) {
    this.field.setWeather("snow", source, move);
  },
  secondary: null
})
