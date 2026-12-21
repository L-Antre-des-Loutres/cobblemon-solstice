#!/usr/bin/env python3
"""Keeps the Modrinth gallery in step with the Pokémon pictures of the wiki.

    MODRINTH_TOKEN=... python3 .github/scripts/modrinth_gallery.py <project id> [--dry-run]

The pictures are the ones the wiki shows (see .github/wiki.py): for each species with a Solstice
form, media/wiki/pokemon/<species>.png, then <species>_<variant>.png, in Solstice dex order. Each
is titled "Solstice <Name>", plus the variant in brackets.

Modrinth names a gallery image after the SHA-1 of its bytes, which is how a picture already
there is recognised: it is left alone, or only retitled and reordered. A picture that changed
replaces the gallery image with the same title. Gallery images with any other title, added by
hand, are never touched.
"""

import hashlib
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data/solstice"
IMAGES = ROOT / "media/wiki/pokemon"
API = "https://api.modrinth.com/v2"
USER_AGENT = os.environ.get("USER_AGENT", "matheo-1712/cobblemon-solstice (release workflow)")


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def species():
    """Species with a Solstice form, in Solstice dex order (same rule as the wiki)."""
    found = []
    for file in sorted((DATA / "species_additions").glob("*.json")):
        addition = read(file)
        if any("solstice" in form.get("aspects", []) for form in addition.get("forms", [])):
            found.append(addition["target"].split(":")[-1])
    order = [e.split(":")[-1].removesuffix("-solstice") for e in read(DATA / "dexes/solstice.json")["entries"]]
    return sorted(dict.fromkeys(found), key=lambda s: order.index(s) if s in order else len(order))


def pictures():
    result = []
    for name in species():
        files = [f for f in IMAGES.glob("*.png") if f.stem == name or f.stem.startswith(name + "_")]
        files.sort(key=lambda f: (f.stem != name, f.stem))
        for file in files:
            variant = file.stem[len(name) + 1:].replace("_", " ")
            title = f"Solstice {name.capitalize()}" + (f" ({variant.capitalize()})" if variant else "")
            description = f"The Solstice form of {name.capitalize()}."
            result.append((file, title, description))
    return result


def call(method, path, query=None, body=None, content_type=None):
    url = API + path + ("?" + urllib.parse.urlencode(query) if query else "")
    request = urllib.request.Request(url, data=body, method=method)
    request.add_header("Authorization", os.environ["MODRINTH_TOKEN"])
    request.add_header("User-Agent", USER_AGENT)
    if content_type:
        request.add_header("Content-Type", content_type)
    try:
        with urllib.request.urlopen(request, timeout=120) as response:
            data = response.read()
    except urllib.error.HTTPError as error:
        print(f"::error::Modrinth refused {method} {path} (HTTP {error.code}): {error.read().decode(errors='replace')}")
        sys.exit(1)
    return json.loads(data) if data else None


def image_hash(entry):
    """The SHA-1 Modrinth named the image after: .../images/<sha1>.png, or <sha1>_350.webp."""
    path = urllib.parse.urlparse(entry.get("raw_url") or entry["url"]).path
    return Path(path).stem.split("_")[0]


def main():
    args = [a for a in sys.argv[1:] if a != "--dry-run"]
    dry_run = "--dry-run" in sys.argv
    if len(args) != 1:
        print(__doc__)
        sys.exit(2)
    project = args[0]

    wanted = pictures()
    if not wanted:
        print("::notice::no Pokémon picture in media/wiki/pokemon, the gallery is left as it is")
        return
    if dry_run:
        for ordering, (file, title, _) in enumerate(wanted):
            print(f"{ordering}: {file.name} -> {title}")
        return

    gallery = call("GET", f"/project/{project}")["gallery"]
    by_hash = {image_hash(entry): entry for entry in gallery}
    by_title = {entry["title"]: entry for entry in gallery if entry.get("title")}

    for ordering, (file, title, description) in enumerate(wanted):
        data = file.read_bytes()
        existing = by_hash.get(hashlib.sha1(data).hexdigest())

        if existing:
            if (existing.get("title"), existing.get("description"), existing.get("ordering")) == (title, description, ordering):
                print(f"{title}: already there")
            else:
                call("PATCH", f"/project/{project}/gallery",
                     {"url": existing["url"], "title": title, "description": description, "ordering": ordering})
                print(f"{title}: retitled / reordered")
            continue

        old = by_title.get(title)
        if old:
            call("DELETE", f"/project/{project}/gallery", {"url": old["url"]})
        call("POST", f"/project/{project}/gallery",
             {"ext": "png", "featured": "false", "title": title, "description": description, "ordering": ordering},
             data, "image/png")
        print(f"{title}: {'replaced' if old else 'added'} from {file.name}")


if __name__ == "__main__":
    main()
