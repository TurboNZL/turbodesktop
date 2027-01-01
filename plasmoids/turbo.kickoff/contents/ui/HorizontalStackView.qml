/*
 * SPDX-FileCopyrightText: 2021 Noah Davis <noahadvs@gmail.com>
 * SPDX-License-Identifier: LGPL-2.0-or-later
 */

pragma ComponentBehavior: Bound

import QtQuick
import QtQuick.Templates as T
import org.kde.kirigami as Kirigami

T.StackView {
    id: root
    property bool reverseTransitions: false
    property bool movementTransitionsEnabled: true
    implicitWidth: implicitContentWidth + leftPadding + rightPadding
    implicitHeight: implicitContentHeight + topPadding + bottomPadding
    clip: busy
    contentItem: currentItem
    Accessible.ignored: true
    popEnter: enterTransition
    popExit: exitTransition
    pushEnter: enterTransition
    pushExit: exitTransition
    replaceEnter: enterTransition
    replaceExit: exitTransition
    // Expressive shared-axis switch: the new page slides a short way and settles from slightly small; the old one just fades.
    // Durations follow the animation speed slider.
    Transition {
        id: enterTransition
        NumberAnimation {
            property: "x"
            from: (root.reverseTransitions ? -0.16 : 0.16) * (root.mirrored ? -1 : 1) * -root.width
            to: 0
            duration: root.movementTransitionsEnabled ? Kirigami.Units.longDuration * 1.3 : 0
            easing.type: Easing.OutQuint
        }
        NumberAnimation {
            property: "scale"
            from: 0.95
            to: 1
            duration: Kirigami.Units.longDuration * 1.3
            easing.type: Easing.OutQuint
        }
        NumberAnimation {
            property: "opacity"
            from: 0
            to: 1
            duration: Kirigami.Units.longDuration
            easing.type: Easing.OutCubic
        }
    }
    Transition {
        id: exitTransition
        NumberAnimation {
            property: "opacity"
            from: 1
            to: 0
            duration: Kirigami.Units.shortDuration
        }
    }
}
