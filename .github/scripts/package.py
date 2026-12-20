#!/usr/bin/env python3
"""Builds the release files of the pack, then checks them the way the game will read them.

    python3 .github/scripts/package.py <version> <output folder>

Two files come out, with the same pack inside:
- cobblemon-solstice-<version>.zip: the datapack, which is also the resource pack (pack.mcmeta at
  its root, data/ and assets/ next to it);
- cobblemon-solstice-<version>.jar: the same files as a mod with no code, for Fabric and NeoForge
  (fabric.mod.json and META-INF/neoforge.mods.toml). Both loaders load a mod's data/ and assets/
  by themselves, so the pack is always on, with nothing to copy into each world.

Blockbench sources and .gitkeep placeholders stay out. Entries are sorted and stamped with a
fixed date, so the same commit always gives the same files, byte for byte.
"""

import json
import re
import sys
import tomllib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

# Top-level files and folders that make up the pack. Anything else in the repository
# (docs, media, tools, .github...) is left out.
FILES = ["pack.mcmeta", "pack.png", "LICENSE"]
FOLDERS = ["data", "assets"]
REQUIRED = ["pack.mcmeta", "data", "assets"]

EXCLUDED_SUFFIXES = {".bbmodel"}
EXCLUDED_NAMES = {".gitkeep", ".DS_Store", "Thumbs.db"}

FIXED_DATE = (1980, 1, 1, 0, 0, 0)

# The mod around the pack.
MOD_ID = "cobblemon_solstice"
MOD_NAME = "Cobblemon Solstice"
DESCRIPTION = "Regional forms inspired by the solstices, for Cobblemon."
AUTHOR = "matheo-1712"
LICENSE = "MIT"
SOURCES = "https://github.com/matheo-1712/cobblemon-solstice"
WIKI = SOURCES + "/wiki"
MINECRAFT = {"fabric": "~1.21.1", "neoforge": "[1.21.1,1.22)"}
COBBLEMON = {"fabric": ">=1.8.4", "neoforge": "[1.8.4,)"}

VERSION_PATTERN = re.compile(r"^[0-9]+\.[0-9]+\.[0-9]+([-+][0-9A-Za-z.+-]+)?$")


def fail(message: str) -> None:
    print(f"::error::{message}")
    sys.exit(1)


def collect() -> list[tuple[str, bytes]]:
    entries = []
    for name in FILES:
        path = ROOT / name
        if path.is_file():
            entries.append((name, path.read_bytes()))
    for folder in FOLDERS:
        base = ROOT / folder
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix in EXCLUDED_SUFFIXES or path.name in EXCLUDED_NAMES:
                continue
            entries.append((path.relative_to(ROOT).as_posix(), path.read_bytes()))
    return entries


def fabric_mod_json(version: str) -> bytes:
    mod = {
        "schemaVersion": 1,
        "id": MOD_ID,
        "version": version,
        "name": MOD_NAME,
        "description": DESCRIPTION,
        "authors": [AUTHOR],
        "contact": {"homepage": WIKI, "sources": SOURCES, "issues": SOURCES + "/issues"},
        "license": LICENSE,
        "environment": "*",
        # Fabric API's resource loader is what loads a mod's data/ and assets/.
        "depends": {
            "minecraft": MINECRAFT["fabric"],
            "fabric-api": "*",
            "cobblemon": COBBLEMON["fabric"],
        },
    }
    return (json.dumps(mod, indent=2, ensure_ascii=False) + "\n").encode("utf-8")


def neoforge_mods_toml(version: str) -> bytes:
    # lowcodefml: the NeoForge loader for mods with no code, only resources.
    return f'''modLoader = "lowcodefml"
loaderVersion = "[1,)"
license = "{LICENSE}"
issueTrackerURL = "{SOURCES}/issues"

[[mods]]
modId = "{MOD_ID}"
version = "{version}"
displayName = "{MOD_NAME}"
authors = "{AUTHOR}"
displayURL = "{WIKI}"
description = """{DESCRIPTION}"""

[[dependencies.{MOD_ID}]]
modId = "minecraft"
type = "required"
versionRange = "{MINECRAFT['neoforge']}"
ordering = "NONE"
side = "BOTH"

# Loaded after Cobblemon, so the pack's files win over Cobblemon's own.
[[dependencies.{MOD_ID}]]
modId = "cobblemon"
type = "required"
versionRange = "{COBBLEMON['neoforge']}"
ordering = "AFTER"
side = "BOTH"
'''.encode("utf-8")


def write(entries: list[tuple[str, bytes]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for name, data in sorted(entries):
            info = zipfile.ZipInfo(name, FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, data)


def verify(output: Path, version: str, mod: bool) -> None:
    """Reads the file back, as the game will, rather than trusting what it was built from."""
    with zipfile.ZipFile(output) as archive:
        names = archive.namelist()

        for required in REQUIRED:
            if required not in names and not any(n.startswith(required + "/") for n in names):
                fail(f"{output.name} has no {required} at its root")

        try:
            meta = json.loads(archive.read("pack.mcmeta"))
            pack_format = meta["pack"]["pack_format"]
        except (KeyError, TypeError, ValueError) as error:
            fail(f"pack.mcmeta is not a valid pack description: {error}")
        if not isinstance(pack_format, int):
            fail("pack.mcmeta: pack.pack_format must be a number")

        # One broken JSON file and Minecraft drops the whole datapack, or Cobblemon the species.
        broken = []
        for name in names:
            if name.endswith((".json", ".mcmeta")):
                try:
                    json.loads(archive.read(name).decode("utf-8"))
                except (UnicodeDecodeError, ValueError) as error:
                    broken.append(f"{name}: {error}")
        if broken:
            for line in broken:
                print(f"::error::{line}")
            fail(f"{len(broken)} JSON file(s) in {output.name} do not parse")

        if mod:
            fabric = json.loads(archive.read("fabric.mod.json"))
            if fabric["id"] != MOD_ID or fabric["version"] != version:
                fail(f"{output.name}: fabric.mod.json does not describe {MOD_ID} {version}")
            try:
                neoforge = tomllib.loads(archive.read("META-INF/neoforge.mods.toml").decode("utf-8"))
            except (KeyError, tomllib.TOMLDecodeError) as error:
                fail(f"{output.name}: META-INF/neoforge.mods.toml is not valid: {error}")
            described = neoforge["mods"][0]
            if described["modId"] != MOD_ID or described["version"] != version:
                fail(f"{output.name}: neoforge.mods.toml does not describe {MOD_ID} {version}")

        bad = archive.testzip()
        if bad is not None:
            fail(f"{output.name} is corrupt at {bad}")

    print(f"{output.name}: {len(names)} files, pack_format {pack_format}, all metadata valid")


def main() -> None:
    if len(sys.argv) != 3:
        print(__doc__)
        sys.exit(2)
    version, folder = sys.argv[1], Path(sys.argv[2])
    if not VERSION_PATTERN.match(version):
        fail(f"{version} is not a version number (expected something like 1.2.3)")

    entries = collect()
    if not entries:
        fail("nothing to package")

    pack = folder / f"cobblemon-solstice-{version}.zip"
    write(entries, pack)
    verify(pack, version, mod=False)

    mod = folder / f"cobblemon-solstice-{version}.jar"
    write(entries + [
        ("fabric.mod.json", fabric_mod_json(version)),
        ("META-INF/neoforge.mods.toml", neoforge_mods_toml(version)),
    ], mod)
    verify(mod, version, mod=True)


if __name__ == "__main__":
    main()
