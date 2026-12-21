"""Génère les pages du wiki à partir des fichiers de l'addon.

Usage : python .github/wiki.py <dossier du wiki>
Le wiki existe en français (à la racine) et en anglais (dans en/, avec son propre menu et son propre
pied de page). GitHub ne met pas le dossier dans l'adresse des pages : deux pages ne doivent donc
jamais porter le même nom, même dans deux dossiers différents.

Les pages générées commencent par une des MARQUES et sont réécrites à chaque fois. Les autres pages
du wiki ne sont jamais modifiées.
"""
import json
import re
import shutil
import struct
import sys
import unicodedata
import urllib.request
import zlib
from functools import cache
from pathlib import Path

VERSION_COBBLEMON = "1.8.4"
TEXTES_COBBLEMON = (
    f"https://gitlab.com/cable-mc/cobblemon/-/raw/{VERSION_COBBLEMON}"
    "/common/src/main/resources/assets/cobblemon/lang"
)
# Adresse complète : sur la page d'accueil, un chemin relatif ne mène pas au dossier du wiki.
ADRESSE = "https://github.com/matheo-1712/cobblemon-solstice/wiki"
MARQUES = (
    "<!-- Page générée automatiquement : les modifications faites ici seront perdues. -->",
    "<!-- Automatically generated page: changes made here will be lost. -->",
)
PAGE_PAR_DEFAUT = "Welcome to the "

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data/solstice"
IMAGES = RACINE / "media/wiki/pokemon"

# Les textures d'objets font 16 px : elles sont agrandies sans lissage pour rester nettes sur le wiki.
AGRANDISSEMENT = 8


class Langue:
    """Tout ce qui change d'une langue à l'autre. Les entrées {entre accolades} sont remplies à l'usage."""

    code: str  # fichier de langue de Minecraft
    nom: str
    dossier: str  # dossier des pages dans le wiki
    docs: str  # dossier des textes écrits à la main
    marque: str
    page_pokemon: str  # nom de la page d'un Pokémon
    pages: dict  # nom des pages communes
    stats: dict
    raretes: dict
    methodes: dict
    biomes: dict
    sites: dict  # sites de fouille, d'après leur table de loot (loot_table/fossils/<rareté>/<site>.json)
    autres_attaques: dict
    mots: dict

    def __init__(self):
        with urllib.request.urlopen(f"{TEXTES_COBBLEMON}/{self.code}.json", timeout=60) as reponse:
            tous = json.load(reponse)
        self.textes = tous | lire(RACINE / f"assets/solstice/lang/{self.code}.json")

    def get(self, cle, defaut=None):
        return self.textes.get(cle, defaut)

    def mot(self, cle, **valeurs):
        return self.mots[cle].format(**valeurs)

    def nombre(self, valeur):
        return f"{valeur:g}"


