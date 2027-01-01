#!/bin/bash
# Removes Turbo Expressive: back to Breeze Dark and the previous animation speed.
plasma-apply-colorscheme BreezeDark
kwriteconfig6 --file kdeglobals --group General --key ColorScheme --delete
kwriteconfig6 --file kdeglobals --group KDE --key AnimationDurationFactor --delete --notify
rm -f "$HOME/.config/plasma-workspace/env/turbo-expressive.sh" "$HOME"/.local/share/color-schemes/TurboExpressive*.colors
