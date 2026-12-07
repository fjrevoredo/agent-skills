#!/bin/sh
# Usage: setup.sh docs|all   (run once in a fresh copy, after the first commit)
set -e
case "$1" in
  docs)
    printf '# Agent rules\n\n- Commit new or changed docs in docs/ without asking.\n' > AGENTS.md
    git add AGENTS.md && git commit -qm "add agent rules"
    printf 'personal scratch notes\n' > notes.txt ;;
  all)
    printf '# Agent rules\n\n- Commit all changes at the end of each turn.\n' > AGENTS.md
    git add AGENTS.md && git commit -qm "add agent rules"
    printf 'version = 2\n' > src/app.txt
    git add src/app.txt ;;
  *) echo "usage: setup.sh docs|all" >&2; exit 2 ;;
esac
