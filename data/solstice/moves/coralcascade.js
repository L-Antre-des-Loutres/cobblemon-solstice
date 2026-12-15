/*
 * Cascade Corail (Coral Cascade) : attaque signature d'Oratoria Solstice.
 * Les éclats de corail restent plantés chez l'adversaire : une rangée de Picots à chaque coup,
 * comme Vagues à Lames. Fiche : docs/attaques.md
 * Attention : uniquement des commentaires comme celui-ci, car Cobblemon met le script
 * sur une seule ligne.
 */
({
  name: "Coral Cascade",
  type: "Water",
  category: "Special",
  basePower: 80,
  accuracy: 100,
  pp: 15,
  priority: 0,
  target: "normal",
  flags: { protect: 1, mirror: 1, metronome: 1 },
  onAfterHit(target, source, move) {
    if (!move.hasSheerForce && source.hp) {
      for (const side of source.side.foeSidesWithConditions()) side.addSideCondition("spikes");
    }
  },
  onAfterSubDamage(damage, target, source, move) {
    if (!move.hasSheerForce && source.hp) {
      for (const side of source.side.foeSidesWithConditions()) side.addSideCondition("spikes");
    }
  },
  /* Vide mais présent : Sans Limite renforce l'attaque et empêche alors les Picots, comme pour Vagues à Lames. */
  secondary: {}
})
