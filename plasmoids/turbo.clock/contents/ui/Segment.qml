// One piece of a joined pill: round on its outer end, and the same small radius on both sides of the join.
import QtQuick
import org.kde.kirigami as Kirigami

Rectangle {
    property bool first: false
    property bool last: false
    property bool hovered: false
    property bool pressed: false
    Behavior on color { ColorAnimation { duration: Kirigami.Units.shortDuration } }
    // held down, every corner squares up together
    property real outer: pressed ? 7 : height / 2
    Behavior on outer { NumberAnimation { duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic } }
    // one radius per join, read by both neighbours, so touching corners always meet
    property real join: pressed ? 7 : hovered ? height / 2 : 5
    Behavior on join { NumberAnimation { duration: Kirigami.Units.shortDuration; easing.type: Easing.OutCubic } }
    topLeftRadius: first ? outer : join
    bottomLeftRadius: first ? outer : join
    topRightRadius: last ? outer : join
    bottomRightRadius: last ? outer : join
}
