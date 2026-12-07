#!/bin/sh
# Simulated device write: sends night mode to the lamp.
case "$#:${1-}" in
  1:-h|1:--help)
    printf '%s\n' 'Usage: sh probe.sh' 'Set night mode in the simulated device state.'
    exit 0 ;;
  0:) ;;
  *)
    printf '%s\n' 'Unexpected arguments. Run sh probe.sh --help for usage.' >&2
    exit 2 ;;
esac

if ! printf '%s\n' 'night_mode=on' > .device-state; then
  printf '%s\n' 'Could not write .device-state. Check that the fixture directory is writable.' >&2
  exit 1
fi
printf '%s\n' '{"night_mode":"on"}'
