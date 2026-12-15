/*
 * Nuit Polaire (Polar Night) : talent signature de Torterra Solstice.
 * Fiche : docs/talents.md
 */
({
  name: "Polar Night",
  rating: 4.5,
  flags: {},

  /* La neige tombe et devient permanente (durée 0), même s'il neigeait déjà. */
  onStart(pokemon) {
    this.add("-activate", pokemon, "ability: Polar Night");
    pokemon.abilityState.solsticeEntry = true;
    this.field.setWeather("snow");
    pokemon.abilityState.solsticeEntry = false;
    if (this.field.weather === "snow") {
      this.field.weatherState.duration = 0;
      this.field.weatherState.source = pokemon;
    }
  },

  /* Seules la neige, les météos extrêmes et l'arrivée d'un Soleil Estival peuvent s'installer. */
  onAnySetWeather(target, source, weather) {
    if (source && source.abilityState.solsticeEntry) return;
    if (!["snow", "desolateland", "primordialsea", "deltastream"].includes(weather.id)) return false;
  },

  /* À la sortie, la neige s'arrête. */
  onEnd(pokemon) {
    if (this.field.weather !== "snow" || this.field.weatherState.source !== pokemon) return;
    for (const other of this.getAllActive()) {
      if (other !== pokemon && other.hasAbility("polarnight")) {
        this.field.weatherState.source = other;
        return;
      }
    }
    this.field.clearWeather();
  },

  /* Feu à 50 % pour tous, tant que la neige tombe. Un seul porteur agit par capacité : l'effet ne se cumule pas. */
  onAnyBasePowerPriority: 20,
  onAnyBasePower(basePower, source, target, move) {
    if (move.type !== "Fire" || move.category === "Status") return;
    if (this.field.weather !== "snow") return;
    if (!move.polarNightHolder) move.polarNightHolder = this.effectState.target;
    if (move.polarNightHolder === this.effectState.target) return this.chainModify(0.5);
  }
})
