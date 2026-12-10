#!/usr/bin/env python3
"""Utilitaire de test du pack Cobblemon Solstice.

    python tools/solstice.py check              vérifie tout le pack (JSON, références, textures, spawns…)
    python tools/solstice.py build              check + crée dist/cobblemon-solstice.zip
    python tools/solstice.py install [--world]  build + copie le zip dans un monde et le dossier resourcepacks
    python tools/solstice.py worlds             liste les profils Modrinth et leurs mondes
    python tools/solstice.py link --profile P   branche le projet dans le profil P (sans copie, via jonction)

Le jar Cobblemon est trouvé automatiquement dans les profils Modrinth (ou --jar CHEMIN) :
il sert de référence pour les espèces, modèles, posers et tags officiels.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import struct
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DIST = ROOT / "dist"
ZIP_NAME = "cobblemon-solstice.zip"
MODRINTH = Path(os.environ.get("APPDATA", "")) / "ModrinthApp" / "profiles"
DEFAULT_PROFILE = "DEV - Cobblemon Royaume de Loutre Mer 0.6.1"

# Fichiers/dossiers de travail jamais mis dans le zip
EXCLUDE_DIRS = {".idea", ".git", "tools", "dist", "__pycache__", ".claude"}
EXCLUDE_FILES = {".mcp.json", "README.md", ".gitkeep", ".gitignore"}
EXCLUDE_EXT = {".bbmodel", ".py", ".md"}

BUCKETS = {"common", "uncommon", "rare", "ultra-rare"}
POSITION_TYPES = {"grounded", "submerged", "surface", "seafloor", "lavafloor", "fishing"}
SPAWN_TYPES = {"pokemon", "pokemon-herd", "npc"}

USE_COLOR = sys.stdout.isatty() or os.environ.get("FORCE_COLOR")
if os.name == "nt":
    os.system("")  # active les couleurs ANSI dans la console Windows
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass


def c(code: str, s: str) -> str:
    return f"\033[{code}m{s}\033[0m" if USE_COLOR else s


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []
        self.oks: list[str] = []

    def err(self, where: str, msg: str) -> None:
        self.errors.append(f"{where}: {msg}")

    def warn(self, where: str, msg: str) -> None:
        self.warnings.append(f"{where}: {msg}")

    def ok(self, msg: str) -> None:
        self.oks.append(msg)

    def print(self, verbose: bool) -> None:
        if verbose:
            for m in self.oks:
                print(c("32", "  OK    ") + m)
        for m in self.warnings:
            print(c("33", "  AVERT ") + m)
        for m in self.errors:
            print(c("31", "  ERREUR ") + m)
        print()
        summary = f"{len(self.errors)} erreur(s), {len(self.warnings)} avertissement(s), {len(self.oks)} vérification(s) OK"
        print(c("31;1" if self.errors else ("33;1" if self.warnings else "32;1"), summary))


def rel(p: Path) -> str:
    return p.relative_to(ROOT).as_posix()


def png_size(data: bytes) -> tuple[int, int] | None:
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        return None
    return struct.unpack(">II", data[16:24])


# ---------------------------------------------------------------- Cobblemon jar
class Cobblemon:
    """Index des fichiers officiels du jar Cobblemon."""

    def __init__(self, jar: Path | None) -> None:
        self.jar = jar
        self.names: set[str] = set()
        self.species: dict[str, dict] = {}
        self.features: set[str] = set()
        self.zip: zipfile.ZipFile | None = None
        if jar and jar.exists():
            self.zip = zipfile.ZipFile(jar)
            self.names = set(self.zip.namelist())
            for n in self.names:
                if n.startswith("data/cobblemon/species/") and n.endswith(".json"):
                    try:
                        self.species[Path(n).stem] = json.loads(self.zip.read(n))
                    except Exception:
                        pass
                elif n.startswith("data/cobblemon/species_features/") and n.endswith(".json"):
                    try:
                        self.features.update(json.loads(self.zip.read(n)).get("keys", []))
                    except Exception:
                        pass

    @property
    def available(self) -> bool:
        return self.zip is not None

    def read_json(self, name: str):
        return json.loads(self.zip.read(name)) if self.zip and name in self.names else None

    def has_geo(self, geo_id: str) -> bool:  # "cobblemon:torterra.geo"
        stem = geo_id.split(":", 1)[-1]
        return any(n.endswith("/" + stem + ".json") and "/models/" in n for n in self.names)

    def geo_path(self, geo_id: str) -> str | None:
        stem = geo_id.split(":", 1)[-1]
        for n in self.names:
            if "/models/" in n and n.endswith("/" + stem + ".json"):
                return n
        return None

    def has_poser(self, poser_id: str) -> bool:
        name = poser_id.split(":", 1)[-1]
        if any("/posers/" in n and n.endswith("/" + name + ".json") for n in self.names):
            return True
        cls = "".join(p.capitalize() for p in name.split("_")) + "Model.class"
        return any(n.endswith("/" + cls) for n in self.names)

    def has_tag(self, tag: str) -> bool:  # "#cobblemon:is_snowy"
        ns, path = tag[1:].split(":", 1)
        return f"data/{ns}/tags/worldgen/biome/{path}.json" in self.names


def find_jar(explicit: str | None) -> Path | None:
    if explicit:
        return Path(explicit)
    candidates = sorted((j for j in MODRINTH.glob("*/mods/*.jar") if re.match(r"(?i)cobblemon-(fabric|neoforge|forge)-\d", j.name)),
                        key=lambda p: p.stat().st_mtime, reverse=True)
    pref = [p for p in candidates if p.parent.parent.name == DEFAULT_PROFILE]
    return (pref or candidates or [None])[0]


# ---------------------------------------------------------------- Pack
class Pack:
    def __init__(self) -> None:
        self.json: dict[Path, object] = {}

    def files(self):
        for p in sorted(ROOT.rglob("*")):
            if p.is_file() and not (set(p.relative_to(ROOT).parts) & EXCLUDE_DIRS):
                yield p

    def load(self, rep: Report) -> None:
        bad = 0
        for p in self.files():
            if p.suffix == ".json" or p.name == "pack.mcmeta":
                try:
                    self.json[p] = json.loads(p.read_text(encoding="utf-8-sig"))
                except json.JSONDecodeError as e:
                    rep.err(rel(p), f"JSON invalide (ligne {e.lineno}, col {e.colno}) : {e.msg}")
                    bad += 1
        if not bad:
            rep.ok(f"{len(self.json)} fichiers JSON valides")

    def under(self, prefix: str):
        for p, d in self.json.items():
            if rel(p).startswith(prefix):
                yield p, d


def parse_props(s: str) -> tuple[str, list[str], dict[str, str]]:
    toks = s.split()
    species = toks[0].split(":")[-1].lower() if toks else ""
    flags, kv = [], {}
    for t in toks[1:]:
        if "=" in t:
            k, v = t.split("=", 1)
            kv[k.lower()] = v
        else:
            flags.append(t.lower())
    return species, flags, kv


# ---------------------------------------------------------------- Vérifications
def check(jar_arg: str | None, verbose: bool) -> Report:
    rep = Report()
    pack = Pack()
    pack.load(rep)
    cob = Cobblemon(find_jar(jar_arg))
    if cob.available:
        print(c("36", f"Référence : {cob.jar.name} ({len(cob.species)} espèces)"))
    else:
        rep.warn("jar", "jar Cobblemon introuvable : vérifications des espèces/modèles officiels ignorées (--jar CHEMIN)")
    print()

    # pack.mcmeta
    meta = pack.json.get(ROOT / "pack.mcmeta")
    if not meta:
        rep.err("pack.mcmeta", "absent ou invalide")
    else:
        fmt = meta.get("pack", {}).get("pack_format")
        if fmt is None:
            rep.err("pack.mcmeta", "pack.pack_format manquant")
        else:
            rep.ok(f"pack.mcmeta (pack_format {fmt})")

    # Langues
    lang: dict[str, dict] = {}
    for p, d in pack.under("assets/"):
        if p.parent.name == "lang":
            lang[p.stem] = {**lang.get(p.stem, {}), **d}

    # Species features
    features = set(cob.features)
    own_features = set()
    for p, d in pack.under("data/"):
        if "/species_features/" in rel(p):
            for k in d.get("keys", []):
                own_features.add(k)
            if d.get("type") not in {"flag", "choice", "integer"}:
                rep.warn(rel(p), f"type de feature inattendu : {d.get('type')}")
    features |= own_features

    # Species additions -> formes connues
    forms: dict[str, list[dict]] = {}
    for name, sp in cob.species.items():
        forms[name] = list(sp.get("forms", []))
    additions: dict[str, Path] = {}
    for p, d in pack.under("data/"):
        if "/species_additions/" not in rel(p):
            continue
        target = str(d.get("target", "")).split(":")[-1]
        additions[target] = p
        if cob.available and target not in cob.species:
            rep.err(rel(p), f"espèce cible inconnue : {d.get('target')}")
        forms.setdefault(target, []).extend(d.get("forms", []))

    def aspect_ok(species: str, flag: str) -> bool:
        if flag in {"shiny", "alpha"} or flag in features:
            return True
        for f in forms.get(species, []):
            if flag == str(f.get("name", "")).lower() or flag in f.get("aspects", []):
                return True
        return False

    def check_props(where: str, props: str) -> bool:
        species, flags, _ = parse_props(props)
        if cob.available and species not in cob.species:
            rep.err(where, f"espèce inconnue dans « {props} »")
            return False
        good = True
        for fl in flags:
            if not aspect_ok(species, fl):
                rep.err(where, f"aspect/forme « {fl} » inconnu pour {species} (« {props} »)")
                good = False
        return good

    # Assignments
    for p, d in pack.under("data/"):
        if "/species_feature_assignments/" in rel(p):
            for sp in d.get("pokemon", []):
                if cob.available and sp.split(":")[-1] not in cob.species:
                    rep.err(rel(p), f"espèce inconnue : {sp}")
            for f in d.get("features", []):
                if f not in features:
                    rep.err(rel(p), f"feature non définie : {f}")
            rep.ok(rel(p))

    # Formes ajoutées
    for target, p in additions.items():
        d = pack.json[p]
        for f in d.get("forms", []):
            where = f"{rel(p)} [forme {f.get('name')}]"
            for a in f.get("aspects", []):
                if a not in features:
                    rep.err(where, f"aspect « {a} » sans species_feature correspondante (la forme ne pourra jamais apparaître)")
            for key in f.get("pokedex", []):
                for lg in ("en_us", "fr_fr"):
                    if key not in lang.get(lg, {}):
                        rep.err(where, f"clé de langue manquante dans {lg}.json : {key}")
                    elif "TODO" in lang[lg][key]:
                        rep.warn(where, f"texte Pokédex encore « TODO » dans {lg}.json")
            if f.get("preEvolution"):
                check_props(where + " preEvolution", f["preEvolution"])
            for evo in f.get("evolutions", []):
                check_props(where + f" évolution {evo.get('id')}", evo.get("result", ""))
            for k in ("primaryType", "baseStats", "abilities"):
                if k not in f:
                    rep.warn(where, f"champ « {k} » absent (hérité de l'espèce)")
            rep.ok(where)

    # Tags de biomes
    own_tags = set()
    for p, d in pack.under("data/"):
        m = re.match(r"data/([^/]+)/tags/worldgen/biome/(.+)\.json$", rel(p))
        if m:
            own_tags.add(f"#{m.group(1)}:{m.group(2)}")
            for v in d.get("values", []):
                v = v if isinstance(v, str) else v.get("id", "")
                if v.startswith("#") and v not in own_tags and not cob.has_tag(v) and not v.startswith("#minecraft:"):
                    rep.warn(rel(p), f"tag inclus inconnu : {v}")

    # Spawns
    spawn_species = []
    for p, d in pack.under("data/"):
        if "/spawn_pool_world/" not in rel(p):
            continue
        if not d.get("enabled", True):
            rep.warn(rel(p), "fichier désactivé (enabled=false)")
        for s in d.get("spawns", []):
            where = f"{rel(p)} [{s.get('id')}]"
            for k in ("id", "pokemon" if s.get("type", "pokemon") == "pokemon" else "id", "bucket", "spawnablePositionType", "level" if s.get("type") != "pokemon-herd" else "id", "weight"):
                if k not in s:
                    rep.err(where, f"clé « {k} » manquante")
            if "context" in s:
                rep.err(where, "clé « context » obsolète : utiliser « spawnablePositionType »")
            if s.get("bucket") not in BUCKETS | {"boss"}:
                rep.err(where, f"bucket invalide : {s.get('bucket')} (attendu : {', '.join(sorted(BUCKETS))})")
            if s.get("spawnablePositionType") not in POSITION_TYPES:
                rep.err(where, f"spawnablePositionType invalide : {s.get('spawnablePositionType')}")
            if s.get("type", "pokemon") not in SPAWN_TYPES:
                rep.err(where, f"type invalide : {s.get('type')}")
            lvl = str(s.get("level", "1"))
            if not re.fullmatch(r"\d+(-\d+)?", lvl):
                rep.err(where, f"level invalide : {lvl}")
            if "pokemon" in s and check_props(where, s["pokemon"]):
                spawn_species.append(s["pokemon"])
            for cond_key in ("condition", "anticondition"):
                for b in s.get(cond_key, {}).get("biomes", []):
                    if b.startswith("#"):
                        if b not in own_tags and not cob.has_tag(b) and not b.startswith("#minecraft:"):
                            rep.err(where, f"tag de biome inconnu : {b}")
            rep.ok(f"{where} → {s.get('pokemon')} ({s.get('bucket')}, N.{lvl})")
    if not spawn_species:
        rep.warn("spawn_pool_world", "aucun spawn naturel défini")

    # Resolvers + textures + modèles
    own_geo: dict[str, Path] = {}
    for p, d in pack.under("assets/"):
        if "/models/" in rel(p) and p.name.endswith(".geo.json"):
            for g in d.get("minecraft:geometry", []):
                own_geo[p.name[: -len(".json")]] = p
    for p, d in pack.under("assets/"):
        if "/resolvers/" not in rel(p):
            continue
        species = str(d.get("species", "")).split(":")[-1]
        if cob.available and species not in cob.species:
            rep.err(rel(p), f"espèce inconnue : {d.get('species')}")
        for v in d.get("variations", []):
            where = f"{rel(p)} {v.get('aspects')}"
            for a in v.get("aspects", []):
                if a not in {"shiny", "alpha_eyes"} and not aspect_ok(species, a):
                    rep.warn(where, f"aspect « {a} » inconnu")
            if "model" in v:
                stem = v["model"].split(":")[-1]
                if stem in own_geo:
                    check_geo(rep, own_geo[stem], species, cob)
                elif not cob.has_geo(v["model"]):
                    rep.err(where, f"modèle introuvable : {v['model']}")
            if "poser" in v and cob.available and not cob.has_poser(v["poser"]):
                own = any("/posers/" in rel(q) and q.stem == v["poser"].split(":")[-1] for q in pack.json)
                if not own:
                    rep.err(where, f"poser introuvable : {v['poser']}")
            texs = [v["texture"]] if isinstance(v.get("texture"), str) else []
            texs += [l["texture"] for l in v.get("layers", []) if isinstance(l.get("texture"), str)]
            for t in texs:
                check_texture(rep, where, t, cob, v.get("model"), own_geo)
        rep.ok(rel(p))

    # Fichiers mal placés / inutiles
    for p in pack.files():
        r = rel(p)
        if r.startswith("assets/") and "/textures/" in r and p.suffix == ".json":
            rep.warn(r, "fichier JSON dans textures/ : ignoré par le jeu (les animations vont dans bedrock/pokemon/animations/)")
        if p.suffix == ".bbmodel":
            rep.ok(f"{r} (fichier Blockbench, exclu du zip)")

    # Fonctions
    funcs = {re.sub(r"^data/([^/]+)/function/(.+)\.mcfunction$", r"\1:\2", rel(p)) for p in pack.files() if p.suffix == ".mcfunction"}
    for p, d in pack.under("data/minecraft/tags/function/"):
        for v in d.get("values", []):
            if v not in funcs:
                rep.err(rel(p), f"fonction inexistante : {v}")
    for p in pack.files():
        if p.suffix != ".mcfunction":
            continue
        for i, line in enumerate(p.read_text(encoding="utf-8").splitlines(), 1):
            for ref in re.findall(r"\bfunction ([a-z0-9_.-]+:[a-z0-9_./-]+)", line):
                if ref not in funcs:
                    rep.err(f"{rel(p)}:{i}", f"fonction inexistante : {ref}")
            if line.strip().startswith("/"):
                rep.err(f"{rel(p)}:{i}", "une commande de .mcfunction ne doit pas commencer par /")
            for props in re.findall(r"\b(?:pokespawn|pokespawnat \S+ \S+ \S+|pokegive \S+)\s+([a-z].*)$", line):
                check_props(f"{rel(p)}:{i}", props)
    rep.ok(f"{len(funcs)} fonctions mcfunction")

    # Textures orphelines / manquantes pour les formes sans resolver
    for target, p in additions.items():
        if not pack.json[p].get("forms"):
            continue
        if not any(str(d.get("species", "")).endswith(":" + target) for _, d in pack.under("assets/cobblemon/bedrock/pokemon/resolvers/")):
            rep.err(f"species_additions/{target}.json", "aucun resolver : la forme utilisera l'apparence normale")
    return rep


def resolve_tex(tex: str) -> Path:
    ns, path = tex.split(":", 1) if ":" in tex else ("minecraft", tex)
    return ROOT / "assets" / ns / path


def check_texture(rep: Report, where: str, tex: str, cob: Cobblemon, model: str | None, own_geo: dict) -> None:
    p = resolve_tex(tex)
    ns, path = tex.split(":", 1)
    if p.exists():
        size = png_size(p.read_bytes())
        if not size:
            rep.err(where, f"{tex} n'est pas un PNG valide")
            return
        geo = None
        if model:
            stem = model.split(":")[-1]
            if stem in own_geo:
                geo = json.loads(own_geo[stem].read_text(encoding="utf-8"))
            elif cob.available and cob.geo_path(model):
                geo = cob.read_json(cob.geo_path(model))
        if geo:
            desc = geo["minecraft:geometry"][0]["description"]
            want = (desc.get("texture_width"), desc.get("texture_height"))
            if want != size and (size[0] * want[1] != size[1] * want[0]):
                rep.err(where, f"{tex} fait {size[0]}x{size[1]}, le modèle attend {want[0]}x{want[1]}")
        rep.ok(f"texture {tex} ({size[0]}x{size[1]})")
    elif f"assets/{ns}/{path}" in cob.names:
        rep.ok(f"texture {tex} (officielle)")
    else:
        rep.err(where, f"texture manquante : {tex} → damier violet/noir en jeu")


_geo_checked: set[Path] = set()


def check_geo(rep: Report, p: Path, species: str, cob: Cobblemon) -> None:
    if p in _geo_checked:
        return
    _geo_checked.add(p)
    d = json.loads(p.read_text(encoding="utf-8"))
    geo = d["minecraft:geometry"][0]
    bones = {b["name"] for b in geo.get("bones", [])}
    names = [b["name"] for b in geo.get("bones", [])]
    dup = {n for n in names if names.count(n) > 1}
    if dup:
        rep.err(rel(p), f"os en double : {', '.join(sorted(dup))}")
    parents_missing = [b["name"] for b in geo["bones"] if b.get("parent") and b["parent"] not in bones]
    if parents_missing:
        rep.err(rel(p), f"os dont le parent n'existe pas : {', '.join(parents_missing)}")
    cubes = sum(len(b.get("cubes", [])) for b in geo["bones"])
    if cob.available:
        base = cob.geo_path(f"cobblemon:{species}.geo")
        if base:
            ob = {b["name"] for b in cob.read_json(base)["minecraft:geometry"][0]["bones"]}
            missing = sorted(ob - bones)
            if missing:
                rep.warn(rel(p), f"os du modèle officiel absents (le poser/les animations peuvent casser) : {', '.join(missing)}")
            extra = sorted(bones - ob)
            rep.ok(f"{rel(p)} : {len(bones)} os, {cubes} cubes" + (f", ajoutés : {', '.join(extra)}" if extra else ""))
            return
    rep.ok(f"{rel(p)} : {len(bones)} os, {cubes} cubes")


# ---------------------------------------------------------------- Build / install
def build() -> Path:
    DIST.mkdir(exist_ok=True)
    out = DIST / ZIP_NAME
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for p in Pack().files():
            if p.name in EXCLUDE_FILES or p.suffix in EXCLUDE_EXT:
                continue
            if p.relative_to(ROOT).parts[0] not in {"assets", "data", "pack.mcmeta", "pack.png"}:
                continue
            z.write(p, rel(p))
            n += 1
    print(c("32;1", f"Zip créé : {rel(out)} ({n} fichiers, {out.stat().st_size // 1024} Ko)"))
    return out


def profiles() -> list[Path]:
    return sorted(p for p in MODRINTH.glob("*") if p.is_dir())


def cmd_worlds() -> None:
    for prof in profiles():
        saves = sorted(s.name for s in (prof / "saves").glob("*") if (s / "level.dat").exists()) if (prof / "saves").exists() else []
        print(c("36;1", prof.name))
        for s in saves:
            print("   - " + s)
        if not saves:
            print("   (aucun monde)")


def cmd_install(zip_path: Path, profile: str, world: str | None, enable_rp: bool) -> None:
    prof = MODRINTH / profile
    if not prof.is_dir():
        sys.exit(c("31", f"Profil introuvable : {prof}\nUtilise « worlds » pour voir la liste."))
    rp = prof / "resourcepacks"
    rp.mkdir(exist_ok=True)
    shutil.copy2(zip_path, rp / ZIP_NAME)
    print(c("32", f"Resource pack → {rp / ZIP_NAME}"))
    if world:
        w = prof / "saves" / world
        if not (w / "level.dat").exists():
            sys.exit(c("31", f"Monde introuvable : {w}"))
        (w / "datapacks").mkdir(exist_ok=True)
        shutil.copy2(zip_path, w / "datapacks" / ZIP_NAME)
        print(c("32", f"Datapack      → {w / 'datapacks' / ZIP_NAME}"))
    else:
        print(c("33", "Pas de --world : datapack non copié (à ajouter à la création du monde, ou relance avec --world)."))
    if enable_rp:
        enable_resource_pack(prof, f"file/{ZIP_NAME}")
    print()
    print("En jeu : relance le monde (les données Cobblemon ne se rechargent pas avec /reload),")
    print("puis tape " + c("36", "/function solstice:test/menu"))


LINK_NAME = "cobblemon-solstice"


def is_link(p: Path) -> bool:
    try:
        return p.is_symlink() or bool(os.readlink(p))
    except OSError:
        return False


def make_link(link: Path) -> None:
    """Jonction Windows (pas besoin d'être admin) ou lien symbolique ailleurs."""
    if link.exists() or is_link(link):
        if is_link(link):
            print(c("36", f"déjà lié   {link}"))
            return
        sys.exit(c("31", f"{link} existe déjà et n'est pas un lien : supprime-le ou renomme-le d'abord."))
    link.parent.mkdir(parents=True, exist_ok=True)
    if os.name == "nt":
        import subprocess
        r = subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(ROOT)], capture_output=True, text=True)
        if r.returncode:
            sys.exit(c("31", f"mklink a échoué : {r.stdout}{r.stderr}"))
    else:
        link.symlink_to(ROOT, target_is_directory=True)
    print(c("32", f"lien créé  {link} → {ROOT}"))


