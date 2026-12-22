/*
 * Racines Profondes (Deep Roots) : talent signature de Mégapagos Solstice.
 * Quand il prend racine (Floraison Estivale, Racines), il gagne un cran d'Attaque et un cran de Défense,
 * comme Plénitude côté physique. Ses racines le soignent aussi 50 % de plus. Fiche : docs/talents.md
 */
({
  name: "Deep Roots",
  rating: 3.5,
  flags: {},

  /* Une seule fois par enracinement. L'état est noté avant le boost, qui peut lui-même relancer onUpdate.
     Le boost est attribué aux Racines, pas au talent : sinon Cobblemon ajoute sa propre annonce, avec le nom anglais. */
  onUpdate(pokemon) {
    const rooted = !!pokemon.volatiles["ingrain"];
    const wasRooted = !!pokemon.abilityState.solsticeRooted;
    pokemon.abilityState.solsticeRooted = rooted;
    if (!rooted || wasRooted || !pokemon.hp) return;
    this.add("-activate", pokemon, "deeproots");
    this.boost({ atk: 1, def: 1 }, pokemon, pokemon, this.dex.conditions.get("ingrain"));
  },

  /* Soin des Racines : 1/16 des PV max, augmenté de 50 %. */
  onTryHeal(damage, target, source, effect) {
    if (effect && effect.id === "ingrain") return this.chainModify(1.5);
  }
})
