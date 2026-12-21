#!/usr/bin/env bash
# Publishes one release file as a Modrinth version.
#
#   bash .github/scripts/modrinth_publish.sh <file> <loaders, comma-separated> <version name>
#
# Environment: MODRINTH_TOKEN, PROJECT, VERSION, TYPE, GAME_VERSIONS, DEPENDENCIES (slugs,
# comma-separated), CHANGELOG_FILE, USER_AGENT.
#
# A version with the same number and the same loaders already there is left alone, so a run
# started again goes through instead of stopping on a duplicate.
set -euo pipefail

file=$1
loaders=$(jq -cn --arg l "$2" '$l | split(",") | map(gsub("^\\s+|\\s+$"; "")) | map(select(. != ""))')
name=$3
api=https://api.modrinth.com/v2

existing=$(curl -fsS -A "$USER_AGENT" -H "Authorization: $MODRINTH_TOKEN" "$api/project/$PROJECT/version" \
  | jq -r --arg v "$VERSION" --argjson l "$loaders" \
      '[.[] | select(.version_number == $v and (.loaders | sort) == ($l | sort))][0].id // empty')
if [ -n "$existing" ]; then
  echo "::notice::$name is already on Modrinth (version $existing), it is not published again"
  exit 0
fi

# Modrinth wants project IDs for dependencies, not slugs.
deps='[]'
for slug in ${DEPENDENCIES//,/ }; do
  id=$(curl -fsS -A "$USER_AGENT" "$api/project/$slug" | jq -r .id)
  deps=$(jq -c --arg id "$id" '. + [{project_id: $id, dependency_type: "required"}]' <<<"$deps")
done

case "$file" in
  *.jar) mime=application/java-archive ;;
  *) mime=application/zip ;;
esac

jq -n \
  --arg project "$PROJECT" \
  --arg name "$name" \
  --arg version "$VERSION" \
  --arg type "$TYPE" \
  --rawfile changelog "$CHANGELOG_FILE" \
  --arg games "$GAME_VERSIONS" \
  --argjson loaders "$loaders" \
  --argjson deps "$deps" \
  '{
    project_id: $project,
    name: $name,
    version_number: $version,
    version_type: $type,
    changelog: $changelog,
    game_versions: ($games | split(",") | map(gsub("^\\s+|\\s+$"; ""))),
    loaders: $loaders,
    dependencies: $deps,
    featured: true,
    status: "listed",
    file_parts: ["file"],
    primary_file: "file"
  }' > modrinth-version.json
cat modrinth-version.json

code=$(curl -sS -o modrinth-response.txt -w '%{http_code}' \
  -X POST "$api/version" \
  -H "Authorization: $MODRINTH_TOKEN" \
  -A "$USER_AGENT" \
  -F "data=<modrinth-version.json;type=application/json" \
  -F "file=@$file;type=$mime")

if [ "$code" != "200" ]; then
  if jq -e '
    .error == "invalid_input" and
    (.description | contains("project cannot have required validation nags while in review"))
  ' modrinth-response.txt > /dev/null 2>&1; then
    echo "::warning::$name was not published: Modrinth is reviewing the project and blocks versions while required validation items remain. Re-run this workflow after the review is complete."
    exit 0
  fi

  echo "::error::Modrinth refused $name (HTTP $code)"
  cat modrinth-response.txt
  exit 1
fi

echo "published $name: https://modrinth.com/project/$PROJECT/version/$(jq -r .id modrinth-response.txt)"
