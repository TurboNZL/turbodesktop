#!/usr/bin/env python3
"""Writes the Turbo Expressive window decoration (an Aurorae SVG theme).
The close button reaches the very top-right corner, so clicking in the corner closes the window.
Aurorae cannot take its title colour from the colour scheme, so light schemes get their own copy: gen-decoration.py light"""
import configparser, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
LIGHT = sys.argv[1:] == ["light"]
NAME = "turbo-expressive" + ("-light" if LIGHT else "")
OUT = os.path.join(HERE, "decoration", NAME)
PAD, R, TITLE, BW = 18, 12, 28, 30          # shadow, corner radius, title bar height (Breeze's size), button width
INSET = 4                                   # button pill inset: its radius R - INSET is concentric with the window corner
kde = configparser.ConfigParser(strict=False, interpolation=None)
kde.read(os.path.join(HERE, "color-schemes", "TurboExpressivePurpleLight.colors") if LIGHT else os.path.expanduser("~/.config/kdeglobals"))
def colour(key, default):
    return kde.get("WM", key, fallback=default)
STYLE = ('<style id="current-color-scheme" type="text/css">.ColorScheme-Background{color:#1d1723}'
         '.ColorScheme-Text{color:#f3eef8}.ColorScheme-Highlight{color:#a855f7}.ColorScheme-NegativeText{color:#f2606f}</style>')

def grad(kind, gid, attrs, stops):
    s = "".join(f'<stop offset="{o}" stop-color="#000000" stop-opacity="{a}"/>' for o, a in stops)
    return f'<{kind}Gradient id="{gid}" gradientUnits="userSpaceOnUse" {attrs}>{s}</{kind}Gradient>'

def frame(prefix, strength):
    c = PAD + R; m = 16; defs, body = [], []
    def piece(name, x, y, w, h, shadow, fill=""):
        body.append(f'<g id="{prefix}-{name}" transform="translate({x},{y})"><rect width="{w}" height="{h}" fill="none"/>{shadow}{fill}</g>')
    def radial(name, cx, cy, inner):
        gid = f"{prefix}-g-{name}"
        defs.append(grad("radial", gid, f'cx="{cx}" cy="{cy}" r="{inner + PAD}" fx="{cx}" fy="{cy}"',
                         [(0, strength), (inner / (inner + PAD), strength), ((inner + PAD * .45) / (inner + PAD), strength * .35), (1, 0)]))
        return gid
    def linear(name, x1, y1, x2, y2):
        gid = f"{prefix}-g-{name}"
        defs.append(grad("linear", gid, f'x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}"', [(0, strength), (.45, strength * .35), (1, 0)]))
        return gid
    bar = 'class="ColorScheme-Background" fill="currentColor"'
    # top corners: rounded title bar over its shadow (the shadow is cut out under the bar so it does not show through)
    tl = radial("tl", c, c, R)
    piece("topleft", 0, 0, c, c, f'<path fill="url(#{tl})" d="M0 0H{c}V{PAD}H{c}A{R} {R} 0 0 0 {PAD} {c}V{c}H0Z"/>',
          f'<path {bar} d="M{PAD} {c}A{R} {R} 0 0 1 {c} {PAD}V{c}Z"/>')
    tr = radial("tr", 0, c, R)
    piece("topright", c + m, 0, c, c, f'<path fill="url(#{tr})" d="M0 0H{c}V{c}H{R}V{c}A{R} {R} 0 0 0 0 {PAD}Z"/>',
          f'<path {bar} d="M0 {PAD}A{R} {R} 0 0 1 {R} {c}H0Z"/>')
    piece("top", c, 0, m, c, f'<rect width="{m}" height="{PAD}" fill="url(#{linear("t", 0, PAD, 0, 0)})"/>',
          f'<rect {bar} y="{PAD}" width="{m}" height="{R}"/>')
    piece("left", 0, c, c, m, f'<rect width="{PAD}" height="{m}" fill="url(#{linear("l", PAD, 0, 0, 0)})"/>', f'<rect {bar} x="{PAD}" width="{R}" height="{m}"/>')
    piece("right", c + m, c, c, m, f'<rect x="{R}" width="{PAD}" height="{m}" fill="url(#{linear("r", R, 0, R + PAD, 0)})"/>', f'<rect {bar} width="{R}" height="{m}"/>')
    piece("center", c, c, m, m, "", f'<rect {bar} width="{m}" height="{m}"/>')
    by = c + m
    piece("bottom", c, by, m, c, f'<rect y="{R}" width="{m}" height="{PAD}" fill="url(#{linear("b", 0, R, 0, R + PAD)})"/>', f'<rect {bar} width="{m}" height="{R}"/>')
    piece("bottomleft", 0, by, c, c, f'<path fill="url(#{radial("bl", c, R, 0)})" d="M0 0H{PAD}V{R}H{c}V{c}H0Z"/>',
          f'<path {bar} d="M{PAD} 0H{c}V{R}H{PAD + 6}A6 6 0 0 1 {PAD} {R - 6}Z"/>')
    piece("bottomright", c + m, by, c, c, f'<path fill="url(#{radial("br", 0, R, 0)})" d="M{R} 0H{c}V{c}H0V{R}H{R}Z"/>',
          f'<path {bar} d="M0 0H{R}V{R - 6}A6 6 0 0 1 {R - 6} {R}H0Z"/>')
    return "".join(defs), "".join(body)

