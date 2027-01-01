#!/bin/bash
# Removes Turbo Expressive: back to Breeze Dark.
plasma-apply-colorscheme BreezeDark
rm -f "$HOME/.config/turbodesktop-no-hand"
rm -rf "$HOME"/.local/share/plasma/look-and-feel/org.turbodesktop.*   # the global themes
kwriteconfig6 --file kdeglobals --group General --key ColorScheme --delete
rm -f "$HOME"/.local/share/color-schemes/TurboExpressive*.colors
plasma-apply-desktoptheme kubuntu-dark
kwriteconfig6 --file plasmarc --group Theme --key name --delete
rm -rf "$HOME/.local/share/plasma/desktoptheme/turbo-expressive"
kwriteconfig6 --file kdeglobals --group KDE --key widgetStyle --delete --notify
rm -f "$HOME/.config/plasma-workspace/env/turbo-expressive-style.sh" "$HOME/.local/lib/qt6/plugins/styles/turboexpressive.so"
rm -rf "$HOME/.local/lib/turbo-qml"; systemctl --user unset-environment QML_IMPORT_PATH   # stock slider and tabs, from the next plasmashell start
/usr/lib/x86_64-linux-gnu/libexec/plasma-changeicons breeze-dark
kwriteconfig6 --file kdeglobals --group Icons --key Theme --delete --notify
rm -rf "$HOME/.local/share/icons/turbo-expressive"
cp "$(dirname "$0")/vram-tray/vram-tray.original.py" "$HOME/.local/bin/vram-tray.py"   # old tray icon, from your next login
# stock launcher back (its pinned favorites return to the defaults)
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat "$(dirname "$0")/swap-launcher.js"); swap('turbo.kickoff','org.kde.plasma.kickoff')"
kpackagetool6 -t Plasma/Applet -r turbo.kickoff
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat "$(dirname "$0")/swap-launcher.js"); swap('turbo.clock','org.kde.plasma.digitalclock')"
kpackagetool6 -t Plasma/Applet -r turbo.clock
qdbus6 org.kde.plasmashell /PlasmaShell org.kde.PlasmaShell.evaluateScript "$(cat "$(dirname "$0")/swap-launcher.js"); swap('turbo.tasks','org.kde.plasma.icontasks')"
kpackagetool6 -t Plasma/Applet -r turbo.tasks
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key library --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key theme --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSize --delete
kwriteconfig6 --file kwinrc --group org.kde.kdecoration2 --key BorderSizeAuto --delete
qdbus6 org.kde.KWin /KWin reconfigure
rm -rf "$HOME"/.local/share/aurorae/themes/turbo-expressive*
for k in font menuFont toolBarFont smallestReadableFont; do kwriteconfig6 --file kdeglobals --group General --key $k --delete; done   # KDE's default fonts
kwriteconfig6 --file kdeglobals --group WM --key activeFont --delete --notify
kwriteconfig6 --file konsolerc --group "Desktop Entry" --key DefaultProfile --delete
rm -f "$HOME"/.local/share/konsole/TurboExpressive.*
