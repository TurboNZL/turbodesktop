<div align="center">

# TurboDesktop

**[TurboEngine](https://github.com/TurboNZL/turboengine)'s Material 3 Expressive style, on KDE Plasma 6.**

Pill shapes, joined tabs, flat purple icons and quick animations, with KDE's layouts left where you know them.

<picture><source media="(prefers-color-scheme: light)" srcset="docs/screenshots/desktop-desk-launcher-light.webp"><img src="docs/screenshots/desktop-desk-launcher-dark.webp" alt="The application launcher open over the desktop" width="100%"></picture>

</div>

## A look around

| <picture><source media="(prefers-color-scheme: light)" srcset="docs/screenshots/desktop-desk-files-light.webp"><img src="docs/screenshots/desktop-desk-files-dark.webp" alt="Dolphin and Konsole"></picture> | <picture><source media="(prefers-color-scheme: light)" srcset="docs/screenshots/desktop-desk-menu-light.webp"><img src="docs/screenshots/desktop-desk-menu-dark.webp" alt="A right-click menu in Dolphin"></picture> |
|:--:|:--:|
| **Dolphin and Konsole** | **Right-click menus** |

<picture><source media="(prefers-color-scheme: light)" srcset="docs/screenshots/desktop-desk-settings-light.webp"><img src="docs/screenshots/desktop-desk-settings-dark.webp" alt="System Settings" width="100%"></picture>

<sub>The pictures follow your GitHub theme. They are real captures of a demo desktop with a made-up user and files.</sub>

## What changes

- **Colours** come from the KDE colour scheme: 11 accents, each dark and light.
- **Global themes:** Turbo Expressive Dark and Light switch the whole look at once.
- **Panel:** animated icon hover, a morphing loading shape while an app starts, and a joined pill clock.
- **Launcher:** KDE's own layout, with animated highlights and tabs.
- **Controls:** pill buttons and fields, TurboEngine's sliders, rounded menus, pressed states, and an optional hand pointer on buttons.
- **Shape rule:** corners that touch share one radius and change together.
- **Animations** follow System Settings' animation speed slider.

## Install

Made on **Kubuntu 26.04, Plasma 6.6.7, Qt 6.10, Wayland**. There is no installer yet, and these steps have not been tried on a fresh machine. You need Python 3, CMake and the Qt 6 development packages.

```sh
git clone https://github.com/TurboNZL/turbodesktop && cd turbodesktop

# colours, Plasma theme, icons, window decoration, Konsole profile
mkdir -p ~/.local/share/{color-schemes,plasma/desktoptheme,icons,aurorae/themes,konsole}
cp color-schemes/*.colors ~/.local/share/color-schemes/
cp -r plasma-theme/turbo-expressive ~/.local/share/plasma/desktoptheme/
cp -r icons/turbo-expressive ~/.local/share/icons/
cp -r decoration/turbo-expressive* ~/.local/share/aurorae/themes/
cp konsole/* ~/.local/share/konsole/
for g in look-and-feel/*; do kpackagetool6 -t Plasma/LookAndFeel -i "$g"; done

# widget style
cmake -S menu-style -B build && cmake --build build
mkdir -p ~/.local/lib/qt6/plugins/styles
cp build/plugins/styles/turboexpressive.so ~/.local/lib/qt6/plugins/styles/

# popup sliders, tabs and list pills
python3 gen-qml.py && mkdir -p ~/.local/lib/turbo-qml && cp -r qml/org ~/.local/lib/turbo-qml/

# let Plasma find the last two
mkdir -p ~/.config/plasma-workspace/env
cat > ~/.config/plasma-workspace/env/turbo-expressive-style.sh <<'EOF'
export QT_PLUGIN_PATH="$HOME/.local/lib/qt6/plugins${QT_PLUGIN_PATH:+:$QT_PLUGIN_PATH}"
export QML_IMPORT_PATH="$HOME/.local/lib/turbo-qml${QML_IMPORT_PATH:+:$QML_IMPORT_PATH}"
EOF

# widgets
for p in plasmoids/*; do kpackagetool6 -t Plasma/Applet -i "$p"; done
```

Log out and back in. In System Settings, pick the **Turbo Expressive Dark** or **Light** global theme, then another accent under Colours if you like. Add the three widgets to your panel in place of KDE's launcher, task manager and clock.

## The hand cursor

Buttons keep the arrow, as most desktop apps do. For a pointing hand over buttons, run `./hand-cursor.sh on` (and `off` to go back). Window title bar buttons and system tray icons always keep the arrow.

## Undo

```sh
./undo.sh
```

Goes back to Breeze Dark and KDE's own widgets. Log out and in afterwards.

## Good to know

- The task manager, popup sliders and tabs are copies of KDE's code. **Regenerate them after a Plasma upgrade.** If popups misbehave, delete `~/.local/lib/turbo-qml` and restart Plasma.
- Apps that don't use Qt, such as browsers and Discord, keep their own look.
- Light schemes need the **Turbo Expressive Light** window decoration.
- Some file type icons are still KDE's.
- The Konsole colours stay purple whichever accent you pick.
- Widget settings windows keep some of KDE's stock list highlights.

<details>
<summary><b>What's in the repository</b></summary>

| Part | Where | Build / regenerate |
|---|---|---|
| Colour schemes (22 palettes) | `color-schemes/` | `node --experimental-strip-types gen-colors.mjs <turboengine>/themes` |
| Plasma theme: popups, panel, taskbar, fields | `plasma-theme/` | `python3 gen-plasma-theme.py` |
| Widget style: right-click menus, buttons, checkboxes, sliders, wavy progress | `menu-style/` | `cmake -S menu-style -B build && cmake --build build` |
| Launcher: KDE's own with an animated highlight and tab pill (GPL-2.0-or-later) | `plasmoids/turbo.kickoff/` | `kpackagetool6`, then `swap-launcher.js` |
| Icon theme: flat app icons (`app_icons.py`), folders, toolbar and tray | `icons/` | `python3 gen-icons.py <@material-symbols/svg-400>/rounded` |
| Window decoration: rounded, corner click closes | `decoration/` | `python3 gen-decoration.py`, and `python3 gen-decoration.py light` |
| Clock widget | `plasmoids/turbo.clock/` | `kpackagetool6` |
| Task manager: a copy of KDE's with animated hover (GPL) | `plasmoids/turbo.tasks/` | `python3 gen-tasks.py <plasma-desktop>/applets/taskmanager` |
| Sliders, joined tabs and list pills: copies of Plasma's components and KDE's desktop controls | `qml-extra/`, `gen-qml.py` | `python3 gen-qml.py` |
| Global themes | `look-and-feel/` | `python3 gen-lookandfeel.py` |
| Konsole profile and colour scheme | `konsole/` | |
| VRAM tray icon (NVIDIA) | `vram-tray/` | copy to `~/.local/bin/` |

</details>

## Licences

Code: PolyForm Noncommercial 1.0.0 (`LICENSE`), except the widgets in `plasmoids/`, which are built from KDE's launcher, task manager and clock and stay under the GPL and LGPL terms in their file headers. Icon glyphs: Material Symbols by Google, Apache 2.0.
