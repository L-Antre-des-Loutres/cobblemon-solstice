"""Génère les pages du wiki à partir des fichiers de l'addon.

Usage : python .github/wiki.py <dossier du wiki>
Les pages générées commencent par MARQUE et sont réécrites à chaque fois. Les autres pages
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
    "/common/src/main/resources/assets/cobblemon/lang/fr_fr.json"
)
# Adresse complète : sur la page d'accueil, un chemin relatif ne mène pas au dossier du wiki.
ADRESSE = "https://github.com/matheo-1712/cobblemon-solstice/wiki"
MARQUE = "<!-- Page générée automatiquement : les modifications faites ici seront perdues. -->\n\n"
PAGE_PAR_DEFAUT = "Welcome to the "

RACINE = Path(__file__).resolve().parent.parent
DATA = RACINE / "data/solstice"
IMAGES = RACINE / "media/wiki/pokemon"

STATS = {
    "hp": "PV",
    "attack": "Attaque",
    "defence": "Défense",
    "special_attack": "Attaque Spéciale",
    "special_defence": "Défense Spéciale",
    "speed": "Vitesse",
}
RARETES = {"common": "Commun", "uncommon": "Peu commun", "rare": "Rare", "ultra-rare": "Ultra-rare", "boss": "Boss"}
METHODES = {
    "grounded": "Sauvage, au sol",
    "submerged": "Sauvage, sous l'eau",
    "surface": "Sauvage, à la surface de l'eau",
    "seafloor": "Sauvage, au fond de l'eau",
    "lavafloor": "Sauvage, dans la lave",
    "fishing": "Pêche",
}
BIOMES = {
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
# Sites de fouille de Cobblemon, d'après le nom de leur table de loot (loot_table/fossils/<rareté>/<site>.json).
SITES = {
    "prehistoric_frozen_pond": "Étang gelé préhistorique",
    "prehistoric_frozen_spike": "Pic gelé préhistorique",
}
# Les textures d'objets font 16 px : elles sont agrandies sans lissage pour rester nettes sur le wiki.
AGRANDISSEMENT = 8
AUTRES_ATTAQUES = {"egg": "Par reproduction", "tm": "Par CT", "tutor": "Par maître des capacités", "legacy": "Héritées"}


def lire(chemin):
    return json.loads(chemin.read_text(encoding="utf-8"))


def textes():
    with urllib.request.urlopen(TEXTES_COBBLEMON, timeout=60) as reponse:
        tous = json.load(reponse)
    return tous | lire(RACINE / "assets/solstice/lang/fr_fr.json")


def sans_accent(texte):
    return unicodedata.normalize("NFD", texte).encode("ascii", "ignore").lower()


def nombre(valeur):
    return f"{valeur:g}".replace(".", ",")


class Pokemon:
    def __init__(self, espece, forme, txt):
        self.espece, self.forme = espece, forme
        self.nom = txt.get(f"cobblemon.species.{espece}.name", espece.capitalize())
        self.lien = f"[[{self.nom}]]"
        self.avant = forme.get("preEvolution", "").split(" ")[0] or None


def pokemons(txt):
    trouves = {}
    for fichier in sorted((DATA / "species_additions").glob("*.json")):
        ajout = lire(fichier)
        espece = ajout["target"].split(":")[-1]
        for forme in ajout.get("forms", []):
            if "solstice" in forme.get("aspects", []):
                trouves[espece] = Pokemon(espece, forme, txt)
    ordre = [e.split(":")[-1].removesuffix("-solstice") for e in lire(DATA / "dexes/solstice.json")["entries"]]
    return dict(sorted(trouves.items(), key=lambda p: ordre.index(p[0]) if p[0] in ordre else len(ordre)))


def types(p, txt):
    ids = [p.forme.get("primaryType"), p.forme.get("secondaryType")]
    return " / ".join(txt.get(f"cobblemon.type.{t}", t) for t in ids if t)


def talent(identifiant, txt):
    nom = txt.get(f"cobblemon.ability.{identifiant}", identifiant)
    if (DATA / f"abilities/{identifiant}.js").exists():
        nom = f"**{nom}** ([[Talents]])"
    return nom


def attaque(identifiant, txt):
    nom = txt.get(f"cobblemon.move.{identifiant}", identifiant)
    if (DATA / f"moves/{identifiant}.js").exists():
        nom = f"**{nom}** ([[Attaques]])"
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


def evolution(evo):
    for condition in evo.get("requirements", []):
        if condition.get("variant") == "level":
            return f"au niveau {condition['minLevel']}"
    return "condition particulière"


def fiche(p, tous, txt):
    f = p.forme
    lignes = [["**Type**", types(p, txt)]]
    normaux = [a for a in f.get("abilities", []) if not a.startswith("h:")]
    caches = [a[2:] for a in f.get("abilities", []) if a.startswith("h:")]
    if normaux:
        lignes.append(["**Talent**", ", ".join(talent(a, txt) for a in normaux)])
    if caches:
        lignes.append(["**Talent caché**", ", ".join(talent(a, txt) for a in caches)])
    if p.avant in tous:
        lignes.append(["**Pré-évolution**", tous[p.avant].lien])
    for evo in f.get("evolutions", []):
        suivant = tous.get(evo["result"].split(" ")[0])
        lignes.append(["**Évolution**", f"{suivant.lien if suivant else evo['result']} {evolution(evo)}"])
    if "height" in f and "weight" in f:
        lignes.append(["**Taille / Poids**", f"{nombre(f['height'] / 10)} m / {nombre(f['weight'] / 10)} kg"])
    if f.get("riding"):
        lignes.append(["**Monture**", "Oui"])
    return tableau(["", ""], lignes)


def stats(p):
    base = p.forme.get("baseStats")
    if not base:
        return ""
    ev = p.forme.get("evYield", {})
    lignes = [[nom, base[cle], f"+{ev[cle]}" if ev.get(cle) else "-"] for cle, nom in STATS.items()]
    lignes.append(["**Total**", f"**{sum(base.values())}**", ""])
    return "## Stats\n\n" + tableau(["Stat", "Base", "EV donnés"], lignes)


def biomes(liste):
    noms = []
    for b in liste:
        if isinstance(b, dict):  # entrée optionnelle : {"id": ..., "required": false}
            b = b["id"]
        if b.startswith("#solstice:"):
            noms += biomes(lire(DATA / f"tags/worldgen/biome/{b.split(':')[1]}.json")["values"])
        else:
            noms.append(BIOMES.get(b, f"`{b}`"))
    return noms


def apparitions(p, txt):
    """Apparitions sauvages (spawn_pool_world), puis par fossile."""
    sauvages, fossile = apparitions_sauvages(p), fossiles(p, txt)
    if not sauvages and not fossile:
        return ""
    return "## Apparitions\n\n" + "\n".join(b for b in [sauvages, fossile] if b)


def apparitions_sauvages(p):
    lignes = []
    for fichier in sorted((DATA / "spawn_pool_world").rglob("*.json")):
        contenu = lire(fichier)
        for s in contenu["spawns"] if contenu.get("enabled", True) else []:
            lieux = ", ".join(biomes(s.get("condition", {}).get("biomes", [])))
            methode = s.get("spawnablePositionType", "grounded")
            methode = METHODES.get(methode, methode)
            rarete = RARETES.get(s["bucket"], s["bucket"])
            # Une horde n'a pas de « pokemon » : ses membres sont dans « herdablePokemon ».
            membres = s.get("herdablePokemon", [s])
            for m in membres:
                if m.get("pokemon", "").split(" ")[:2] != [p.espece, "solstice"]:
                    continue
                niveau_horde = s.get("level", s.get("levelRange"))
                niveaux = niveau_horde if m.get("isLeader") else m.get("levelRange", niveau_horde)
                niveaux = str(niveaux).replace("-", " à ")
                alpha = any("alpha=true" in x.get("pokemon", "") for x in membres)
                if m is s:
                    texte = methode
                elif m.get("isLeader"):
                    texte = f"Chef de horde{' alpha' if alpha else ''} ({methode[0].lower()}{methode[1:]})"
                else:
                    texte = f"En horde{' alpha' if alpha else ''} ({methode[0].lower()}{methode[1:]})"
                lignes.append([texte, rarete, niveaux, nombre(s["weight"]), lieux])
    if not lignes:
        return ""
    return tableau(["Méthode", "Rareté", "Niveaux", "Poids", "Biomes"], lignes)


def objet(o, txt):
    """Nom d'un objet de recette : un identifiant, ou un objet marqué {"solstice": ...} pour une variante Solstice."""
    if isinstance(o, str):
        return txt.get("item." + o.replace(":", "."), f"`{o}`")
    variante = o.get("components", {}).get("minecraft:custom_data", {}).get("solstice")
    if variante:
        return txt.get(f"item.solstice.{variante}_solstice", f"`{variante}`")
    return objet(o["items"], txt)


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
                infos["sites"].append((fichier.stem, RARETES.get(rarete, rarete), chance))
    return trouves


