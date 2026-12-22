/*
 * Piqué Glacial (Glacial Dive) : attaque signature d'Aéroptéryx Solstice.
 * Il fond sur la cible depuis le ciel. S'il rate, il s'écrase et perd la moitié de ses PV max,
 * comme Pied Voltige. Fiche : docs/attaques.md
 */
({
  name: "Glacial Dive",
  type: "Ice",
  category: "Physical",
  basePower: 100,
  accuracy: 90,
  pp: 10,
  priority: 0,
  target: "normal",
  flags: { contact: 1, protect: 1, mirror: 1, gravity: 1, metronome: 1 },
  hasCrashDamage: true,
  onMoveFail(target, source, move) {
    this.damage(source.baseMaxhp / 2, source, source, this.dex.conditions.get("Glacial Dive"));
  }
})
