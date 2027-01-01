#!/usr/bin/env python3
"""Writes the two Turbo Expressive global themes (System Settings > Global Theme). Each picks the purple colour scheme,
widget style, icons, Plasma style and window decoration together. The other colours are chosen on the Colours page."""
import json, os, shutil
HERE = os.path.dirname(os.path.abspath(__file__))
for mode, label, scheme, decoration in (("dark", "Dark", "TurboExpressivePurple", "turbo-expressive"),
                                        ("light", "Light", "TurboExpressivePurpleLight", "turbo-expressive-light")):
    ident = "org.turbodesktop." + mode
    out = os.path.join(HERE, "look-and-feel", ident)
    shutil.rmtree(out, ignore_errors=True)
    os.makedirs(out + "/contents/previews")
    json.dump({"KPackageStructure": "Plasma/LookAndFeel", "X-Plasma-APIVersion": "2",
               "KPlugin": {"Id": ident, "Name": "Turbo Expressive " + label, "Version": "0.1",
                           "Description": "Material 3 Expressive, from TurboEngine", "License": "PolyForm-Noncommercial-1.0.0"}},
              open(out + "/metadata.json", "w"), indent=2)
    open(out + "/contents/defaults", "w").write(f"""[kdeglobals][KDE]
widgetStyle=TurboExpressive

[kdeglobals][General]
ColorScheme={scheme}

[kdeglobals][Icons]
Theme=turbo-expressive

[plasmarc][Theme]
name=turbo-expressive

[kwinrc][org.kde.kdecoration2]
library=org.kde.kwin.aurorae
theme=__aurorae__svg__{decoration}
""")
    shot = os.path.join(HERE, "docs", "screenshots", f"desktop-desk-launcher-{mode}.webp")
    for name in ("preview.png", "fullscreenpreview.jpg"):
        os.system(f"magick '{shot}' -resize {'600x' if name == 'preview.png' else '1440x'} '{out}/contents/previews/{name}'")
print("written", os.path.join(HERE, "look-and-feel"))
