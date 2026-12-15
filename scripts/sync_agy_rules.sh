#!/usr/bin/env bash
# Generate Antigravity (agy) user rules from the canonical Cursor user rules.
# Usage: bash scripts/sync_agy_rules.sh [--check]
set -euo pipefail

REPO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PAIRS="response-style:response-style edit-scope:edit-scope branch-strategy:branch-strategy review-handoff-reconciliation:review-handoff docs-lookup:docs-lookup temp-validators:temp-validators itsm-tk:itsm-tk"
MODE="${1:-write}"
case "$MODE" in
  write|--check) ;;
  -h|--help) sed -n '2,3p' "$0"; exit 0 ;;
  *) echo "Unknown argument: $MODE" >&2; exit 1 ;;
esac

render() {
  awk '
    NR == 1 && $0 == "---" { fm = 1; next }
    fm == 1 {
      if ($0 == "---") {
        if (!saw_always) {
          print "Missing alwaysApply: true in frontmatter" > "/dev/stderr"
          exit 2
        }
        print "---"
        print "trigger: always_on"
        for (i = 1; i <= n; i++) print fm_lines[i]
        print "---"
        fm = 0
        next
      }
      if ($0 == "alwaysApply: true") {
        saw_always = 1
        next
      }
      fm_lines[++n] = $0
      next
    }
    {
      if (!opener && sub(/^Applies in every (Cursor )?project\./, "Applies in every Antigravity session.")) opener = 1
      gsub(/~\/\.cursor\/skills\//, "~/.gemini/config/skills/")
      gsub(/, `~\/\.cursor\/`, and `~\/\.copilot\/`/, " and `~/.gemini/`")
      gsub(/`~\/\.cursor\/`, `~\/\.copilot\/`/, "`~/.gemini/`")
      print
    }
  ' "$1"
}

[[ "$MODE" == "--check" ]] || mkdir -p "${REPO}/user-rules/agy"
stale=0
for pair in $PAIRS; do
  src="${REPO}/user-rules/cursor/${pair%%:*}.mdc"
  dest="${REPO}/user-rules/agy/${pair##*:}.md"
  if [[ ! -f "$src" ]]; then
    echo "Missing Cursor source: ${src}" >&2
    exit 1
  fi
  if [[ "$MODE" == "--check" ]]; then
    if ! cmp -s <(render "$src") "$dest"; then
      echo "Stale Antigravity rule: ${dest} (run: bash scripts/sync_agy_rules.sh)" >&2
      stale=1
    fi
  else
    render "$src" > "$dest"
    echo "Wrote ${dest}"
  fi
done
exit "$stale"