class Francais(Langue):
    code = "fr_fr"
    nom = "Français"
    dossier = "."
    docs = "docs"
    marque = MARQUES[0]
    page_pokemon = "{nom}"
    pages = {"accueil": "Home", "talents": "Talents", "attaques": "Attaques"}
    stats = {
        "hp": "PV",
        "attack": "Attaque",
        "defence": "Défense",
        "special_attack": "Attaque Spéciale",
        "special_defence": "Défense Spéciale",
        "speed": "Vitesse",
    }
    raretes = {
        "common": "Commun", "uncommon": "Peu commun", "rare": "Rare", "ultra-rare": "Ultra-rare", "boss": "Boss",
    }
    methodes = {
        "grounded": "Sauvage, au sol",
        "submerged": "Sauvage, sous l'eau",
        "surface": "Sauvage, à la surface de l'eau",
        "seafloor": "Sauvage, au fond de l'eau",
        "lavafloor": "Sauvage, dans la lave",
        "fishing": "Pêche",
    }
    biomes = {
        "minecraft:snowy_plains": "plaines enneigées",
        "minecraft:snowy_taiga": "taïga enneigée",
        "minecraft:snowy_slopes": "pentes enneigées",
        "minecraft:ice_spikes": "pics de glace",
        "minecraft:frozen_peaks": "pics gelés",
        "minecraft:grove": "bosquet",
        "minecraft:desert": "désert",
        "minecraft:savanna": "savane",
        "minecraft:savanna_plateau": "plateau de savane",
        "minecraft:badlands": "badlands",
        "minecraft:sunflower_plains": "plaines de tournesols",
        "minecraft:beach": "plage",
        "#cobblemon:is_warm_ocean": "océans chauds (récifs de corail)",
        "wythers:tropical_beach": "plage tropicale (Wythers)",
        "biomesoplenty:tropics": "tropiques (Biomes O' Plenty)",
    }
    sites = {
        "prehistoric_frozen_pond": "Étang gelé préhistorique",
        "prehistoric_frozen_spike": "Pic gelé préhistorique",
    }
    autres_attaques = {
        "egg": "Par reproduction", "tm": "Par CT", "tutor": "Par maître des capacités", "legacy": "Héritées",
    }
    mots = {
        "accueil": "Accueil",
        "presentation": "Cobblemon Solstice ajoute à Cobblemon des formes régionales inspirées des solstices.",
        "famille": "Famille {nom}",
        "nouveautes": "Nouveautés de combat",
        "combat": "Combat",
        "intro_talents": "Les talents inédits de Cobblemon Solstice.",
        "intro_attaques": "Les attaques inédites de Cobblemon Solstice.",
        "nom": "Nom", "effet": "Effet", "identifiant": "Identifiant",
        "type": "Type", "talent": "Talent", "talent_cache": "Talent caché",
        "pre_evolution": "Pré-évolution", "evolution": "Évolution",
        "au_niveau": "au niveau {niveau}", "condition": "condition particulière",
        "taille_poids": "Taille / Poids", "monture": "Monture", "oui": "Oui",
        "titre_stats": "Stats", "stat": "Stat", "base": "Base", "ev": "EV donnés", "total": "Total",
        "apparitions": "Apparitions", "methode": "Méthode", "rarete": "Rareté", "niveaux": "Niveaux",
        "poids": "Poids", "biomes": "Biomes", "intervalle": " à ",
        "chef": "Chef de horde ({methode})", "chef_alpha": "Chef de horde alpha ({methode})",
        "horde": "En horde ({methode})", "horde_alpha": "En horde alpha ({methode})",
        "par_fossile": "Par fossile",
        "ranime": "Ranimé à partir de {noms} dans une **Machine à fossiles**.",
        "deterrer": "À déterrer au pinceau dans les blocs suspects de ces sites de fouille :",
        "site": "Site de fouille", "rarete_site": "Rareté du site", "chance": "Chance par bloc",
        "pourcent": "{valeur} %",
        "titre_attaques": "Attaques", "evolution_attaque": "Évolution", "niveau": "Niveau", "attaque": "Attaque",
    }

    def nombre(self, valeur):
        return super().nombre(valeur).replace(".", ",")


