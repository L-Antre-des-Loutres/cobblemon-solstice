/*
 * Hibernation : talent signature de Monaflèmit Solstice.
 * Il dort sous la neige, somnole (un tour sur deux) sans météo favorable, et s'éveille au soleil.
 * C'est le prix de ses stats très élevées, comme Absentéisme. Fiche : docs/talents.md
 */
({
  name: "Hibernation",
  rating: -1,
  flags: { failroleplay: 1, noreceiver: 1, noentrain: 1, notrace: 1, failskillswap: 1 },

  /* Vérifié après chaque action et à chaque fin de tour : il suit ainsi tous les changements de météo. */
  onUpdate(pokemon) {
    if (!pokemon.hp) return;
    const weather = pokemon.effectiveWeather();
    if (["snow", "hail"].includes(weather)) {
      if (pokemon.status !== "slp") {
        /* Comme Repos, ce sommeil remplace une autre altération de statut. Champ Brumeux et Champ Électrifié l'empêchent. */
        if (!pokemon.setStatus("slp", pokemon, this.dex.abilities.get("hibernation"))) return;
        this.add("-activate", pokemon, "ability: Hibernation");
      }
      pokemon.statusState.solsticeHibernation = true;
      /* Le compteur repart sans cesse : il ne se réveille pas tant qu'il neige. */
      pokemon.statusState.time = 3;
      pokemon.abilityState.solsticeDrowsy = false;
      return;
    }
    if (pokemon.status !== "slp") return;
    const sunny = ["sunnyday", "desolateland"].includes(weather);
    if (sunny || pokemon.statusState.solsticeHibernation) pokemon.cureStatus();
  },

  /* Au soleil, rien ne peut l'endormir, pas même Repos. */
  onSetStatus(status, target, source, effect) {
    if (status.id !== "slp" || !["sunnyday", "desolateland"].includes(target.effectiveWeather())) return;
    if (effect && effect.status) this.add("-immune", target, "[from] ability: Hibernation");
    return false;
  },

  onTryAddVolatile(status, target) {
    if (status.id !== "yawn" || !["sunnyday", "desolateland"].includes(target.effectiveWeather())) return;
    this.add("-immune", target, "[from] ability: Hibernation");
    return null;
  },

  /* Sans soleil, il n'agit qu'un tour sur deux. Endormi, il peut toujours utiliser Blabla Dodo et Ronflement. */
  onBeforeMovePriority: 9,
  onBeforeMove(pokemon) {
    if (pokemon.status === "slp") return;
    const sunny = ["sunnyday", "desolateland"].includes(pokemon.effectiveWeather());
    const drowsy = !!pokemon.abilityState.solsticeDrowsy;
    pokemon.abilityState.solsticeDrowsy = !sunny && !drowsy;
    if (sunny || !drowsy) return;
    this.add("cant", pokemon, "ability: Hibernation");
    return false;
  }
})