def nom_image_objet(variante):
    return f"objet_{variante}_solstice.png"


def fossiles(p, txt):
    """Les recettes de data/solstice/fossils/ qui ramènent ce Pokémon à la vie, et où trouver leurs fossiles."""
    blocs = []
    for fichier in sorted((DATA / "fossils").glob("*.json")) if (DATA / "fossils").exists() else []:
        contenu = lire(fichier)
        if contenu["result"].split(" ")[:2] != [p.espece, "solstice"]:
            continue
        noms = " + ".join(f"**{objet(o, txt)}**" for o in contenu["fossils"])
        bloc = f"### Par fossile\n\nRanimé à partir de {noms} dans une **Machine à fossiles**.\n"
        for o in contenu["fossils"]:
            variante = o.get("components", {}).get("minecraft:custom_data", {}).get("solstice") if isinstance(o, dict) else None
            infos = objets_solstice().get(variante)
            if not infos:
                continue
            nom = objet(o, txt)
            entete = f"\n#### {nom}\n\n"
            if infos["texture"]:
                entete += f'<img src="{ADRESSE}/images/{nom_image_objet(variante)}" alt="{nom}" width="64">\n\n'
            description = txt.get(f"item.solstice.{variante}_solstice.desc")
            if description:
                entete += f"> {description}\n\n"
            lignes = [
                [SITES.get(site, f"`{site}`"), rarete or "-", f"{nombre(round(chance, 1))} %"]
                for site, rarete, chance in infos["sites"]
            ]
            bloc += entete + "À déterrer au pinceau dans les blocs suspects de ces sites de fouille :\n\n"
            bloc += tableau(["Site de fouille", "Rareté du site", "Chance par bloc"], lignes)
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