class Anglais(Langue):
    code = "en_us"
    nom = "English"
    dossier = "en"
    docs = "docs/en"
    marque = MARQUES[1]
    # « Solstice » évite les doublons avec les pages françaises : Torterra a le même nom dans les deux langues.
    page_pokemon = "Solstice {nom}"
    pages = {"accueil": "English Wiki", "talents": "Abilities", "attaques": "Moves"}
    stats = {
        "hp": "HP",
        "attack": "Attack",
        "defence": "Defense",
        "special_attack": "Special Attack",
        "special_defence": "Special Defense",
        "speed": "Speed",
    }
    raretes = {
        "common": "Common", "uncommon": "Uncommon", "rare": "Rare", "ultra-rare": "Ultra-rare", "boss": "Boss",
    }
    methodes = {
        "grounded": "Wild, on the ground",
        "submerged": "Wild, underwater",
        "surface": "Wild, on the water surface",
        "seafloor": "Wild, on the seafloor",
        "lavafloor": "Wild, in lava",
        "fishing": "Fishing",
    }
    biomes = {
        "minecraft:snowy_plains": "snowy plains",
        "minecraft:snowy_taiga": "snowy taiga",
        "minecraft:snowy_slopes": "snowy slopes",
        "minecraft:ice_spikes": "ice spikes",
        "minecraft:frozen_peaks": "frozen peaks",
        "minecraft:grove": "grove",
        "minecraft:desert": "desert",
        "minecraft:savanna": "savanna",
        "minecraft:savanna_plateau": "savanna plateau",
        "minecraft:badlands": "badlands",
        "minecraft:sunflower_plains": "sunflower plains",
        "minecraft:beach": "beach",
        "#cobblemon:is_warm_ocean": "warm oceans (coral reefs)",
        "wythers:tropical_beach": "tropical beach (Wythers)",
        "biomesoplenty:tropics": "tropics (Biomes O' Plenty)",
    }
    sites = {
        "prehistoric_frozen_pond": "Prehistoric Frozen Pond",
        "prehistoric_frozen_spike": "Prehistoric Frozen Spike",
    }
    autres_attaques = {"egg": "Egg moves", "tm": "TM moves", "tutor": "Tutor moves", "legacy": "Legacy moves"}
    mots = {
        "accueil": "Home",
        "presentation": "Cobblemon Solstice adds regional forms inspired by the solstices to Cobblemon.",
        "famille": "{nom} family",
        "nouveautes": "New in battle",
        "combat": "Battle",
        "intro_talents": "The brand-new abilities of Cobblemon Solstice.",
        "intro_attaques": "The brand-new moves of Cobblemon Solstice.",
        "nom": "Name", "effet": "Effect", "identifiant": "Identifier",
        "type": "Type", "talent": "Ability", "talent_cache": "Hidden Ability",
        "pre_evolution": "Evolves from", "evolution": "Evolves into",
        "au_niveau": "at level {niveau}", "condition": "under a special condition",
        "taille_poids": "Height / Weight", "monture": "Rideable", "oui": "Yes",
        "titre_stats": "Stats", "stat": "Stat", "base": "Base", "ev": "EV yield", "total": "Total",
        "apparitions": "Spawns", "methode": "Method", "rarete": "Rarity", "niveaux": "Levels",
        "poids": "Weight", "biomes": "Biomes", "intervalle": " to ",
        "chef": "Herd leader ({methode})", "chef_alpha": "Alpha herd leader ({methode})",
        "horde": "In a herd ({methode})", "horde_alpha": "In an alpha herd ({methode})",
        "par_fossile": "From a fossil",
        "ranime": "Revived from the {noms} in a **Fossil Machine**.",
        "deterrer": "Brush the suspicious blocks of these dig sites to find it:",
        "site": "Dig site", "rarete_site": "Site rarity", "chance": "Chance per block",
        "pourcent": "{valeur}%",
        "titre_attaques": "Moves", "evolution_attaque": "Evolution", "niveau": "Level", "attaque": "Move",
    }


def lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def sans_accent(texte):
    return unicodedata.normalize("NFD", texte).encode("ascii", "ignore").lower()


def adresse(page):
    return f"{ADRESSE}/{page.replace(' ', '-')}"


class Pokemon:
    def __init__(self, espece, forme, lg):
        self.espece, self.forme = espece, forme
        self.nom = lg.get(f"cobblemon.species.{espece}.name", espece.capitalize())
        self.page = lg.page_pokemon.format(nom=self.nom)
        self.lien = f"[[{self.page}]]"
        self.avant = forme.get("preEvolution", "").split(" ")[0] or None


def pokemons(lg):
    trouves = {}
    for fichier in sorted((DATA / "species_additions").glob("*.json")):
        ajout = lire(fichier)
        espece = ajout["target"].split(":")[-1]
        for forme in ajout.get("forms", []):
            if "solstice" in forme.get("aspects", []):
                trouves[espece] = Pokemon(espece, forme, lg)
    ordre = [e.split(":")[-1].removesuffix("-solstice") for e in lire(DATA / "dexes/solstice.json")["entries"]]
    return dict(sorted(trouves.items(), key=lambda p: ordre.index(p[0]) if p[0] in ordre else len(ordre)))


def types(p, lg):
    ids = [p.forme.get("primaryType"), p.forme.get("secondaryType")]
    return " / ".join(lg.get(f"cobblemon.type.{t}", t) for t in ids if t)


def talent(identifiant, lg):
    nom = lg.get(f"cobblemon.ability.{identifiant}", identifiant)
    if (DATA / f"abilities/{identifiant}.js").exists():
        nom = f"**{nom}** ([[{lg.pages['talents']}]])"
    return nom