def remove_link(link: Path) -> None:
    if is_link(link):
        os.rmdir(link) if os.name == "nt" else link.unlink()  # retire le lien, jamais le contenu du projet
        print(c("33", f"lien retiré {link}"))


def target_worlds(prof: Path, world: str | None) -> list[Path]:
    saves = prof / "saves"
    if world:
        w = saves / world
        if not (w / "level.dat").exists():
            sys.exit(c("31", f"Monde introuvable : {w}"))
        return [w]
    return sorted(w for w in saves.glob("*") if (w / "level.dat").exists()) if saves.exists() else []


def cmd_link(profile: str, world: str | None, enable_rp: bool, undo: bool) -> None:
    prof = MODRINTH / profile
    if not prof.is_dir():
        sys.exit(c("31", f"Profil introuvable : {prof}\nUtilise « worlds » pour voir la liste."))
    links = [prof / "resourcepacks" / LINK_NAME] + [w / "datapacks" / LINK_NAME for w in target_worlds(prof, world)]
    for l in links:
        remove_link(l) if undo else make_link(l)
    if undo:
        return
    if len(links) == 1:
        print(c("33", "Aucun monde dans ce profil : crée-le, puis relance « link » pour y brancher le datapack."))
    if enable_rp:
        enable_resource_pack(prof, f"file/{LINK_NAME}")
    print()
    print("Le projet est maintenant lu directement par le jeu : plus besoin de copier.")
    print(" - textures/modèles : F3+T en jeu")
    print(" - data/ (spawns, formes…) : quitter et relancer le monde")
    print(" - nouveau monde : relance « link » pour qu'il reçoive aussi le datapack")
    print("En jeu : " + c("36", "/function solstice:test/menu"))


