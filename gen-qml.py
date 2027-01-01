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
    return s[:a] + "highlight: Item {}" + s[b:]
edit("TabBar.qml", tabbar)

def tabbutton(s):
    a, b = block(s, "background: KSvg.FrameSvgItem {")
    return s[:a] + """background: Rectangle {
        // A joined group, the clock's shape system: full outer ends, and one radius per join read by both
        // neighbours. It rounds off when the tab on either side of the join is current or hovered.
        readonly property int at: control.T.TabBar.index
        readonly property var bar: control.T.TabBar.tabBar
        readonly property int count: bar ? bar.count : 1
        function lit(i) { const t = bar?.itemAt(i); return !!t && t.hovered }
        function held(i) { const t = bar?.itemAt(i); return !!t && t.down }
        // held down, the tab squares up, and so does the neighbour's side of each join
        property real outer: control.down ? 7 : height / 2
        Behavior on outer { NumberAnimation { duration: control.down ? 0 : Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        scale: control.down ? 0.96 : 1
        Behavior on scale { NumberAnimation { duration: control.down ? 0 : Kirigami.Units.longDuration; easing.type: Easing.OutBack } }
        // like the clock: small matching corners at rest, rounding only under the pointer; the current tab is shown by fill
        property real before: at > 0 && (control.down || held(at - 1)) ? 7 : at > 0 && (control.hovered || lit(at - 1)) ? height / 2 : 5
        property real after: at < count - 1 && (control.down || held(at + 1)) ? 7 : at < count - 1 && (control.hovered || lit(at + 1)) ? height / 2 : 5
        Behavior on before { NumberAnimation { duration: control.down || held(at - 1) ? 0 : Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        Behavior on after { NumberAnimation { duration: control.down || held(at + 1) ? 0 : Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        x: at > 0 ? 1 : 0
        width: control.width - x - (at < count - 1 ? 1 : 0)
        y: control.topInset
        height: control.height - control.topInset - control.bottomInset
        topLeftRadius: at <= 0 ? outer : before
        bottomLeftRadius: topLeftRadius
        topRightRadius: at >= count - 1 ? outer : after
        bottomRightRadius: topRightRadius
        // dark tabs deepen the accent; light ones tint it, so their dark text still reads
        color: control.down ? Qt.alpha(Kirigami.Theme.highlightColor, 0.65)
             : control.checked ? (Kirigami.Theme.textColor.hslLightness < 0.5 ? Qt.alpha(Kirigami.Theme.highlightColor, 0.4) : Qt.darker(Kirigami.Theme.highlightColor, 1.35))
             : Qt.alpha(Kirigami.Theme.highlightColor, control.hovered ? 0.3 : 0.15)
        Behavior on color { ColorAnimation { duration: Kirigami.Units.longDuration } }
    }""" + s[b:]
def tabbutton_padding(s):
    s = tabbutton(s)
    for side, v in (("top", 6), ("left", 10), ("right", 10), ("bottom", 6)):
        s = sub(s, f"{side}Padding: (background as KSvg.FrameSvgItem)?.margins.{side} ?? undefined", f"{side}Padding: {v}")
    return s
edit("TabButton.qml", tabbutton_padding)
# KDE's desktop controls (System Settings and other QML apps): list highlights become pills
DESK_SRC, DESK = "/usr/lib/x86_64-linux-gnu/qt6/qml/org/kde/desktop", os.path.join(HERE, "qml", "org", "kde", "desktop")
shutil.copytree(DESK_SRC, DESK)
for d, _, files in os.walk(DESK):
    if "qmldir" in files:
        p = os.path.join(d, "qmldir")
        s = re.sub(r"^prefer .*\n", "", open(p).read(), flags=re.M)
        open(p, "w").write(s)
p = os.path.join(DESK, "private", "DefaultListItemBackground.qml")
s = sub(open(p).read(), "radius: background.hasInset ? Kirigami.Units.cornerRadius : 0", "radius: background.hasInset ? Math.min(height / 2, 20) : 0")
# a soft pill like Dolphin's sidebar, so a purple icon still shows on the selected row
s = sub(s, "readonly property color highlightColor: Kirigami.Theme.highlightColor", "readonly property color highlightColor: Qt.alpha(Kirigami.Theme.highlightColor, 0.36)")
open(p, "w").write(s)
# two-arrow cursor over these sliders, and for as long as one is dragged
p = os.path.join(DESK, "Slider.qml")
s = open(p).read()
end = s.rstrip().rfind("}")
s = s[:end] + """
    Item {
        parent: controlRoot.pressed && controlRoot.Window.contentItem ? controlRoot.Window.contentItem : controlRoot
        anchors.fill: parent
        z: 100000
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.NoButton
            cursorShape: controlRoot.horizontal ? Qt.SizeHorCursor : Qt.SizeVerCursor
        }
    }
}
"""
if "import QtQuick.Window" not in s:
    s = s.replace("import QtQuick\n", "import QtQuick\nimport QtQuick.Window\n", 1)
open(p, "w").write(s)
# a pointing hand over everything that is clicked
def hand(p):
    s = open(p).read()
    end = s.rstrip().rfind("}")
    open(p, "w").write(s[:end] + "\n    HoverHandler { cursorShape: Qt.PointingHandCursor }\n}\n")
CLICKED = ("Button", "ToolButton", "RoundButton", "TabButton", "CheckBox", "RadioButton", "Switch", "ComboBox", "ItemDelegate",
           "CheckDelegate", "RadioDelegate", "SwitchDelegate")
for base in (OUT, DESK):
    for name in CLICKED:
        p = os.path.join(base, name + ".qml")
        if os.path.exists(p):
            hand(p)
print("written", OUT)
