// One piece of a joined pill: round on its outer end, and the same small radius on both sides of the join.
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    property bool first: false
    property bool last: false
    property bool hovered: false
    readonly property real outer: height / 2
    // one radius per join, read by both neighbours, so touching corners always meet
    property real join: hovered ? height / 2 : 5
    Behavior on join { NumberAnimation { duration: Kirigami.Units.shortDuration * 1.5; easing.type: Easing.OutCubic } }
    topLeftRadius: first ? outer : join
    bottomLeftRadius: first ? outer : join
    topRightRadius: last ? outer : join
    bottomRightRadius: last ? outer : join
}
