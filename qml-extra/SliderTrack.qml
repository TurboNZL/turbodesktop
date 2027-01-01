// The TurboEngine Material 3 Expressive slider (engine/src/effects/m3eSlider.ts): a 16 px track split around a 4 px bar
// handle with a 6 px gap either side, 2 px inside corners and full outside ones, the handle narrowing to 2 px while held,
// and the value in a bubble above it.
import QtQuick
import QtQuick.Window
import org.kde.kirigami as Kirigami

Item {
    id: track
    required property var slider
    readonly property bool flat: slider.horizontal
    readonly property real length: flat ? slider.availableWidth : slider.availableHeight
    readonly property bool held: slider.pressed
    property real bar: held ? 2 : 4
    Behavior on bar { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutCubic } }
    // handle centre measured from the left (or top) end of the track
    readonly property real at: slider.visualPosition * (length - 4) + 2
    readonly property real half: bar / 2 + 6
    readonly property bool fromEnd: flat ? slider.mirrored : true   // which side of the handle is filled
    readonly property color fill: Kirigami.Theme.highlightColor
    readonly property color rest: Qt.tint(Kirigami.Theme.backgroundColor, Qt.alpha(fill, 0.28))

    parent: slider
    x: slider.leftPadding
    y: slider.topPadding
    width: slider.availableWidth
    height: slider.availableHeight
    z: 1

    // the theme's own track (or a widget's replacement for it) is drawn over by this one
    // (set directly, and again if a widget swaps its background in later: a Binding missed the volume slider's own)
    function hideStock() { if (slider.background) slider.background.visible = false }
    Component.onCompleted: Qt.callLater(hideStock)
    Connections { target: track.slider; function onBackgroundChanged() { track.hideStock() } }

    component Part: Rectangle {
        property real from: 0
        property real to: 0
        property bool first: false
        readonly property real outer: 8
        readonly property real size: Math.max(0, to - from)
        visible: size > 0.5
        x: track.flat ? from : (track.width - 16) / 2
        y: track.flat ? (track.height - 16) / 2 : from
        width: track.flat ? size : 16
        height: track.flat ? 16 : size
        topLeftRadius: Math.min(first ? outer : 2, size / 2)
        bottomRightRadius: Math.min(first ? 2 : outer, size / 2)
        topRightRadius: Math.min((track.flat ? !first : first) ? outer : 2, size / 2)
        bottomLeftRadius: Math.min((track.flat ? first : !first) ? outer : 2, size / 2)
    }
    Part { first: true; from: 0; to: track.at - track.half; color: track.fromEnd ? track.rest : track.fill }
    Part { from: track.at + track.half; to: track.length; color: track.fromEnd ? track.fill : track.rest }

    // live level meter, where the slider has one (volume)
    Rectangle {
        readonly property real level: track.flat && !track.slider.mirrored && track.slider.volume !== undefined ? track.slider.volume : 0
        visible: level > 0.01
        x: 0
        y: (track.height - 16) / 2
        width: Math.max(0, (track.at - track.half) * level)
        height: 16
        topLeftRadius: 8; bottomLeftRadius: 8; topRightRadius: 2; bottomRightRadius: 2
        color: "white"
        opacity: 0.28
    }

    // two-arrow cursor while dragging; covers the whole popup so it stays when the pointer strays off the slider
    Item {
        parent: track.held && track.Window.contentItem ? track.Window.contentItem : track
        anchors.fill: parent
        visible: track.held
        z: 100000
        // a MouseArea, not a HoverHandler: no hover events arrive while the button is held
        MouseArea {
            anchors.fill: parent
            acceptedButtons: Qt.NoButton
            cursorShape: track.flat ? Qt.SizeHorCursor : Qt.SizeVerCursor
        }
    }

    // stop dot at the far end
    Rectangle {
        width: 4; height: 4; radius: 2
        color: track.fill
        x: track.flat ? (track.fromEnd ? 4 : track.length - 8) : track.width / 2 - 2
        y: track.flat ? track.height / 2 - 2 : 4
        visible: track.flat ? Math.abs(track.at - (x + 2)) > 12 : track.at > 20
    }

    Rectangle {
        x: track.flat ? track.at - track.bar / 2 : (track.width - 28) / 2
        y: track.flat ? (track.height - 28) / 2 : track.at - track.bar / 2
        width: track.flat ? track.bar : 28
        height: track.flat ? 28 : track.bar
        radius: track.bar / 2
        color: track.fill
    }

    Rectangle {
        readonly property string value: {
            const s = track.slider
            if (s.volumeObject !== undefined) return Math.round(s.value / 65536 * 100) + "%"
            const span = s.to - s.from
            return span <= 1 || span > 200 ? Math.round((s.value - s.from) / span * 100) + "%" : String(Math.round(s.value))
        }
        x: Math.max(-6, Math.min(track.width - width + 6, (track.flat ? track.at : track.width / 2) - width / 2))
        y: (track.flat ? (track.height - 28) / 2 : track.at) - height - 6
        width: Math.max(44, label.implicitWidth + 20)
        height: 32
        radius: height / 2
        color: Kirigami.Theme.textColor
        scale: track.held ? 1 : 0.4
        opacity: track.held ? 1 : 0
        visible: opacity > 0
        transformOrigin: Item.Bottom
        Behavior on scale { NumberAnimation { duration: Kirigami.Units.longDuration; easing.type: Easing.OutBack } }
        Behavior on opacity { NumberAnimation { duration: Kirigami.Units.shortDuration } }
        Text {
            id: label
            anchors.centerIn: parent
            text: parent.value
            color: Kirigami.Theme.backgroundColor
            font { family: "Roboto"; weight: Font.DemiBold; pixelSize: 13; features: { "tnum": 1 } }
        }
    }
}