def enable_resource_pack(prof: Path, entry: str) -> None:
    opt = prof / "options.txt"
    if not opt.exists():
        print(c("33", "options.txt absent : active le resource pack depuis le menu Options du jeu."))
        return
    lines = opt.read_text(encoding="utf-8").splitlines()
    for i, l in enumerate(lines):
        if l.startswith("resourcePacks:"):
            packs = json.loads(l.split(":", 1)[1])
            if entry not in packs:
                packs.append(entry)
                lines[i] = "resourcePacks:" + json.dumps(packs, separators=(",", ":"))
                opt.write_text("\n".join(lines) + "\n", encoding="utf-8")
            print(c("32", f"Resource pack « {entry} » activé dans options.txt (jeu fermé de préférence)"))
            return
    print(c("33", "options.txt ne liste encore aucun resource pack : active « cobblemon-solstice » une fois "
                  "dans Options > Packs de ressources, le jeu s'en souviendra."))


def main() -> None:
    ap = argparse.ArgumentParser(description="Teste et installe le pack Cobblemon Solstice.")
    ap.add_argument("--jar", help="chemin du jar Cobblemon (sinon détection auto dans Modrinth)")
    ap.add_argument("-v", "--verbose", action="store_true", help="affiche aussi les vérifications OK")
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("check", help="vérifie le pack")
    sub.add_parser("build", help="vérifie puis crée le zip")
    ins = sub.add_parser("install", help="vérifie, crée le zip et l'installe dans un profil Modrinth")
    ins.add_argument("--profile", default=DEFAULT_PROFILE)
    ins.add_argument("--world", help="nom du monde (dossier dans saves/)")
    ins.add_argument("--enable-rp", action="store_true", help="active le resource pack dans options.txt")
    ins.add_argument("--force", action="store_true", help="installe même s'il reste des erreurs")
    sub.add_parser("worlds", help="liste les profils Modrinth et leurs mondes")
    ln = sub.add_parser("link", help="branche le dossier du projet dans un profil Modrinth (resource pack + datapack des mondes)")
    ln.add_argument("--profile", required=True, help="nom exact du profil (voir « worlds »)")
    ln.add_argument("--world", help="un seul monde (par défaut : tous les mondes du profil)")
    ln.add_argument("--enable-rp", action="store_true", help="active le resource pack dans options.txt")
    ln.add_argument("--undo", action="store_true", help="retire les liens (ne touche pas au projet)")
    a = ap.parse_args()

    if a.cmd == "worlds":
        return cmd_worlds()
    if a.cmd == "link":
        if not a.undo:
            rep = check(a.jar, False)
            rep.print(False)
        return cmd_link(a.profile, a.world, a.enable_rp, a.undo)
    rep = check(a.jar, a.verbose or a.cmd in (None, "check"))
    rep.print(a.verbose or a.cmd in (None, "check"))
    if a.cmd in ("build", "install"):
        if rep.errors and not getattr(a, "force", False):
            print(c("33", "Des erreurs restent : le zip est quand même créé, mais vérifie-les." if a.cmd == "build" else "Installation annulée (--force pour passer outre)."))
            if a.cmd == "install":
                sys.exit(1)
        z = build()
        if a.cmd == "install":
            cmd_install(z, a.profile, a.world, a.enable_rp)
    sys.exit(1 if rep.errors else 0)


if __name__ == "__main__":
    main()
