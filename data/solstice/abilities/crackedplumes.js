/*
 * Plumes Fêlées (Cracked Plumes) : talent signature d'Aéroptéryx Solstice.
 * Ses plumes de glace se fêlent à chaque attaque : c'est le prix de son Attaque très élevée, comme Défaitiste.
 * Fiche : docs/talents.md
 */
({
  name: "Cracked Plumes",
  rating: -1,
  flags: {},

  /* Une seule fois par capacité, même si elle frappe plusieurs fois : 1/8 des PV max, si elle a infligé des dégâts. */
  onAfterMoveSecondarySelf(source, target, move) {
    if (!move || move.category === "Status" || source === target || source.forceSwitchFlag) return;
    if (!move.totalDamage) return;
    this.damage(source.baseMaxhp / 8, source, source);
  }
})
