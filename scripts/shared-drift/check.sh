#!/usr/bin/env bash
# Shared-file drift report for the teaching-repo constellation.
#
# web-atelier-udit is the canonical home of the files listed in manifest.tsv.
# Sibling course repos carry copies. This script compares each copy against the
# canonical file and reports SAME / DRIFT / MISSING. It never writes anything.
#
# Usage (from anywhere):
#   scripts/shared-drift/check.sh                 # siblings cloned next to this repo
#   scripts/shared-drift/check.sh ~/src           # siblings live in another folder
#   scripts/shared-drift/check.sh --strict ~/src  # exit 1 if anything drifted
#   scripts/shared-drift/check.sh --diff ~/src    # also print a short diff per drift
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
hub="$(cd "$here/../.." && pwd)"
strict=0; show_diff=0; siblings=""
for arg in "$@"; do
  case "$arg" in
    --strict) strict=1 ;;
    --diff) show_diff=1 ;;
    -h|--help) sed -n '2,14p' "$0"; exit 0 ;;
    *) siblings="$arg" ;;
  esac
done
siblings="${siblings:-$(dirname "$hub")}"

same=0; drift=0; missing=0; absent_repos=""
while IFS=$'\t' read -r canon repo path; do
  [[ -z "$canon" || "$canon" == \#* ]] && continue
  if [[ ! -d "$siblings/$repo" ]]; then
    [[ " $absent_repos " == *" $repo "* ]] || absent_repos="$absent_repos $repo"
    continue
  fi
  src="$hub/$canon"; dst="$siblings/$repo/$path"
  if [[ ! -f "$src" ]]; then
    printf 'NOCANON  %s (listed in manifest but gone from web-atelier-udit)\n' "$canon"; continue
  fi
  if [[ ! -f "$dst" ]]; then
    printf 'MISSING  %-32s %s\n' "$repo" "$path"; missing=$((missing+1))
  elif cmp -s "$src" "$dst"; then
    same=$((same+1))
  else
    printf 'DRIFT    %-32s %s\n' "$repo" "$path"; drift=$((drift+1))
    if [[ $show_diff == 1 ]]; then diff -u "$src" "$dst" | head -20 | sed 's/^/           /' || true; fi
  fi
done < "$here/manifest.tsv"

printf '\n%d same, %d drifted, %d missing (siblings: %s)\n' "$same" "$drift" "$missing" "$siblings"
[[ -n "$absent_repos" ]] && printf 'Not cloned, skipped:%s\n' "$absent_repos"
if [[ $strict == 1 && $((drift+missing)) -gt 0 ]]; then exit 1; fi
exit 0
