#!/bin/bash
# Removes Turbo Expressive: back to Breeze Dark.
plasma-apply-colorscheme BreezeDark
kwriteconfig6 --file kdeglobals --group General --key ColorScheme --delete
rm -f "$HOME"/.local/share/color-schemes/TurboExpressive*.colors
plasma-apply-desktoptheme kubuntu-dark
kwriteconfig6 --file plasmarc --group Theme --key name --delete
rm -rf "$HOME/.local/share/plasma/desktoptheme/turbo-expressive"
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle --delete --notify
rm -f "$HOME/.config/plasma-workspace/env/turbo-expressive-style.sh" "$HOME/.local/lib/qt6/plugins/styles/turboexpressive.so"
/usr/lib/x86_64-linux-gnu/libexec/plasma-changeicons breeze-dark
kwriteconfig6 --file kdeglobals --group Icons --key Theme --delete --notify
rm -rf "$HOME/.local/share/icons/turbo-expressive"
cp "$(dirname "$0")/vram-tray/vram-tray.original.py" "$HOME/.local/bin/vram-tray.py"   # old tray icon, from your next login
