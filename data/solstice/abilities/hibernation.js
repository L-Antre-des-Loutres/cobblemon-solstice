/*
 * Hibernation : talent signature de Monaflèmit Solstice.
 * Il dort sous la neige et gagne 1 énergie par tour de sommeil, 4 au maximum. Réveillé, il en dépense 1 par tour pour
 * agir à chaque tour avec 30 % de puissance en plus, et rien ne peut l'endormir tant qu'il lui en reste. Sans énergie, il somnole : un tour sur deux, même au soleil.
 * Le plein d'énergie, la fin de la neige, le soleil ou un coup super efficace le réveillent. Fiche : docs/talents.md
 */
({
  name: "Hibernation",
  rating: 1,
  flags: { failroleplay: 1, noreceiver: 1, noentrain: 1, notrace: 1, failskillswap: 1 },

  /* À son entrée, il retrouve l'énergie qu'il avait en sortant. Tout le reste repart de zéro. */
  onStart(pokemon) {
    pokemon.abilityState.solsticeEnergy = pokemon.abilityState.solsticeEnergy || 0;
    pokemon.abilityState.solsticeDrowsy = false;
    pokemon.abilityState.solsticeSlept = false;
    pokemon.abilityState.solsticeWoken = pokemon.abilityState.solsticeEnergy > 0;
    pokemon.abilityState.solsticeBoosted = false;
  },

  /* Vérifié après chaque action et à chaque fin de tour : il suit ainsi tous les changements de météo. */
  onUpdate(pokemon) {
    if (!pokemon.hp) return;
    const state = pokemon.abilityState;
    const weather = pokemon.effectiveWeather();
    if (["snow", "hail"].includes(weather)) {
      /* Debout avec de l'énergie, il ne s'endort pas avant d'avoir tout dépensé. Endormi, il continue jusqu'au plein ou à un réveil. */
      const hibernating = pokemon.status === "slp" && pokemon.statusState.solsticeHibernation;
      if (state.solsticeEnergy > 0 && (!hibernating || state.solsticeWoken || state.solsticeEnergy >= 4)) {
        if (pokemon.status === "slp") pokemon.cureStatus();
        return;
      }
      state.solsticeWoken = false;
      if (pokemon.status !== "slp") {
        /* Comme Repos, ce sommeil remplace une autre altération de statut. Champ Brumeux et Champ Électrifié l'empêchent. */
        const hibernation = this.dex.abilities.get("hibernation");
        if (!pokemon.setStatus("slp", pokemon, hibernation)) return;
        /* Une baie peut l'avoir réveillé aussitôt : il se rendort. */
        if (pokemon.status !== "slp" && !pokemon.setStatus("slp", pokemon, hibernation)) return;
        this.add("-activate", pokemon, "hibernation");
      }
      pokemon.statusState.solsticeHibernation = true;
      /* Le compteur repart sans cesse : tant qu'il neige, c'est l'énergie qui décide de son réveil. */
      pokemon.statusState.time = 3;
      state.solsticeDrowsy = false;
      return;
    }
    state.solsticeWoken = false;
    if (pokemon.status !== "slp") return;
    const sunny = ["sunnyday", "desolateland"].includes(weather);
    if (sunny || pokemon.statusState.solsticeHibernation) pokemon.cureStatus();
  },

  /* Un coup super efficace le réveille sous la neige, seulement s'il a de l'énergie à dépenser. */
  onDamagingHit(damage, target, source, move) {
    const state = target.abilityState;
    if (!target.hp || state.solsticeWoken || !(state.solsticeEnergy > 0 || state.solsticeSlept)) return;
    if (!["snow", "hail"].includes(target.effectiveWeather()) || target.getMoveHitData(move).typeMod <= 0) return;
    state.solsticeWoken = true;
    if (state.solsticeSlept) this.singleEvent("Residual", this.dex.abilities.get("hibernation"), state, target);
    if (target.status === "slp") target.cureStatus();
  },

  /* Au soleil, ou tant qu'il a de l'énergie, rien ne peut l'endormir, pas même Repos. */
  onSetStatus(status, target, source, effect) {
    if (status.id !== "slp") return;
    if (!(target.abilityState.solsticeEnergy > 0) && !["sunnyday", "desolateland"].includes(target.effectiveWeather())) return;
    if (effect && effect.status) this.add("-immune", target, "[from] ability: Hibernation");
    return false;
  },

  onTryAddVolatile(status, target) {
    if (status.id !== "yawn") return;
    if (!(target.abilityState.solsticeEnergy > 0) && !["sunnyday", "desolateland"].includes(target.effectiveWeather())) return;
    this.add("-immune", target, "[from] ability: Hibernation");
    return null;
  },

  /* Avant le sommeil (priorité 10) : on note qu'il passe ce tour à dormir. Blabla Dodo et Ronflement ne rechargent pas. */
  onBeforeMovePriority: 11,
  onBeforeMove(pokemon, target, move) {
    const state = pokemon.abilityState;
    state.solsticeBoosted = false;
    if (pokemon.status === "slp") {
      state.solsticeSlept = !!pokemon.statusState.solsticeHibernation && !move.sleepUsable;
      return;
    }
    if (state.solsticeEnergy > 0) {
      state.solsticeEnergy -= 1;
      state.solsticeBoosted = true;
      /* Sa réserve vidée, il passe le tour suivant à somnoler. */
      state.solsticeDrowsy = state.solsticeEnergy === 0;
      return;
    }
    const drowsy = !!state.solsticeDrowsy;
    state.solsticeDrowsy = !drowsy;
    if (!drowsy) return;
    this.add("cant", pokemon, "ability: Hibernation");
    return false;
  },

  /* +30 % sur les attaques lancées en dépensant de l'énergie. */
  onBasePowerPriority: 21,
  onBasePower(basePower, attacker) {
    if (attacker.abilityState.solsticeBoosted) return this.chainModify([5325, 4096]);
  },

  /* L'énergie du tour de sommeil arrive à la fin du tour, ou dès qu'un coup le réveille. À 4, il se réveille seul. */
  onResidualOrder: 28,
  onResidual(pokemon) {
    const state = pokemon.abilityState;
    if (!state.solsticeSlept || !pokemon.hp) return;
    state.solsticeSlept = false;
    if (state.solsticeEnergy >= 4) return;
    state.solsticeEnergy += 1;
    this.add("-activate", pokemon, "hibernation" + state.solsticeEnergy);
    if (state.solsticeEnergy < 4) return;
    state.solsticeWoken = true;
    if (pokemon.status === "slp") pokemon.cureStatus();
  }
})
