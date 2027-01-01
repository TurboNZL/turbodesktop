import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PC3
import org.kde.plasma.workspace.calendar as PlasmaCalendar
import org.kde.kirigami as Kirigami

PlasmoidItem {
    id: root

    property date now: new Date()
    readonly property var loc: Qt.locale()
    readonly property string time: Qt.formatTime(now, loc.timeFormat(Locale.ShortFormat))
    readonly property string family: "Roboto"

    Plasmoid.backgroundHints: PlasmaCore.Types.DefaultBackground
    toolTipMainText: Qt.formatDate(now, loc.dateFormat(Locale.LongFormat))

    Timer {
        interval: 1000; running: true; repeat: true; triggeredOnStart: true
        onTriggered: {
            const d = new Date();
            if (d.getMinutes() !== root.now.getMinutes() || d.getHours() !== root.now.getHours() || d.getDate() !== root.now.getDate()) {
                root.now = d;
            }
        }
    }

    preferredRepresentation: compactRepresentation
    compactRepresentation: MouseArea {
        id: compact
        hoverEnabled: true
        readonly property real pill: Math.min(height - 6, Kirigami.Units.gridUnit * 2.2)
        Layout.minimumWidth: row.implicitWidth + 4
        Layout.preferredWidth: Layout.minimumWidth
        onClicked: root.expanded = !root.expanded

        Row {
            id: row
            anchors.centerIn: parent
            spacing: 2

            Segment {
                first: true
                hovered: compact.containsMouse || root.expanded
                height: compact.pill
                width: timeLabel.implicitWidth + height * 0.75
                color: Kirigami.Theme.highlightColor
                Text {
                    id: timeLabel
                    anchors.centerIn: parent
                    text: root.time
                    color: Kirigami.Theme.highlightedTextColor
                    font.family: root.family
                    font.weight: Font.Bold
                    font.pixelSize: Math.round(compact.pill * 0.48)
                }
            }
            Segment {
                last: true
                hovered: compact.containsMouse || root.expanded
                height: compact.pill
                width: dateLabel.implicitWidth + height * 0.75
                color: Qt.alpha(Kirigami.Theme.highlightColor, 0.24)
                Text {
                    id: dateLabel
                    anchors.centerIn: parent
                    text: Qt.formatDate(root.now, "ddd d")
                    color: Kirigami.Theme.textColor
                    font.family: root.family
                    font.weight: Font.DemiBold
                    font.pixelSize: Math.round(compact.pill * 0.42)
                }
            }
        }
    }

    fullRepresentation: ColumnLayout {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 20
        Layout.minimumHeight: Kirigami.Units.gridUnit * 25
        Layout.preferredWidth: Layout.minimumWidth
        Layout.preferredHeight: Layout.minimumHeight
        Layout.maximumWidth: Layout.minimumWidth
        Layout.maximumHeight: Layout.minimumHeight
        implicitWidth: Layout.minimumWidth
        implicitHeight: Layout.minimumHeight
        spacing: Kirigami.Units.largeSpacing

        Text {
            Layout.leftMargin: Kirigami.Units.largeSpacing
            text: root.time
            color: Kirigami.Theme.highlightColor
            font.family: root.family
            font.weight: Font.Black
            font.pixelSize: Kirigami.Units.gridUnit * 4
        }
        Text {
            Layout.leftMargin: Kirigami.Units.largeSpacing
            text: Qt.formatDate(root.now, "dddd, d MMMM yyyy")
            color: Kirigami.Theme.textColor
            font.family: root.family
            font.weight: Font.DemiBold
            font.pixelSize: Kirigami.Units.gridUnit
        }
        Item {
            Layout.fillWidth: true
            Layout.fillHeight: true
            Layout.margins: Kirigami.Units.smallSpacing
            PlasmaCalendar.MonthView {
                anchors.fill: parent
                today: root.now
                borderOpacity: 0
            }
        }
    }
}
