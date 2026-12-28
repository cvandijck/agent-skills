#!/usr/bin/env bash
# Fail when a plugin's files changed since $BASE but the version in its apm.yml did not.
# Claude Code only updates an installed plugin when its version changes, so without a new version
# the change would never reach the projects.
set -euo pipefail

base=$(git merge-base "$BASE" HEAD)
status=0
for plugin in "$@"; do
    git diff --quiet "$base" -- "$plugin" && continue
    old=$(git show "$base:$plugin/apm.yml" 2>/dev/null | sed -n 's/^version: *//p' || true)
    new=$(sed -n 's/^version: *//p' "$plugin/apm.yml")
    if [[ "$old" == "$new" ]]; then
        echo "error: $plugin changed but is still version $new; raise it in $plugin/apm.yml and run 'make pack'"
        status=1
    else
        echo "$plugin: ${old:-new} -> $new"
    fi
done
exit $status
