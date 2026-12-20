#!/usr/bin/env python3
"""Builds the release zip of the pack, then checks it the way Minecraft will read it.

    python3 .github/scripts/package.py <output.zip>

The zip is both the datapack and the resource pack: pack.mcmeta at its root, data/ and assets/
next to it. Blockbench sources and .gitkeep placeholders stay out of it. Entries are sorted and
stamped with a fixed date, so the same commit always gives the same zip, byte for byte.
"""

import json
import sys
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


def fail(message: str) -> None:
    print(f"::error::{message}")
    sys.exit(1)


def collect() -> list[tuple[Path, str]]:
    entries = []
    for name in FILES:
        path = ROOT / name
        if path.is_file():
            entries.append((path, name))
    for folder in FOLDERS:
        base = ROOT / folder
        if not base.is_dir():
            continue
        for path in base.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix in EXCLUDED_SUFFIXES or path.name in EXCLUDED_NAMES:
                continue
            entries.append((path, path.relative_to(ROOT).as_posix()))
    return sorted(entries, key=lambda entry: entry[1])


def write(entries: list[tuple[Path, str]], output: Path) -> None:
    output.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(output, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path, name in entries:
            info = zipfile.ZipInfo(name, FIXED_DATE)
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())


def verify(output: Path) -> None:
    """Reads the zip back, as the game will, rather than trusting the files it was built from."""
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
            fail(f"{len(broken)} JSON file(s) in the pack do not parse")

        bad = archive.testzip()
        if bad is not None:
            fail(f"{output.name} is corrupt at {bad}")

    print(f"{output.name}: {len(names)} files, pack_format {pack_format}, all JSON valid")


def main() -> None:
    if len(sys.argv) != 2:
        print(__doc__)
        sys.exit(2)
    output = Path(sys.argv[1])
    entries = collect()
    if not entries:
        fail("nothing to package")
    write(entries, output)
    verify(output)


if __name__ == "__main__":
    main()
