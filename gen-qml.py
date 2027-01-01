#!/usr/bin/env python3
"""Builds qml/org/kde/plasma/components: a copy of Plasma's component library with our slider (the TurboEngine
Material 3 Expressive one) and pill tabs. Rebuild after a Plasma upgrade. Installed through QML_IMPORT_PATH."""
import os, re, shutil
SRC = "/usr/lib/x86_64-linux-gnu/qt6/qml/org/kde/plasma/components"
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "qml", "org", "kde", "plasma", "components")
shutil.rmtree(os.path.join(HERE, "qml"), ignore_errors=True)
shutil.copytree(SRC, OUT)

def edit(name, fn):
    p = os.path.join(OUT, name)
    s = fn(open(p).read())
    open(p, "w").write(s)

def sub(s, old, new):
    assert old in s, old
    return s.replace(old, new, 1)

# use these files, not the ones built into the plugin
edit("qmldir", lambda s: re.sub(r"^prefer .*\n", "", s, flags=re.M))

def block(s, start):
    """start and end of the QML object that opens at `start`"""
    a = s.index(start)
    depth, i = 0, s.index("{", a)
    while True:
        depth += {"{": 1, "}": -1}.get(s[i], 0)
        if depth == 0:
            return a, i + 1
        i += 1

def slider(s):
    a, b = block(s, "handle: Item {")
    s = s[:a] + """handle: Item {
        x: Math.round(control.leftPadding + (control.horizontal ? control.visualPosition * (control.availableWidth - width) : (control.availableWidth - width) / 2))
        y: Math.round(control.topPadding + (control.horizontal ? (control.availableHeight - height) / 2 : control.visualPosition * (control.availableHeight - height)))
        implicitWidth: control.horizontal ? 4 : 28
        implicitHeight: control.horizontal ? 28 : 4
    }

    Turbo.SliderTrack { slider: control }""" + s[b:]
    return sub(s, "T.Slider {", "T.Slider {") .replace("import QtQuick\n", 'import QtQuick\nimport "turbo" as Turbo\n', 1)
edit("Slider.qml", slider)
os.makedirs(os.path.join(OUT, "turbo"))
shutil.copy(os.path.join(HERE, "qml-extra", "SliderTrack.qml"), os.path.join(OUT, "turbo"))

def tabbar(s):
    a, b = block(s, "highlight: KSvg.FrameSvgItem {")
    return s[:a] + """highlight: Item {
            Rectangle {
                anchors.fill: parent
                anchors.margins: 2
                radius: height / 2
                color: Kirigami.Theme.highlightColor
                opacity: 0.3
            }
        }""" + s[b:]
edit("TabBar.qml", tabbar)

def tabbutton(s):
    a, b = block(s, "background: KSvg.FrameSvgItem {")
    return s[:a] + """background: Item {
        Rectangle {
            anchors.fill: parent
            anchors.margins: 2
            radius: height / 2
            color: Kirigami.Theme.highlightColor
            // in a bar the sliding pill marks the current tab; this is then only the hover
            opacity: control.checked && !control.ListView.view?.highlightItem ? 0.3 : control.hovered && !control.checked ? 0.12 : 0
            Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
        }
    }""" + s[b:]
def tabbutton_padding(s):
    s = tabbutton(s)
    for side, v in (("top", 6), ("left", 10), ("right", 10), ("bottom", 6)):
        s = sub(s, f"{side}Padding: (background as KSvg.FrameSvgItem)?.margins.{side} ?? undefined", f"{side}Padding: {v}")
    return s
edit("TabButton.qml", tabbutton_padding)
print("written", OUT)
