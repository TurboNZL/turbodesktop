#!/usr/bin/env python3
"""Builds plasmoids/turbo.tasks: KDE's icons-only task manager (GPL, see the file headers) with an animated hover shape.
Usage: gen-tasks.py <plasma-desktop>/applets/taskmanager   (use the tag matching your Plasma version)
Its C++ half stays KDE's own plugin; our widget style loads that into plasmashell (menu-style/style.cpp)."""
import json, os, shutil, sys
src, out = sys.argv[1], os.path.join(os.path.dirname(os.path.abspath(__file__)), "plasmoids", "turbo.tasks")
shutil.rmtree(out, ignore_errors=True)
os.makedirs(out + "/contents/config")
shutil.copytree(src + "/qml", out + "/contents/ui", ignore=shutil.ignore_patterns("code", "config.qml"))
shutil.copy(src + "/qml/config.qml", out + "/contents/config/config.qml")
shutil.copy(src + "/main.xml", out + "/contents/config/main.xml")
json.dump({"KPackageStructure": "Plasma/Applet",
           "KPlugin": {"Id": "turbo.tasks", "Name": "Icons-Only Task Manager (Turbo)", "Category": "Windows and Tasks",
                       "Icon": "preferences-system-windows", "License": "GPL-2.0+"},
           "X-Plasma-API-Minimum-Version": "6.0", "X-Plasma-Provides": ["org.kde.plasma.multitasking"]},
          open(out + "/metadata.json", "w"), indent=2)

def sub(name, old, new):
    p = out + "/contents/ui/" + name
    s = open(p).read()
    assert old in s, (name, old)
    open(p, "w").write(s.replace(old, new))

# icons-only is decided by the widget's own name
for name in ("main.qml", "ConfigAppearance.qml", "ConfigBehavior.qml", "TaskBadgeOverlay.qml"):
    p = out + "/contents/ui/" + name
    s = open(p).read().replace('"org.kde.plasma.icontasks"', '"turbo.tasks"')
    open(p, "w").write(s)
# a soft square that becomes a circle under the pointer; KDE's frame stays, unseen, for its layout
sub("Task.qml", """    KSvg.FrameSvgItem {
        id: frame
""", """    Rectangle {
        anchors.fill: frame
        anchors.margins: 1
        visible: !task.model.IsStartup // the loading shape takes its place
        readonly property string look: frame.basePrefix
        radius: frame.isHovered ? Math.min(width, height) / 2 : 12
        color: look === "attention" ? Qt.alpha(Kirigami.Theme.neutralTextColor, 0.5)
             : look === "focus" ? Qt.alpha(Kirigami.Theme.highlightColor, frame.isHovered ? 0.55 : 0.46)
             : frame.isHovered ? Qt.alpha(Kirigami.Theme.highlightColor, 0.34)
             : Qt.alpha(Kirigami.Theme.textColor, look === "minimized" ? 0.03 : look === "" ? 0 : 0.07)
        Behavior on radius { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        Behavior on color { ColorAnimation { duration: Kirigami.Units.longDuration } }
    }

    KSvg.FrameSvgItem {
        id: frame
        opacity: 0
""")
# an Expressive loading shape behind the icon while the app starts, instead of KDE's spinner
shutil.copy(os.path.join(os.path.dirname(os.path.abspath(__file__)), "tasks-extra", "MorphSpinner.qml"), out + "/contents/ui/")
sub("main.qml", "PlasmaComponents3.BusyIndicator {}", "MorphSpinner {}")
sub("Task.qml", """            height: width
            active: task.model.IsStartup""", """            height: width
            z: -1
            scale: 1.15
            active: task.model.IsStartup""")
print("written", out)