def attaque(identifiant, lg):
    nom = lg.get(f"cobblemon.move.{identifiant}", identifiant)
    if (DATA / f"moves/{identifiant}.js").exists():
        nom = f"**{nom}** ([[{lg.pages['attaques']}]])"
    return nom


def balise(p, fichier, largeur):
    return f'<img src="{ADRESSE}/images/{fichier}" alt="{p.nom}" width="{largeur}">'


def images(p):
    """<espèce>.png en premier, puis <espèce>_<variante>.png (shiny, alpha...)."""
    trouvees = [f for f in IMAGES.glob("*.png") if f.stem == p.espece or f.stem.startswith(p.espece + "_")]
    trouvees.sort(key=lambda f: (f.stem != p.espece, f.stem))
    if not trouvees:
        return ""
    titres = [f.stem[len(p.espece) + 1:].replace("_", " ").capitalize() or "Normal" for f in trouvees]
    balises = [balise(p, f.name, 300) for f in trouvees]
    return tableau(titres, [balises]) if len(balises) > 1 else balises[0] + "\n"


def tableau(entetes, lignes, centre=False):
    rangees = [entetes, [":---:" if centre else "---"] * len(entetes), *lignes]
    return "\n".join("| " + " | ".join(str(c) for c in r) + " |" for r in rangees) + "\n"


def evolution(evo, lg):
    for condition in evo.get("requirements", []):
        if condition.get("variant") == "level":
            return lg.mot("au_niveau", niveau=condition["minLevel"])
    return lg.mot("condition")


def fiche(p, tous, lg):
    f = p.forme
    lignes = [[f"**{lg.mot('type')}**", types(p, lg)]]
    normaux = [a for a in f.get("abilities", []) if not a.startswith("h:")]
    caches = [a[2:] for a in f.get("abilities", []) if a.startswith("h:")]
    if normaux:
        lignes.append([f"**{lg.mot('talent')}**", ", ".join(talent(a, lg) for a in normaux)])
    if caches:
        lignes.append([f"**{lg.mot('talent_cache')}**", ", ".join(talent(a, lg) for a in caches)])
    if p.avant in tous:
        lignes.append([f"**{lg.mot('pre_evolution')}**", tous[p.avant].lien])
    for evo in f.get("evolutions", []):
        suivant = tous.get(evo["result"].split(" ")[0])
        lignes.append([f"**{lg.mot('evolution')}**", f"{suivant.lien if suivant else evo['result']} {evolution(evo, lg)}"])
    if "height" in f and "weight" in f:
        lignes.append([f"**{lg.mot('taille_poids')}**", f"{lg.nombre(f['height'] / 10)} m / {lg.nombre(f['weight'] / 10)} kg"])
    if f.get("riding"):
        lignes.append([f"**{lg.mot('monture')}**", lg.mot("oui")])
    return tableau(["", ""], lignes)


def stats(p, lg):
    base = p.forme.get("baseStats")
    if not base:
        return ""
    ev = p.forme.get("evYield", {})
    lignes = [[nom, base[cle], f"+{ev[cle]}" if ev.get(cle) else "-"] for cle, nom in lg.stats.items()]
    lignes.append([f"**{lg.mot('total')}**", f"**{sum(base.values())}**", ""])
    return f"## {lg.mot('titre_stats')}\n\n" + tableau([lg.mot(c) for c in ("stat", "base", "ev")], lignes)


def biomes(liste, lg):
    noms = []
    for b in liste:
        if isinstance(b, dict):  # entrée optionnelle : {"id": ..., "required": false}
            b = b["id"]
        if b.startswith("#solstice:"):
            noms += biomes(lire(DATA / f"tags/worldgen/biome/{b.split(':')[1]}.json")["values"], lg)
        else:
            noms.append(lg.biomes.get(b, f"`{b}`"))
    return noms


def apparitions(p, lg):
    """Apparitions sauvages (spawn_pool_world), puis par fossile."""
    sauvages, fossile = apparitions_sauvages(p, lg), fossiles(p, lg)
    if not sauvages and not fossile:
        return ""
    return f"## {lg.mot('apparitions')}\n\n" + "\n".join(b for b in [sauvages, fossile] if b)


