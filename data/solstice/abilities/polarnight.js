/*
 * Nuit Polaire (Polar Night) : talent signature de Torterra Solstice.
 * Fiche : docs/talents.md
 * Attention : pas de commentaire sur une ligne avec deux barres obliques, Cobblemon
 * met le script sur une seule ligne et tout ce qui suit serait ignoré.
 */
{
  name: "Polar Night",
  rating: 4.5,
  flags: {},

  /* La neige tombe et devient permanente (durée 0), même s'il neigeait déjà. */
  onStart(pokemon) {
    this.add("-activate", pokemon, "ability: Polar Night");
    this.field.setWeather("snow");
    if (this.field.weather === "snow") {
      this.field.weatherState.duration = 0;
      this.field.weatherState.source = pokemon;
    }
  },

  /* Seules la neige et les météos extrêmes peuvent s'installer. */
  onAnySetWeather(target, source, weather) {
    if (!["snow", "desolateland", "primordialsea", "deltastream"].includes(weather.id)) return false;
  },

  /* À la sortie, la neige s'arrête ou passe à un autre Nuit Polaire (comme Terre Finale). */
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

  /* Feu à 50 % pour tous. Un seul porteur agit par capacité : l'effet ne se cumule pas. */
  onAnyBasePowerPriority: 20,
  onAnyBasePower(basePower, source, target, move) {
    if (move.type !== "Fire" || move.category === "Status") return;
    if (!move.polarNightHolder) move.polarNightHolder = this.effectState.target;
    if (move.polarNightHolder === this.effectState.target) return this.chainModify(0.5);
  },

  /* Sous la neige, les capacités prioritaires qui visent un adversaire échouent. */
  onAnyTryMove(user, target, move) {
    if (!this.field.isWeather("snow") || move.priority <= 0.1) return;
    if (move.target === "foeSide" || move.target === "all") return;
    if (!target || target.isAlly(user)) return;
    this.attrLastMove("[still]");
    this.add("cant", user, "ability: Polar Night", move);
    return false;
  }
}