def attaques(p, tous, txt):
    niveaux, autres = [], {cle: [] for cle in AUTRES_ATTAQUES}
    for evo in tous[p.avant].forme.get("evolutions", []) if p.avant in tous else []:
        if evo["result"].split(" ")[0] == p.espece:
            niveaux += [["Évolution", attaque(m, txt)] for m in evo.get("learnableMoves", [])]
    par_niveau = []
    for entree in p.forme.get("moves", []):
        source, identifiant = entree.split(":")
        if source.isdigit():
            par_niveau.append((int(source), attaque(identifiant, txt)))
        else:
            autres.setdefault(source, []).append(attaque(identifiant, txt))
    niveaux += [[n, nom] for n, nom in sorted(par_niveau, key=lambda a: a[0])]
    if not niveaux and not any(autres.values()):
        return ""
    page = "## Attaques\n\n" + tableau(["Niveau", "Attaque"], niveaux)
    for source, noms in autres.items():
        if noms:
            titre = AUTRES_ATTAQUES.get(source, source)
            page += f"\n<details>\n<summary>{titre} ({len(noms)})</summary>\n\n{', '.join(sorted(noms, key=sans_accent))}\n\n</details>\n"
    return page


def page_pokemon(p, tous, txt):
    description = txt.get(f"solstice.species.{p.espece}-solstice.desc", "TODO")
    blocs = [
        "" if description.startswith("TODO") else f"> {description}\n",
        images(p),
        fiche(p, tous, txt),
        stats(p),
        apparitions(p, txt),
        attaques(p, tous, txt),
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
    return f'<a href="{ADRESSE}/{p.nom.replace(" ", "-")}">{balise(p, f"{p.espece}.png", 200)}</a>'


def details_docs(nom):
    """Les sections de docs/<nom>.md, sans le titre, le tableau du haut ni « Ajouter … » (réservé aux développeurs)."""
    texte = (RACINE / f"docs/{nom}.md").read_text(encoding="utf-8")
    texte = re.sub(r"\n## Ajouter .*", "\n", texte, flags=re.S)
    debut = texte.find("\n## ")
    texte = texte[debut + 1:] if debut >= 0 else ""
    return re.sub(r"\]\((talents|attaques)\.md", lambda m: f"]({m[1].capitalize()}", texte).strip() + "\n"


def page_combat(dossier, cle, titre, intro, porteurs, tous, txt):
    """Tableau Nom | Effet | Identifiant | Pokémon, puis le détail de chaque entrée tiré de docs/."""
    lignes = []
    for script in (DATA / dossier).glob("*.js"):
        identifiant = script.stem
        nom = txt.get(f"cobblemon.{cle}.{identifiant}", identifiant)
        effet = txt.get(f"cobblemon.{cle}.{identifiant}.desc", "")
        liens = ", ".join(p.lien for p in tous.values() if porteurs(p, identifiant)) or "-"
        lignes.append([f"**{nom}**", effet, f"`{identifiant}`", liens])
    lignes.sort(key=lambda l: sans_accent(l[0]))
    page = f"{intro}\n\n" + tableau(["Nom", "Effet", "Identifiant", "Pokémon"], lignes) if lignes else ""
    details = details_docs(titre.lower())
    return page + ("\n" + details if details.strip() else "")


def a_le_talent(p, identifiant):
    return any(a.removeprefix("h:") == identifiant for a in p.forme.get("abilities", []))


def a_l_attaque(p, identifiant):
    return any(m.split(":")[-1] == identifiant for m in p.forme.get("moves", []))


def main(wiki):
    txt = textes()
    tous = pokemons(txt)
    groupes = familles(tous)

    pages = {p.nom: page_pokemon(p, tous, txt) for p in tous.values()}
    pages["Talents"] = page_combat(
        "abilities", "ability", "Talents", "Les talents inédits de Cobblemon Solstice.", a_le_talent, tous, txt
    )
    pages["Attaques"] = page_combat(
        "moves", "move", "Attaques", "Les attaques inédites de Cobblemon Solstice.", a_l_attaque, tous, txt
    )

    accueil = "Cobblemon Solstice ajoute à Cobblemon des formes régionales inspirées des solstices.\n"
    for nom, membres in groupes.items():
        accueil += f"\n## Famille {nom}\n\n" + tableau(
            [p.lien for p in membres], [[vignette(p) for p in membres], [types(p, txt) for p in membres]], centre=True
        )
    # « tous » suit déjà l'ordre du Pokédex Solstice.
    menu = "[[Accueil|Home]]\n\n**Pokémon**\n\n" + "".join(f"- {p.lien}\n" for p in tous.values())
    accueil += "\n## Nouveautés de combat\n\n- [[Talents]]\n- [[Attaques]]\n"
    menu += "\n**Combat**\n\n- [[Talents]]\n- [[Attaques]]\n"
    pages["Home"], pages["_Sidebar"] = accueil, menu
    # Pied de page commun à tous les wikis de L'Antre des Loutres.
    pages["_Footer"] = (RACINE / "docs/footer.md").read_text(encoding="utf-8")

    fichiers = {nom.replace(" ", "-") + ".md": contenu for nom, contenu in pages.items()}
    for ancien in wiki.glob("*.md"):
        if ancien.name not in fichiers and ancien.read_text(encoding="utf-8").startswith(MARQUE.strip()):
            ancien.unlink()
    for nom, contenu in fichiers.items():
        cible = wiki / nom
        actuel = cible.read_text(encoding="utf-8") if cible.exists() else ""
        if actuel and not actuel.startswith((MARQUE.strip(), PAGE_PAR_DEFAUT)):
            print(f"{nom} : écrite à la main, laissée telle quelle")
            continue
        cible.write_text(MARQUE + contenu, encoding="utf-8", newline="\n")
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
