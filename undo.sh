#!/bin/bash
# Removes Turbo Expressive: back to Breeze Dark.
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat /home/lukag/m3e-plasma/turboengine/swap-launcher.js); swap('turbo.launcher','org.kde.plasma.kickoff')"
kpackagetool6 -t Plasma/Applet -r turbo.launcher
plasma-apply-colorscheme BreezeDark
kwriteconfig6 --file kdeglobals --group General --key ColorScheme --delete
rm -f "$HOME"/.local/share/color-schemes/TurboExpressive*.colors
