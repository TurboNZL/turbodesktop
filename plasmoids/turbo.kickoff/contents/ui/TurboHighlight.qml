// SPDX-License-Identifier: GPL-2.0-or-later
// Expressive highlight: lands as a soft square and rounds off, following the animation speed slider.
import QtQuick
import org.kde.kirigami as Kirigami

Item {
    id: root
    property bool hovered: false
    property bool pressed: false
    property bool active: true

    readonly property bool tile: height > Kirigami.Units.gridUnit * 3
    readonly property real restRadius: tile ? 28 : height / 2
    readonly property real startRadius: tile ? 10 : 5

    function settle() {
        if (visible && width > 0) {
            morph.restart();
        }
    }
    onXChanged: settle()
    onYChanged: settle()
    onVisibleChanged: settle()

    Rectangle {
        id: shape
        anchors.fill: parent
        anchors.margins: 1
        radius: root.pressed ? root.startRadius : root.restRadius
        color: Kirigami.Theme.highlightColor
        opacity: root.pressed ? 0.46 : root.active ? 0.32 : 0.2
        Behavior on radius {
            enabled: !morph.running
            NumberAnimation { duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic }
        }
    }

    ParallelAnimation {
        id: morph
        NumberAnimation {
            target: shape; property: "radius"
            from: root.startRadius; to: root.restRadius
            duration: Kirigami.Units.longDuration * 1.4; easing.type: Easing.OutCubic
        }
        NumberAnimation {
            target: shape; property: "scale"
            from: 0.93; to: 1
            duration: Kirigami.Units.longDuration * 1.2; easing.type: Easing.OutBack
        }
        onStopped: shape.radius = Qt.binding(() => root.pressed ? root.startRadius : root.restRadius)
    }
}
