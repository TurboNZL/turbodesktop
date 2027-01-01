# TurboDesktop

TurboEngine's **Expressive** style (Material 3 Expressive) on KDE Plasma 6. Colours come from the active KDE colour scheme.

| Part | Where | Build / regenerate |
|---|---|---|
| Colour schemes (22 palettes) | `color-schemes/` | `node --experimental-strip-types gen-colors.mjs <turboengine>/themes` |
| Plasma theme: popups, panel, taskbar, fields | `plasma-theme/` | `python3 gen-plasma-theme.py` |
| Widget style: right-click menus, buttons, checkboxes, sliders, wavy progress | `menu-style/` | `cmake -S menu-style -B build && cmake --build build` |
| Icon theme: flat app icons (`app_icons.py`), folders, toolbar and tray | `icons/` | `python3 gen-icons.py <@material-symbols/svg-400>/rounded` |
| VRAM tray icon (NVIDIA) | `vram-tray/` | copy to `~/.local/bin/` |

Install by copying to `~/.local/share/{color-schemes,plasma/desktoptheme,icons}` and `build/plugins/styles/` to
`~/.local/lib/qt6/plugins/styles/` (with that `plugins` folder on `QT_PLUGIN_PATH`), then pick each in System Settings.
`undo.sh` puts Breeze Dark back.

Animations follow System Settings' animation speed slider.

## Licences
Code: PolyForm Noncommercial 1.0.0 (`LICENSE`). Icon glyphs: Material Symbols by Google, Apache 2.0.