def save(name, body, defs=""):
    open(os.path.join(OUT, name), "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600">{STYLE}<defs>{defs}</defs>{body}</svg>\n')

def button(name, glyph, hover_cls):
    w, h, pr = BW, TITLE, R - INSET
    pill = lambda cls, op: f'<rect class="ColorScheme-{cls}" fill="currentColor" fill-opacity="{op}" x="3" y="{INSET}" width="{w - 3 - INSET}" height="{h - 2 * INSET}" rx="{pr}"/>'
    cx, cy = 3 + (w - 3 - INSET) / 2, h / 2
    mark = lambda cls, op: (f'<path class="ColorScheme-{cls}" stroke="currentColor" stroke-opacity="{op}" fill="none" stroke-width="1.8" '
                            f'stroke-linecap="round" stroke-linejoin="round" transform="translate({cx},{cy})" d="{glyph}"/>')
    states = [("active", "", mark("Text", 1)), ("inactive", "", mark("Text", .45)), ("deactivated", "", mark("Text", .25)),
              ("hover", pill(hover_cls, .9 if hover_cls == "NegativeText" else .28), mark("Text", 1)),
              ("hover-inactive", pill(hover_cls, .7 if hover_cls == "NegativeText" else .2), mark("Text", 1)),
              ("pressed", pill(hover_cls, 1 if hover_cls == "NegativeText" else .5), mark("Text", 1)),
              ("pressed-inactive", pill(hover_cls, .8 if hover_cls == "NegativeText" else .4), mark("Text", 1))]
    save(name + ".svg", "".join(f'<g id="{s}-center" transform="translate({i * (w + 4)},0)"><rect width="{w}" height="{h}" fill="none"/>{bg}{fg}</g>'
                                for i, (s, bg, fg) in enumerate(states)))

os.makedirs(OUT, exist_ok=True)
d1, b1 = frame("decoration", .34); d2, b2 = frame("decoration-inactive", .22)
save("decoration.svg", b1 + b2 + '<rect id="hint-stretch-borders" x="-20" width="1" height="1" fill="none"/>'
     '<rect id="decoration-maximized-center" class="ColorScheme-Background" fill="currentColor" x="300" y="300" width="32" height="32"/>', d1 + d2)
button("close", "M-4.5 -4.5L4.5 4.5M4.5 -4.5L-4.5 4.5", "NegativeText")
button("minimize", "M-5 2.5L0 -2.5L5 2.5" if False else "M-5 -2L0 3L5 -2", "Highlight")
button("maximize", "M-5 2L0 -3L5 2", "Highlight")
button("restore", "M0 -5.5L5.5 0L0 5.5L-5.5 0Z", "Highlight")
open(os.path.join(OUT, NAME + "rc"), "w").write(f"""[General]
TitleAlignment=Center
TitleVerticalAlignment=Center
ActiveTextColor={colour("activeforeground", "243,238,248")}
InactiveTextColor={colour("inactiveforeground", "160,150,170")}
Animation=110

[Layout]
BorderLeft=0
BorderRight=0
BorderBottom=0
TitleHeight={TITLE}
TitleEdgeTop=0
TitleEdgeBottom=0
TitleEdgeLeft=6
TitleEdgeRight=0
TitleEdgeTopMaximized=0
TitleEdgeBottomMaximized=0
TitleEdgeLeftMaximized=6
TitleEdgeRightMaximized=0
TitleBorderLeft=8
TitleBorderRight=8
ButtonWidth={BW}
ButtonWidthMenu=18
ButtonHeight={TITLE}
ButtonSpacing=0
ButtonMarginTop=0
ExplicitButtonSpacer=8
PaddingTop={PAD}
PaddingBottom={PAD}
PaddingLeft={PAD}
PaddingRight={PAD}
""")
open(os.path.join(OUT, "metadata.desktop"), "w").write(f"[Desktop Entry]\nName=Turbo Expressive{' Light' if LIGHT else ''}\nX-KDE-PluginInfo-Name={NAME}\nX-KDE-PluginInfo-License=PolyForm-Noncommercial-1.0.0\n")
print("written", OUT)
