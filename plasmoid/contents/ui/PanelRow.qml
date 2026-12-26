import QtQuick
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kirigami as Kirigami

// Açılan paneldeki tek cihaz: simge, ad + ayrıntı, pil simgesi + yüzde, altında seviye çubuğu.
// "entry" main.qml'deki buildRows() nesnesidir:
//   { icon, name, detail, text, level, charging, low, dim }
Column {
    id: row

    property var entry: ({})
    readonly property color fg: Kirigami.Theme.textColor
    readonly property color levelColor: entry.low ? Kirigami.Theme.negativeTextColor : fg
    readonly property real fraction: Math.max(0, Math.min(1, (entry.level || 0) / 100))

    spacing: Kirigami.Units.smallSpacing * 1.5
    opacity: entry.dim ? 0.45 : 1

    Item {
        width: parent.width
        height: Math.max(kindIcon.height, labels.height, percent.height)

        Kirigami.Icon {
            id: kindIcon
            width: Math.round(Kirigami.Units.gridUnit * 1.3)
            height: width
            anchors.left: parent.left
            anchors.verticalCenter: parent.verticalCenter
            source: row.entry.icon || ""
            isMask: true
            color: row.fg
        }

        Column {
            id: labels
            anchors.left: kindIcon.right
            anchors.leftMargin: Kirigami.Units.largeSpacing
            anchors.right: battery.visible ? battery.left : percent.left
            anchors.rightMargin: Kirigami.Units.smallSpacing
            anchors.verticalCenter: parent.verticalCenter

            PlasmaComponents3.Label {
                width: parent.width
                text: row.entry.name || ""
                textFormat: Text.PlainText
                font.bold: true
                elide: Text.ElideRight
            }
            PlasmaComponents3.Label {
                width: parent.width
                visible: text !== ""
                text: row.entry.detail || ""
                textFormat: Text.PlainText
                font.pointSize: Kirigami.Theme.smallFont.pointSize
                opacity: 0.7
                wrapMode: Text.WordWrap
            }
        }

        // Dolu kısmı seviyeyi gösteren küçük dik pil
        Item {
            id: battery
            visible: row.entry.level !== null && row.entry.level !== undefined
            width: Math.round(height * 0.58)
            height: Math.round(Kirigami.Units.gridUnit * 0.9)
            anchors.right: percent.left
            anchors.rightMargin: Kirigami.Units.smallSpacing * 1.5
            anchors.verticalCenter: parent.verticalCenter

            Rectangle {
                id: cap
                width: Math.round(parent.width * 0.5)
                height: 2
                anchors.horizontalCenter: parent.horizontalCenter
                color: row.levelColor
                opacity: row.fraction >= 0.95 ? 1 : 0.35
            }
            Rectangle {
                id: body
                anchors { left: parent.left; right: parent.right; top: cap.bottom; bottom: parent.bottom }
                radius: 2
                color: Qt.alpha(row.levelColor, 0.35)
                Rectangle {
                    anchors { left: parent.left; right: parent.right; bottom: parent.bottom }
                    height: Math.round(parent.height * row.fraction)
                    radius: 2
                    color: row.levelColor
                }
            }
            Text {
                visible: !!row.entry.charging
                anchors.centerIn: body
                text: "⚡\uFE0E"
                color: Kirigami.Theme.backgroundColor
                style: Text.Outline
                styleColor: row.levelColor
                font.pixelSize: Math.round(body.height * 0.8)
            }
        }

        PlasmaComponents3.Label {
            id: percent
            anchors.right: parent.right
            anchors.verticalCenter: parent.verticalCenter
            text: row.entry.text || ""
            textFormat: Text.PlainText
            color: row.levelColor
            // "Bağlı değil" yazısı yüzde kadar iri olmasın
            font.bold: battery.visible
            font.pointSize: battery.visible ? Math.round(Kirigami.Theme.defaultFont.pointSize * 1.1)
                                            : Kirigami.Theme.smallFont.pointSize
        }
    }

    Rectangle {
        width: parent.width
        height: Math.max(4, Math.round(Kirigami.Units.gridUnit * 0.33))
        radius: height / 2
        color: Qt.alpha(row.fg, 0.12)

        Rectangle {
            width: parent.width * row.fraction
            height: parent.height
            radius: height / 2
            color: row.levelColor
        }
    }
}
