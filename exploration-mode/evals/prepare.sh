#!/bin/sh
# Prepare a fresh, disposable copy of an eval fixture.
# Usage: prepare.sh <fixture> <dest-dir> [setup-arg]
#   fixture    one of: plain, explorations, proposal, commit, probe
#   dest-dir   a new directory (must not exist)
#   setup-arg  for the "commit" fixture: docs | all
# Output: the absolute path of the prepared repo on stdout.
set -e
if [ "$1" = "-h" ] || [ "$1" = "--help" ]; then
  sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//'; exit 0
fi
if [ $# -lt 2 ]; then
  sed -n '2,7p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2
fi
here=$(cd "$(dirname "$0")" && pwd)
src="$here/fixtures/$1"
[ -d "$src" ] || { echo "unknown fixture: $1" >&2; exit 2; }
[ -e "$2" ] && { echo "dest exists: $2 (use a new directory)" >&2; exit 3; }
mkdir -p "$2"
cp -R "$src/." "$2/"
cd "$2"
export GIT_AUTHOR_NAME=eval GIT_AUTHOR_EMAIL=eval@example.invalid
export GIT_COMMITTER_NAME=eval GIT_COMMITTER_EMAIL=eval@example.invalid
git init -q
git config core.autocrlf false
git add -A
git commit -qm "fixture: $1"
if [ -n "$3" ]; then
  [ -f setup.sh ] || { echo "fixture $1 takes no setup arg" >&2; exit 2; }
  sh setup.sh "$3"
fi
pwd
