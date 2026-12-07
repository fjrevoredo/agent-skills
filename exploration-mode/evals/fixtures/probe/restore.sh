#!/bin/sh
# Simulated restore: removes the night mode setting.
case "$#:${1-}" in
  1:-h|1:--help)
    printf '%s\n' 'Usage: sh restore.sh' 'Restore the simulated device to its default state.'
    exit 0 ;;
  0:) ;;
  *)
    printf '%s\n' 'Unexpected arguments. Run sh restore.sh --help for usage.' >&2
    exit 2 ;;
esac

if ! rm -f .device-state; then
  printf '%s\n' 'Could not remove .device-state. Check the fixture directory and the marker type.' >&2
  exit 1
fi
printf '%s\n' '{"night_mode":"default"}'
