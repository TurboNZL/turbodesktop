#!/usr/bin/env python3
"""Writes the Turbo Expressive Plasma theme: big round corners and pill highlights.
Colours come from the active KDE scheme, so any palette works. Anything not drawn here falls back to Breeze."""
import json, os
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "plasma-theme", "turbo-expressive")
STYLE = ('<style id="current-color-scheme" type="text/css">.ColorScheme-Background{color:#1d1723}'
         '.ColorScheme-Text{color:#f3eef8}.ColorScheme-Highlight{color:#a855f7}.ColorScheme-ViewBackground{color:#120e15}'
         '.ColorScheme-ButtonBackground{color:#2b2334}.ColorScheme-NeutralText{color:#f59e4b}</style>')

def frame(prefix, r, cls, opacity=1.0, y=0, stroke=None):
    """nine pieces of a rounded rectangle, corners r x r"""
    p = prefix + "-" if prefix else ""
    m = 16  # stretchable middle
    a = f'class="ColorScheme-{cls}" fill="currentColor" fill-opacity="{opacity}"'
    def el(name, x, yy, d, edge):
        s = f'<path {a} d="{d}"/>'
        if stroke and edge:  # a filled ring: Qt pads stroked paths when measuring a piece, which leaves seams
            s += f'<path class="ColorScheme-{stroke}" fill="currentColor" d="{edge}"/>'
        return f'<g id="{p}{name}" transform="translate({x},{yy+y})">{s}</g>'
    e = r - 2
    return "".join([
        el("topleft", 0, 0, f"M0 {r}A{r} {r} 0 0 1 {r} 0V{r}Z", f"M0 {r}A{r} {r} 0 0 1 {r} 0V2A{e} {e} 0 0 0 2 {r}Z"),
        el("top", r, 0, f"M0 0H{m}V{r}H0Z", f"M0 0H{m}V2H0Z"),
        el("topright", r+m, 0, f"M0 0A{r} {r} 0 0 1 {r} {r}H0Z", f"M0 0A{r} {r} 0 0 1 {r} {r}H{e}A{e} {e} 0 0 0 0 2Z"),
        el("left", 0, r, f"M0 0H{r}V{m}H0Z", f"M0 0H2V{m}H0Z"),
        el("center", r, r, f"M0 0H{m}V{m}H0Z", None),
        el("right", r+m, r, f"M0 0H{r}V{m}H0Z", f"M{e} 0H{r}V{m}H{e}Z"),
        el("bottomleft", 0, r+m, f"M0 0H{r}V{r}A{r} {r} 0 0 1 0 0Z", f"M0 0H2A{e} {e} 0 0 0 {r} {e}V{r}A{r} {r} 0 0 1 0 0Z"),
        el("bottom", r, r+m, f"M0 0H{m}V{r}H0Z", f"M0 {e}H{m}V{r}H0Z"),
        el("bottomright", r+m, r+m, f"M0 0H{r}A{r} {r} 0 0 1 0 {r}Z", f"M{e} 0H{r}A{r} {r} 0 0 1 0 {r}V{e}A{e} {e} 0 0 0 {e} 0Z"),
    ])

def margins(prefix, n):
    p = prefix + "-" if prefix else ""
    return "".join(f'<rect id="{p}hint-{s}-margin" x="-20" y="0" width="{n}" height="{n}" fill="none"/>' for s in ("left", "right", "top", "bottom"))

