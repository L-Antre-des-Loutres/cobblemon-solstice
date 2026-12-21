#!/usr/bin/env bash
# Uploads one release file to CurseForge.
#
#   bash .github/scripts/curseforge_upload.sh <file> <display name> [loaders, comma-separated]
#
# Environment: CURSEFORGE_TOKEN, PROJECT, TYPE, GAME_VERSIONS, DEPENDENCIES (slugs,
# comma-separated), CHANGELOG_FILE.
#
# Loaders are CurseForge's names for them (Fabric, NeoForge), and go on the file as extra game
# versions.
set -euo pipefail

file=$1
name=$2
loaders=${3:-}
api=https://minecraft.curseforge.com/api

curl -fsS -H "X-Api-Token: $CURSEFORGE_TOKEN" "$api/game/version-types" > cf-types.json
curl -fsS -H "X-Api-Token: $CURSEFORGE_TOKEN" "$api/game/versions" > cf-versions.json

# The loaders, from the "modloader" version type.
loader_ids=$(jq -c --arg wanted "$loaders" --slurpfile types cf-types.json '
  ($wanted | split(",") | map(gsub("^\\s+|\\s+$"; "")) | map(select(. != ""))) as $names
  | ([$types[0][] | select(.slug == "modloader") | .id]) as $type
  | [$names[] as $n | [.[] | select(.gameVersionTypeID as $t | .name == $n and any($type[]; . == $t)) | .id][0]]
' cf-versions.json)
if jq -e 'any(.[]; . == null)' <<<"$loader_ids" > /dev/null; then
  echo "::error::CurseForge does not know all of these loaders: $loaders"
  exit 1
fi

# CurseForge lists the same Minecraft version several times, once per version type (mods,
# plugins, addons...), and a project only takes the IDs of its own type, which the API does not
# tell. So every type that knows all the wanted versions is a candidate, and they are tried in
# turn until one is accepted. A type that only knows the minor version ("1.21" for "1.21.1") is
# a candidate too, after the exact ones.
jq -c --arg wanted "$GAME_VERSIONS" --slurpfile types cf-types.json '
  ($wanted | split(",") | map(gsub("^\\s+|\\s+$"; "")) | map(select(. != ""))) as $names
  | ($types[0] | map({key: (.id | tostring), value: .slug}) | from_entries) as $slugs
  | group_by(.gameVersionTypeID)
  | map(. as $versions
      | ($names | map(. as $n | [$versions[] | select(.name == $n) | .id][0])) as $exact
      | ($names | map(. as $n | ($n | split(".")[0:2] | join(".")) as $minor
          | [$versions[] | select(.name == $n or .name == $minor) | .id][0])) as $loose
      | {
          type: $versions[0].gameVersionTypeID,
          slug: ($slugs[$versions[0].gameVersionTypeID | tostring] // "unlisted"),
          exact: all($exact[]; . != null),
          ids: (if all($exact[]; . != null) then $exact else $loose end)
        })
  | map(select(all(.ids[]; . != null) and .slug != "modloader"))
  | sort_by(.exact | not)
' cf-versions.json > cf-candidates.json
echo "candidate version types:"
jq -c '.[]' cf-candidates.json

[ "$(jq length cf-candidates.json)" -gt 0 ] || {
  echo "::error::CurseForge knows no version type with all of: $GAME_VERSIONS"
  exit 1
}

jq -n \
  --arg name "$name" \
  --arg type "$TYPE" \
  --rawfile changelog "$CHANGELOG_FILE" \
  --arg deps "$DEPENDENCIES" \
  '{
    displayName: $name,
    releaseType: $type,
    changelog: $changelog,
    changelogType: "markdown",
    relations: {
      projects: ($deps | split(",") | map(gsub("^\\s+|\\s+$"; "")) | map(select(. != ""))
        | map({slug: ., type: "requiredDependency"}))
    }
  }' > cf-base.json
cat cf-base.json

while read -r candidate; do
  slug=$(jq -r .slug <<<"$candidate")
  jq --argjson ids "$(jq -c .ids <<<"$candidate")" --argjson loaders "$loader_ids" \
    '.gameVersions = $ids + $loaders' cf-base.json > cf-metadata.json

  code=$(curl -sS -o cf-response.txt -w '%{http_code}' \
    -X POST "$api/projects/$PROJECT/upload-file" \
    -H "X-Api-Token: $CURSEFORGE_TOKEN" \
    -F "metadata=<cf-metadata.json;type=application/json" \
    -F "file=@$file")

  if [ "$code" = "200" ]; then
    echo "published $name as file $(jq -r .id cf-response.txt) on CurseForge project $PROJECT, with the game versions of type $slug"
    exit 0
  fi

  # 1009: these IDs belong to a version type this project does not take. Try the next.
  if [ "$(jq -r '.errorCode // empty' cf-response.txt 2>/dev/null)" = "1009" ]; then
    echo "type $slug refused: $(jq -r .errorMessage cf-response.txt)"
    continue
  fi

  echo "::error::CurseForge refused $name (HTTP $code)"
  cat cf-response.txt
  exit 1
done < <(jq -c '.[]' cf-candidates.json)

echo "::error::CurseForge refused the game versions of every candidate type for $name"
exit 1