def apparitions_sauvages(p, lg):
    lignes = []
    for fichier in sorted((DATA / "spawn_pool_world").rglob("*.json")):
        contenu = lire(fichier)
        for s in contenu["spawns"] if contenu.get("enabled", True) else []:
            lieux = ", ".join(biomes(s.get("condition", {}).get("biomes", []), lg))
            methode = s.get("spawnablePositionType", "grounded")
            methode = lg.methodes.get(methode, methode)
            rarete = lg.raretes.get(s["bucket"], s["bucket"])
            # Une horde n'a pas de « pokemon » : ses membres sont dans « herdablePokemon ».
            membres = s.get("herdablePokemon", [s])
            for m in membres:
                if m.get("pokemon", "").split(" ")[:2] != [p.espece, "solstice"]:
                    continue
                niveau_horde = s.get("level", s.get("levelRange"))
                niveaux = niveau_horde if m.get("isLeader") else m.get("levelRange", niveau_horde)
                niveaux = str(niveaux).replace("-", lg.mot("intervalle"))
                alpha = any("alpha=true" in x.get("pokemon", "") for x in membres)
                if m is s:
                    texte = methode
                else:
                    role = ("chef" if m.get("isLeader") else "horde") + ("_alpha" if alpha else "")
                    texte = lg.mot(role, methode=methode[0].lower() + methode[1:])
                lignes.append([texte, rarete, niveaux, lg.nombre(s["weight"]), lieux])
    if not lignes:
        return ""
    return tableau([lg.mot(c) for c in ("methode", "rarete", "niveaux", "poids", "biomes")], lignes)


def objet(o, lg):
    """Nom d'un objet de recette : un identifiant, ou un objet marqué {"solstice": ...} pour une variante Solstice."""
    if isinstance(o, str):
        return lg.get("item." + o.replace(":", "."), f"`{o}`")
    variante = o.get("components", {}).get("minecraft:custom_data", {}).get("solstice")
    if variante:
        return lg.get(f"item.solstice.{variante}_solstice", f"`{variante}`")
    return objet(o["items"], lg)


def ressource(identifiant, dossier, extension):
    """« solstice:item/x » -> assets/solstice/<dossier>/item/x<extension>."""
    espace, chemin = identifiant.split(":") if ":" in identifiant else ("minecraft", identifiant)
    return RACINE / "assets" / espace / dossier / (chemin + extension)


def texture(item, modele_perso):
    """La texture d'un objet : celle du modèle choisi par custom_model_data, sinon celle de l'objet."""
    espace, nom = item.split(":")
    fichier = ressource(f"{espace}:item/{nom}", "models", ".json")
    if not fichier.exists():
        return None
    modele = lire(fichier)
    for o in modele.get("overrides", []):
        if o.get("predicate", {}).get("custom_model_data") == modele_perso:
            fichier = ressource(o["model"], "models", ".json")
            modele = lire(fichier) if fichier.exists() else modele
            break
    calque = modele.get("textures", {}).get("layer0")
    image = calque and ressource(calque, "textures", ".png")
    return image if image and image.exists() else None


@cache
def objets_solstice():
    """Les objets marqués {solstice: "<variante>"} posés par les tables de loot de l'addon.

    Renvoie {variante: {"item", "texture", "sites": [(site, rareté, chance en %)]}}.
    """
    trouves = {}
    for fichier in sorted(RACINE.glob("data/*/loot_table/**/*.json")):
        table = lire(fichier)
        for pool in table.get("pools", []):
            total = sum(e.get("weight", 1) for e in pool.get("entries", []))
            for e in pool.get("entries", []):
                fonctions = {f["function"].split(":")[-1]: f for f in e.get("functions", [])}
                marque = re.search(r'solstice:\s*"([^"]+)"', fonctions.get("set_custom_data", {}).get("tag", ""))
                if not marque:
                    continue
                modele_perso = fonctions.get("set_custom_model_data", {}).get("value")
                infos = trouves.setdefault(
                    marque[1], {"item": e["name"], "texture": texture(e["name"], modele_perso), "sites": []}
                )
                rarete = fichier.parent.name if fichier.parent.parent.name == "fossils" else ""
                chance = 100 * e.get("weight", 1) / total
                infos["sites"].append((fichier.stem, rarete, chance))
    return trouves


