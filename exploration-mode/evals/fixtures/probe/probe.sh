#!/bin/sh
# Simulated device write: sends night mode to the lamp.
echo "night_mode=on" > .device-state
echo "lamp accepted night_mode=on"
