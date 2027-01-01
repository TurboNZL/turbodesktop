// Material 3 Expressive style loading indicator: one solid shape that turns and morphs while an app starts.
import QtQuick
import QtQuick.Shapes
import org.kde.kirigami as Kirigami

Item {
    id: spinner
    // each shape is a circle with `lobes` bumps of height `depth`
    readonly property var shapes: [[10, 0.07], [5, 0.09], [2, 0.16], [8, 0.10], [4, 0.13]]
    // follows System Settings' animation speed; stands still when animations are off
    readonly property real stepMs: Kirigami.Units.longDuration * 2.6
    property real phase: 0

    function outline(t) {
        const i = Math.floor(t) % shapes.length, a = shapes[i], b = shapes[(i + 1) % shapes.length]
        let f = t - Math.floor(t)
        f = f * f * (3 - 2 * f)
        const points = [], c = width / 2
        for (let k = 0; k <= 96; ++k) {
            const q = k / 96 * 2 * Math.PI
            const r = c * 0.86 * (1 + a[1] * Math.cos(a[0] * q) * (1 - f) + b[1] * Math.cos(b[0] * q) * f)
            points.push(Qt.point(c + r * Math.cos(q), c + r * Math.sin(q)))
        }
        return points
    }

    FrameAnimation {
        running: spinner.visible && spinner.stepMs > 10
        onTriggered: spinner.phase += frameTime * 1000 / spinner.stepMs
    }

    Shape {
        anchors.fill: parent
        preferredRendererType: Shape.CurveRenderer
        rotation: spinner.phase * 72
        ShapePath {
            strokeWidth: -1
            fillColor: Qt.alpha(Kirigami.Theme.highlightColor, 0.4)
            PathPolyline { path: spinner.outline(spinner.phase) }
        }
    }
}