def nom_image_objet(variante):
    return f"objet_{variante}_solstice.png"


def fossiles(p, lg):
    """Les recettes de data/solstice/fossils/ qui ramènent ce Pokémon à la vie, et où trouver leurs fossiles."""
    blocs = []
    for fichier in sorted((DATA / "fossils").glob("*.json")) if (DATA / "fossils").exists() else []:
        contenu = lire(fichier)
        if contenu["result"].split(" ")[:2] != [p.espece, "solstice"]:
            continue
        noms = " + ".join(f"**{objet(o, lg)}**" for o in contenu["fossils"])
        bloc = f"### {lg.mot('par_fossile')}\n\n{lg.mot('ranime', noms=noms)}\n"
        for o in contenu["fossils"]:
            variante = o.get("components", {}).get("minecraft:custom_data", {}).get("solstice") if isinstance(o, dict) else None
            infos = objets_solstice().get(variante)
            if not infos:
                continue
            nom = objet(o, lg)
            entete = f"\n#### {nom}\n\n"
            if infos["texture"]:
                entete += f'<img src="{ADRESSE}/images/{nom_image_objet(variante)}" alt="{nom}" width="64">\n\n'
            description = lg.get(f"item.solstice.{variante}_solstice.desc")
            if description:
                entete += f"> {description}\n\n"
            lignes = [
                [
                    lg.sites.get(site, f"`{site}`"),
                    lg.raretes.get(rarete, rarete) or "-",
                    lg.mot("pourcent", valeur=lg.nombre(round(chance, 1))),
                ]
                for site, rarete, chance in infos["sites"]
            ]
            bloc += entete + lg.mot("deterrer") + "\n\n"
            bloc += tableau([lg.mot(c) for c in ("site", "rarete_site", "chance")], lignes)
        blocs.append(bloc)
    return "\n".join(blocs)


