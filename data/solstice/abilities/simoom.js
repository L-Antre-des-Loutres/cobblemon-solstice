/*
 * Simoun (Simoom) : talent signature de Roitiflam Solstice.
 * Fiche : docs/talents.md
 */
({
  name: "Simoom",
  rating: 4.5,
  flags: {},

  /* La tempête de sable se lève et devient permanente (durée 0), même si elle soufflait déjà. */
  onStart(pokemon) {
    this.add("-activate", pokemon, "ability: Simoom");
    pokemon.abilityState.solsticeEntry = true;
    this.field.setWeather("sandstorm");
    pokemon.abilityState.solsticeEntry = false;
    if (this.field.weather === "sandstorm") {
      this.field.weatherState.duration = 0;
      this.field.weatherState.source = pokemon;
    }
  },

  /* Seules la tempête de sable, les météos extrêmes et l'arrivée d'un autre talent météo de Solstice peuvent s'installer. */
  onAnySetWeather(target, source, weather) {
    if (source && source.abilityState.solsticeEntry) return;
    if (!["sandstorm", "desolateland", "primordialsea", "deltastream"].includes(weather.id)) return false;
  },

  /* À la sortie, la tempête de sable s'arrête. */
  onEnd(pokemon) {
    if (this.field.weather !== "sandstorm" || this.field.weatherState.source !== pokemon) return;
    for (const other of this.getAllActive()) {
      if (other !== pokemon && other.hasAbility("simoom")) {
        this.field.weatherState.source = other;
        return;
      }
    }
    this.field.clearWeather();
  },

  /* +50 % en Défense Spéciale sous la tempête de sable, seulement si le porteur est de type Sol. Un Sol/Roche a déjà ce bonus : il ne le reçoit pas deux fois. */
  onModifySpD(spd, pokemon) {
    if (this.field.isWeather("sandstorm") && pokemon.hasType("Ground") && !pokemon.hasType("Rock")) return this.chainModify(1.5);
  },

  /* Eau à 50 % pour tous, tant que la tempête de sable souffle. Un seul porteur agit par capacité : l'effet ne se cumule pas. */
  onAnyBasePowerPriority: 20,
  onAnyBasePower(basePower, source, target, move) {
    if (move.type !== "Water" || move.category === "Status") return;
    if (this.field.weather !== "sandstorm") return;
    if (!move.simoomHolder) move.simoomHolder = this.effectState.target;
    if (move.simoomHolder === this.effectState.target) return this.chainModify(0.5);
  }
})
