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
        opacity: 1 - task.loadingAmount // the loading shape takes its place
        readonly property string look: frame.basePrefix
        radius: leftTapHandler.pressed ? 7 : frame.isHovered ? Math.min(width, height) / 2 : 12
        scale: leftTapHandler.pressed ? 0.9 : 1
        HoverHandler { cursorShape: Qt.PointingHandCursor }
        Behavior on scale { enabled: !leftTapHandler.pressed; NumberAnimation { duration: Kirigami.Units.shortDuration * 2; easing.type: Easing.OutBack } }
        color: leftTapHandler.pressed ? Qt.alpha(Kirigami.Theme.highlightColor, 0.65)
             : look === "attention" ? Qt.alpha(Kirigami.Theme.neutralTextColor, 0.5)
             : look === "focus" ? Qt.alpha(Kirigami.Theme.highlightColor, frame.isHovered ? 0.55 : 0.46)
             : frame.isHovered ? Qt.alpha(Kirigami.Theme.highlightColor, 0.34)
             : Qt.alpha(Kirigami.Theme.textColor, look === "minimized" ? 0.03 : look === "" ? 0 : 0.07)
        Behavior on radius { enabled: !leftTapHandler.pressed; NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
        Behavior on color { enabled: !leftTapHandler.pressed; ColorAnimation { duration: Kirigami.Units.longDuration } }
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
            opacity: task.loadingAmount
            scale: 0.5 + 0.65 * task.loadingAmount
            active: task.loadingAmount > 0""")
# Cross-fade between loading and resting. The task list swaps in a new item at each stage of a launch
# (pinned, starting, window): the starting item shows the shape at once, as a circle where the hover circle
# was, and the window's item takes over the same shape mid-morph and fades it out.
sub("main.qml", "PlasmoidItem {\n    id: tasks\n", "PlasmoidItem {\n    id: tasks\n\n    property var launching: ({})\n")
sub("Task.qml", "    id: task\n", """    id: task

    property bool animateLoading: false
    property bool lingering: false
    property real loadingSince: 0
    property bool clicked: false
    property real loadingAmount: model.IsStartup || lingering || clicked ? 1 : 0
    // KDE says "starting" a moment after the click; show the shape from the click itself
    function clickedLauncher() {
        if (!model.IsLauncher) return
        tasksRoot.launching[String(model.AppId).replace(/\\.desktop$/, "")] = loadingSince = Date.now()
        clicked = true
        clickTimeout.restart()
    }
    Timer { id: clickTimeout; interval: 6000; onTriggered: task.clicked = false }
    Behavior on loadingAmount {
        enabled: task.animateLoading
        NumberAnimation { duration: Kirigami.Units.longDuration * 0.75; easing.type: Easing.OutCubic }
    }
""")
sub("Task.qml", "TaskManagerApplet.TaskTools.activateTask(modelIndex(), model, point.modifiers, task,", "task.clickedLauncher();\n            TaskManagerApplet.TaskTools.activateTask(modelIndex(), model, point.modifiers, task,")
sub("Task.qml", "    Component.onCompleted: {\n", """    Component.onCompleted: {
        const launching = tasksRoot.launching, app = String(model.AppId).replace(/\\.desktop$/, "")
        if (model.IsStartup) {
            loadingSince = launching[app] = launching[app] ?? Date.now()
        } else if (model.IsWindow && Date.now() - (launching[app] ?? 0) < 30000) {
            loadingSince = launching[app]
            delete launching[app]
            lingering = true
        }
        Qt.callLater(() => { task.animateLoading = true; task.lingering = false })
""")
sub("Task.qml", """            opacity: task.loadingAmount
""", """            readonly property real since: task.loadingSince
            opacity: task.loadingAmount
""")
sub("Task.qml", "            scale: 0.5 + 0.65 * task.loadingAmount\n", "            scale: 1.15\n")
sub("Task.qml", "function leftClick(): void {\n", "function leftClick(): void {\n        clickedLauncher()\n") if "function leftClick(): void {\n" in open(out + "/contents/ui/Task.qml").read() else None
print("written", out)
# category icons that stay visible when selected (they turn white with the text)
sub("../config/config.qml", '"preferences-desktop-color"', '"configure"')
sub("../config/config.qml", '"preferences-desktop"\n', '"preferences-system-windows-symbolic"\n')