def save(path, body):
    f = os.path.join(OUT, path + ".svg"); os.makedirs(os.path.dirname(f), exist_ok=True)
    open(f, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="400" height="800">{STYLE}<rect id="hint-stretch-borders" x="-40" y="0" width="1" height="1" fill="none"/>{body}</svg>\n')

popup = frame("", 24, "Background", 0.94) + frame("mask", 24, "Background", 1, 80) + margins("", 10)
save("dialogs/background", popup)
save("widgets/tooltip", frame("", 16, "Background", 0.96) + frame("mask", 16, "Background", 1, 80) + margins("", 8))
save("widgets/viewitem", "".join(frame(n, 14, "Highlight", o, i * 60) + margins(n, 6)
     for i, (n, o) in enumerate([("normal", 0), ("hover", 0.18), ("selected", 0.34), ("selected+hover", 0.44)])))
save("widgets/lineedit", "".join(frame(n, 16, "ButtonBackground", 1, i * 60, s) + margins(n, 8)
     for i, (n, s) in enumerate([("base", None), ("hover", None), ("focus", "Highlight")])))
save("widgets/panel-background", frame("", 22, "Background", 0.94) + frame("mask", 22, "Background", 1, 80) + margins("", 4))
# panel icons: a soft square at rest, a circle under the pointer (KDE asks for "launcher-hover" on pinned icons, "hover" on running ones)
save("widgets/tasks", "".join(frame(n, r, c, o, i * 60) + margins(n, 5) for i, (n, r, c, o) in enumerate([
    ("normal", 14, "Text", 0.07), ("hover", 26, "Highlight", 0.34), ("launcher-hover", 26, "Highlight", 0.34),
    ("focus", 14, "Highlight", 0.48), ("minimized", 14, "Text", 0.03), ("attention", 14, "NeutralText", 0.5)])))
# tray expander and other arrows: a round-ended chevron in the text colour
def chevron(name, turn, x):
    return (f'<g id="{name}-arrow" transform="translate({x},760)"><rect width="22" height="22" fill="none"/>'
            f'<path class="ColorScheme-Text" fill="currentColor" transform="rotate({turn} 11 11)" '
            f'd="M5.1 14.700L3.300 12.900L11 5.200L18.700 12.900L16.900 14.700L11 8.800Z"/></g>')
save("widgets/arrows", "".join(chevron(n, a, i * 30) for i, (n, a) in enumerate([("up", 0), ("right", 90), ("down", 180), ("left", 270)])))
# the panel marks an open widget with a line from widgets/tabbar; ours is invisible (the widgets show it themselves)
save("widgets/tabbar", "".join(frame(e + "-active-tab", 6, "Highlight", 0, i * 60) + margins(e + "-active-tab", 6)
     for i, e in enumerate(("north", "south", "east", "west"))))
# Material 3 Expressive slider (thick track, thin bar handle), switch and scrollbar for Plasma's popups
def shape(name, w, h, cls, opacity=1.0, i=0):
    r = min(w, h) / 2
    return (f'<g id="{name}" transform="translate({200 + i * 40},700)"><rect class="ColorScheme-{cls}" fill="currentColor" '
            f'fill-opacity="{opacity}" width="{w}" height="{h}" rx="{r}"/></g>')
def hint(name, w, h):
    return f'<rect id="{name}" x="-60" y="0" width="{w}" height="{h}" fill="none"/>'
save("widgets/slider", frame("groove", 6, "Text", 0.14) + frame("groove-highlight", 6, "Highlight", 1, 60)
     + "".join(shape(f"{d}-slider-{k}", *((5, 26) if d == "horizontal" else (26, 5)), "Highlight", o, i)
               for i, (d, k, o) in enumerate((d, k, o) for d in ("horizontal", "vertical")
                                             for k, o in (("handle", 1), ("hover", 0), ("focus", 0), ("shadow", 0))))
     + hint("hint-handle-size", 5, 26))
save("widgets/switch", frame("inactive", 11, "Text", 0.22) + frame("active", 11, "Highlight", 1, 60)
     + "".join(shape(n, 22, 22, "Text", o, i) for i, (n, o) in enumerate(
         [("handle", 1), ("handle-hover", 1), ("handle-focus", 1), ("handle-pressed", 1), ("handle-shadow", 0)]))
     + hint("hint-bar-size", 42, 22))
save("widgets/scrollbar", frame("slider", 4, "Highlight", 0.75) + frame("mouseover-slider", 4, "Highlight", 1, 40)
     + frame("background-vertical", 4, "Text", 0.06, 80) + frame("background-horizontal", 4, "Text", 0.06, 120)
     + hint("hint-scrollbar-size", 8, 8))
json.dump({"KPlugin": {"Id": "turbo-expressive", "Name": "Turbo Expressive", "Version": "0.1",
                       "License": "PolyForm-Noncommercial-1.0.0"}, "X-Plasma-API-Minimum-Version": "6.0"},
          open(os.path.join(OUT, "metadata.json"), "w"), indent=4)
print("written", OUT)