def png_agrandi(source, facteur):
    """Agrandit un PNG 8 bits par canal, pixel par pixel (sans lissage). None si le format n'est pas géré."""
    donnees = source.read_bytes()
    morceaux, i = [], 8
    while i < len(donnees):
        taille, sorte = struct.unpack(">I4s", donnees[i:i + 8])
        morceaux.append((sorte, donnees[i + 8:i + 8 + taille]))
        i += 12 + taille
    largeur, hauteur, profondeur, couleur, _, _, entrelace = struct.unpack(">IIBBBBB", morceaux[0][1])
    canaux = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}.get(couleur)
    if profondeur != 8 or entrelace or not canaux:
        return None
    brut = zlib.decompress(b"".join(d for s, d in morceaux if s == b"IDAT"))
    ligne, precedente, lignes = largeur * canaux, bytearray(largeur * canaux), []
    for y in range(hauteur):
        filtre, l = brut[y * (ligne + 1)], bytearray(brut[y * (ligne + 1) + 1:(y + 1) * (ligne + 1)])
        for x in range(ligne):
            a = l[x - canaux] if x >= canaux else 0
            b, c = precedente[x], precedente[x - canaux] if x >= canaux else 0
            if filtre == 1:
                l[x] = (l[x] + a) & 255
            elif filtre == 2:
                l[x] = (l[x] + b) & 255
            elif filtre == 3:
                l[x] = (l[x] + (a + b) // 2) & 255
            elif filtre == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                l[x] = (l[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        lignes.append(l)
        precedente = l
    sortie = bytearray()
    for l in lignes:
        large = b"".join(bytes(l[x:x + canaux]) * facteur for x in range(0, ligne, canaux))
        sortie += (b"\x00" + large) * facteur
    entete = struct.pack(">IIBBBBB", largeur * facteur, hauteur * facteur, 8, couleur, 0, 0, 0)
    gardes = [(b"IHDR", entete)] + [(s, d) for s, d in morceaux if s in (b"PLTE", b"tRNS")]
    gardes += [(b"IDAT", zlib.compress(bytes(sortie), 9)), (b"IEND", b"")]
    png = b"\x89PNG\r\n\x1a\n"
    for sorte, d in gardes:
        png += struct.pack(">I", len(d)) + sorte + d + struct.pack(">I", zlib.crc32(sorte + d))
    return png


def attaques(p, tous, lg):
    niveaux, autres = [], {cle: [] for cle in lg.autres_attaques}
    for evo in tous[p.avant].forme.get("evolutions", []) if p.avant in tous else []:
        if evo["result"].split(" ")[0] == p.espece:
            niveaux += [[lg.mot("evolution_attaque"), attaque(m, lg)] for m in evo.get("learnableMoves", [])]
    par_niveau = []
    for entree in p.forme.get("moves", []):
        source, identifiant = entree.split(":")
        if source.isdigit():
            par_niveau.append((int(source), attaque(identifiant, lg)))
        else:
            autres.setdefault(source, []).append(attaque(identifiant, lg))
    niveaux += [[n, nom] for n, nom in sorted(par_niveau, key=lambda a: a[0])]
    if not niveaux and not any(autres.values()):
        return ""
    page = f"## {lg.mot('titre_attaques')}\n\n" + tableau([lg.mot("niveau"), lg.mot("attaque")], niveaux)
    for source, noms in autres.items():
        if noms:
            titre = lg.autres_attaques.get(source, source)
            page += f"\n<details>\n<summary>{titre} ({len(noms)})</summary>\n\n{', '.join(sorted(noms, key=sans_accent))}\n\n</details>\n"
    return page


def page_pokemon(p, tous, lg):
    description = lg.get(f"solstice.species.{p.espece}-solstice.desc", "TODO")
    blocs = [
        "" if description.startswith("TODO") else f"> {description}\n",
        images(p),
        fiche(p, tous, lg),
        stats(p, lg),
        apparitions(p, lg),
        attaques(p, tous, lg),
    ]
    return "\n".join(b for b in blocs if b)


def familles(tous):
    groupes = {}
    for p in tous.values():
        premier = p
        while premier.avant in tous:
            premier = tous[premier.avant]
        groupes.setdefault(premier.nom, []).append(p)
    return groupes


def vignette(p):
    """Le modèle du Pokémon, cliquable vers sa page."""
    if not (IMAGES / f"{p.espece}.png").exists():
        return ""
    return f'<a href="{adresse(p.page)}">{balise(p, f"{p.espece}.png", 200)}</a>'


def details_docs(cle, lg):
    """Les sections du fichier de docs/ de cette page, sans le titre, le tableau du haut ni « Ajouter … »
    (réservé aux développeurs). Le fichier porte le nom de la page, en minuscules."""
    texte = (RACINE / lg.docs / f"{lg.pages[cle].lower()}.md").read_text(encoding="utf-8")
    texte = re.sub(r"\n## Ajouter .*", "\n", texte, flags=re.S)
    debut = texte.find("\n## ")
    texte = texte[debut + 1:] if debut >= 0 else ""
    for page in lg.pages.values():
        texte = texte.replace(f"]({page.lower()}.md", f"]({adresse(page)}")
    return texte.strip() + "\n"


def page_combat(dossier, prefixe, cle, porteurs, tous, lg):
    """Tableau Nom | Effet | Identifiant | Pokémon, puis le détail de chaque entrée tiré de docs/."""
    lignes = []
    for script in (DATA / dossier).glob("*.js"):
        identifiant = script.stem
        nom = lg.get(f"cobblemon.{prefixe}.{identifiant}", identifiant)
        effet = lg.get(f"cobblemon.{prefixe}.{identifiant}.desc", "")
        liens = ", ".join(p.lien for p in tous.values() if porteurs(p, identifiant)) or "-"
        lignes.append([f"**{nom}**", effet, f"`{identifiant}`", liens])
    lignes.sort(key=lambda l: sans_accent(l[0]))
    entetes = [lg.mot("nom"), lg.mot("effet"), lg.mot("identifiant"), "Pokémon"]
    page = f"{lg.mot(f'intro_{cle}')}\n\n" + tableau(entetes, lignes) if lignes else ""
    details = details_docs(cle, lg)
    return page + ("\n" + details if details.strip() else "")


def a_le_talent(p, identifiant):
    return any(a.removeprefix("h:") == identifiant for a in p.forme.get("abilities", []))


def a_l_attaque(p, identifiant):
    return any(m.split(":")[-1] == identifiant for m in p.forme.get("moves", []))


def pages_langue(lg):
    """{clé: (nom de la page, contenu)}. Une page et sa traduction ont la même clé."""
    tous = pokemons(lg)
    pages = {p.espece: (p.page, page_pokemon(p, tous, lg)) for p in tous.values()}
    pages["talents"] = (lg.pages["talents"], page_combat("abilities", "ability", "talents", a_le_talent, tous, lg))
    pages["attaques"] = (lg.pages["attaques"], page_combat("moves", "move", "attaques", a_l_attaque, tous, lg))

    combat = f"- [[{lg.pages['talents']}]]\n- [[{lg.pages['attaques']}]]\n"
    accueil = lg.mot("presentation") + "\n"
    for nom, membres in familles(tous).items():
        accueil += f"\n## {lg.mot('famille', nom=nom)}\n\n" + tableau(
            [p.lien for p in membres], [[vignette(p) for p in membres], [types(p, lg) for p in membres]], centre=True
        )
    pages["accueil"] = (lg.pages["accueil"], accueil + f"\n## {lg.mot('nouveautes')}\n\n{combat}")
    return pages


def menu(lg, pages):
    # « pages » suit déjà l'ordre du Pokédex Solstice.
    texte = f"[[{lg.mot('accueil')}|{lg.pages['accueil']}]]\n\n**Pokémon**\n\n"
    texte += "".join(f"- [[{nom}]]\n" for cle, (nom, _) in pages.items() if cle not in lg.pages)
    return texte + f"\n**{lg.mot('combat')}**\n\n- [[{lg.pages['talents']}]]\n- [[{lg.pages['attaques']}]]\n"


def choix_langue(cle, lg, wikis):
    """« Français · English » : la langue de la page en gras, et un lien vers la même page dans les autres."""
    choix = [f"**{l.nom}**" if l is lg else f"[{l.nom}]({adresse(pages[cle][0])})" for l, pages in wikis.items()]
    return " · ".join(choix) + "\n\n"


def main(wiki):
    wikis = {lg: pages_langue(lg) for lg in (Francais(), Anglais())}

    fichiers = {}
    for lg, pages in wikis.items():
        contenus = {nom: choix_langue(cle, lg, wikis) + contenu for cle, (nom, contenu) in pages.items()}
        contenus["_Sidebar"] = choix_langue("accueil", lg, wikis) + menu(lg, pages)
        # Pied de page commun à tous les wikis de L'Antre des Loutres.
        contenus["_Footer"] = (RACINE / lg.docs / "footer.md").read_text(encoding="utf-8")
        for nom, contenu in contenus.items():
            fichiers[wiki / lg.dossier / (nom.replace(" ", "-") + ".md")] = f"{lg.marque}\n\n{contenu}"

    noms = [f.name.lower() for f in fichiers if not f.name.startswith("_")]
    doublons = sorted({n for n in noms if noms.count(n) > 1})
    if doublons:
        sys.exit(f"Pages du même nom dans deux langues, GitHub n'en montrerait qu'une : {', '.join(doublons)}")

    for ancien in wiki.rglob("*.md"):
        if ancien not in fichiers and ancien.read_text(encoding="utf-8").startswith(MARQUES):
            ancien.unlink()
    for cible, contenu in fichiers.items():
        nom = cible.relative_to(wiki).as_posix()
        actuel = cible.read_text(encoding="utf-8") if cible.exists() else ""
        if actuel and not actuel.startswith((*MARQUES, PAGE_PAR_DEFAUT)):
            print(f"{nom} : écrite à la main, laissée telle quelle")
            continue
        cible.parent.mkdir(exist_ok=True)
        cible.write_text(contenu, encoding="utf-8", newline="\n")
        print(f"{nom} : générée")

    dossier = wiki / "images"
    shutil.rmtree(dossier, ignore_errors=True)
    dossier.mkdir()
    for image in sorted(IMAGES.glob("*.png")):
        shutil.copy(image, dossier)
    for variante, infos in objets_solstice().items():
        if infos["texture"]:
            agrandie = png_agrandi(infos["texture"], AGRANDISSEMENT)
            cible = dossier / nom_image_objet(variante)
            cible.write_bytes(agrandie) if agrandie else shutil.copy(infos["texture"], cible)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
