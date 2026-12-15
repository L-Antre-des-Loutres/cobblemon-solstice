/*
 * Soleil Estival (Summer Sun) : talent signature d'Oratoria Solstice.
 * Fiche : docs/talents.md
 */
({
  name: "Summer Sun",
  rating: 4.5,
  flags: {},

  /* Le soleil brille et devient permanent (durée 0), même s'il brillait déjà. */
  onStart(pokemon) {
    this.add("-activate", pokemon, "ability: Summer Sun");
    pokemon.abilityState.solsticeEntry = true;
    this.field.setWeather("sunnyday");
    pokemon.abilityState.solsticeEntry = false;
    if (this.field.weather === "sunnyday") {
      this.field.weatherState.duration = 0;
      this.field.weatherState.source = pokemon;
    }
  },

  /* Seuls le soleil, les météos extrêmes et l'arrivée d'une Nuit Polaire peuvent s'installer. */
  onAnySetWeather(target, source, weather) {
    if (source && source.abilityState.solsticeEntry) return;
    if (!["sunnyday", "desolateland", "primordialsea", "deltastream"].includes(weather.id)) return false;
  },

  /* À la sortie, le soleil s'arrête. */
  onEnd(pokemon) {
    if (this.field.weather !== "sunnyday" || this.field.weatherState.source !== pokemon) return;
    for (const other of this.getAllActive()) {
      if (other !== pokemon && other.hasAbility("summersun")) {
        this.field.weatherState.source = other;
        return;
      }
    }
    this.field.clearWeather();
  },

  /* Annule la baisse des attaques Eau du porteur. Buée Ardente gère déjà le soleil elle-même. */
  onBasePower(basePower, attacker, defender, move) {
    if (move.type !== "Water" || move.id === "hydrosteam") return;
    if (!this.field.isWeather("sunnyday") || defender.hasItem("utilityumbrella")) return;
    return this.chainModify(2);
  },

  /* Les coraux se nourrissent du soleil : 1/16 des PV à chaque fin de tour, comme Cuvette sous la pluie. */
  onWeather(target, source, effect) {
    if (target.hasItem("utilityumbrella")) return;
    if (effect.id === "sunnyday" || effect.id === "desolateland") this.heal(target.baseMaxhp / 16);
  },

  /* Plante à 50 % pour tous, tant que le soleil brille. Un seul porteur agit par capacité : l'effet ne se cumule pas. */
  onAnyBasePowerPriority: 20,
  onAnyBasePower(basePower, source, target, move) {
    if (move.type !== "Grass" || move.category === "Status") return;
    if (this.field.weather !== "sunnyday" && this.field.weather !== "desolateland") return;
    if (!move.summerSunHolder) move.summerSunHolder = this.effectState.target;
    if (move.summerSunHolder === this.effectState.target) return this.chainModify(0.5);
  }
})
