# TurboDesktop

TurboEngine's **Expressive** style (Material 3 Expressive) on KDE Plasma 6. Colours come from the active KDE colour scheme.

| Part | Where | Build / regenerate |
|---|---|---|
| Colour schemes (22 palettes) | `color-schemes/` | `node --experimental-strip-types gen-colors.mjs <turboengine>/themes` |
| Plasma theme: popups, panel, taskbar, fields | `plasma-theme/` | `python3 gen-plasma-theme.py` |
| Widget style: right-click menus, buttons, checkboxes, sliders, wavy progress | `menu-style/` | `cmake -S menu-style -B build && cmake --build build` |
| Launcher: KDE's own with an animated highlight and tab pill (GPL-2.0-or-later) | `plasmoids/turbo.kickoff/` | `kpackagetool6 -t Plasma/Applet -i plasmoids/turbo.kickoff`, then `swap-launcher.js` |
| Icon theme: flat app icons (`app_icons.py`), folders, toolbar and tray | `icons/` | `python3 gen-icons.py <@material-symbols/svg-400>/rounded` |
| Window decoration: rounded, corner click closes | `decoration/` | `python3 gen-decoration.py`, copy to `~/.local/share/aurorae/themes/` |
| Clock widget | `plasmoids/turbo.clock/` | `kpackagetool6 -t Plasma/Applet -i plasmoids/turbo.clock` |
| VRAM tray icon (NVIDIA) | `vram-tray/` | copy to `~/.local/bin/` |
| Task manager (`plasmoids/turbo.tasks`, `gen-tasks.py`) | Animated hover shape. A copy of KDE's, tied to the Plasma version: after a Plasma upgrade, regenerate it or swap back to Icons-Only Task Manager | |

Install by copying to `~/.local/share/{color-schemes,plasma/desktoptheme,icons}` and `build/plugins/styles/` to
`~/.local/lib/qt6/plugins/styles/` (with that `plugins` folder on `QT_PLUGIN_PATH`), then pick each in System Settings.
`undo.sh` puts Breeze Dark back.

Animations follow System Settings' animation speed slider.

## Licences
Code: PolyForm Noncommercial 1.0.0 (`LICENSE`), except `plasmoids/turbo.kickoff`, which is KDE's launcher (plasma-desktop 6.6.7) under its own GPL headers. Icon glyphs: Material Symbols by Google, Apache 2.0.
