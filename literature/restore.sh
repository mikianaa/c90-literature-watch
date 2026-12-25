#!/usr/bin/env bash
# Restore last research artifact (same branch, read-only). No downloaded code is run.
set -euo pipefail
mkdir -p reports/previous
runs=$(gh run list --repo "$GITHUB_REPOSITORY" --workflow watch.yml --branch "$GITHUB_REF_NAME" --status success --limit 30 --json databaseId --jq '.[].databaseId')
for id in $runs; do
  artifacts=$(gh api "repos/$GITHUB_REPOSITORY/actions/runs/$id/artifacts?per_page=100")
  state=$(jq -r '[.artifacts[] | select(.name == "c90-research-ledger")] | if length == 0 then "absent" elif .[0].expired then "expired" else "available" end' <<< "$artifacts")
  case "$state" in
    available)
      gh run download "$id" --repo "$GITHUB_REPOSITORY" --name c90-research-ledger --dir reports/previous
      test -f reports/previous/ledger.json
      echo "Restored ledger from run $id"
      exit 0;;
    expired)
      echo "Previous ledger artifact expired; recover from a saved copy rather than silently resetting." >&2
      exit 1;;
  esac
done
echo "No research ledger found in 30 recent successful same-branch runs; initializing first ledger."
