#!/usr/bin/env bash
# Maakt van een skill-map een .skill-bestand (een zip) dat je in Claude kunt uploaden.
#
# Gebruik:   scripts/package-skill.sh dag-01/ai-wrapped
# Resultaat: dag-01/ICTRecht-ai-wrapped.skill
set -euo pipefail

if [ $# -ne 1 ] || [ ! -f "$1/SKILL.md" ]; then
  echo "Gebruik: $0 <pad-naar-skill-map>   (de map moet een SKILL.md bevatten)" >&2
  exit 1
fi

skill_dir="${1%/}"
skill_name="$(basename "$skill_dir")"
parent_dir="$(dirname "$skill_dir")"
out="$parent_dir/ICTRecht-$skill_name.skill"

rm -f "$out"
( cd "$parent_dir" && zip -r -X "$(basename "$out")" "$skill_name" -x '*.DS_Store' -x '*__pycache__*' )
echo "Klaar: $out"
