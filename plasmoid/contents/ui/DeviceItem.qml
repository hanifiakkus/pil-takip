import QtQuick
import QtQuick.Layouts
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kirigami as Kirigami

// Tek bir cihazın panel öğesi: simge (+ köşede küçük etiket) ve yüzde.
// "entry" main.qml'de hazırlanan görünüm nesnesidir:
//   { icon, fallback, text, textRole, suffix, suffixRole, caption, dim }
GridLayout {
    id: item

    property var entry: ({})
    property bool iconsAbove: false
    property int iconSize: Kirigami.Units.iconSizes.small
    // main.qml her zaman pixelSize'ı dolu bir font verir.
    property font textFont: Qt.font({ family: Kirigami.Theme.defaultFont.family, pixelSize: 13 })

    function roleColor(role) {
        switch (role) {
        case "negative": return Kirigami.Theme.negativeTextColor;
        case "positive": return Kirigami.Theme.positiveTextColor;
        case "link":     return Kirigami.Theme.linkColor;
        default:         return Kirigami.Theme.textColor;
        }
    }

    columns: iconsAbove ? 1 : 2
    rowSpacing: 0
    columnSpacing: Math.round(Kirigami.Units.smallSpacing / 2)
    opacity: entry.dim ? 0.45 : 1.0

    Item {
        Layout.preferredWidth: item.iconSize
        Layout.preferredHeight: item.iconSize
        Layout.alignment: Qt.AlignCenter
        // Köşe etiketi varsa sayıyla çakışmasın diye biraz pay bırak.
        Layout.rightMargin: (!item.iconsAbove && item.entry.caption) ? Math.round(item.textFont.pixelSize * 0.35) : 0

        Kirigami.Icon {
            anchors.fill: parent
            source: item.entry.icon || "battery-good-symbolic"
            fallback: item.entry.fallback || "battery-good-symbolic"
            // Sembolik simgeleri metin rengiyle boya ki yazıyla aynı tonda olsun.
            isMask: String(source).endsWith("-symbolic")
            color: Kirigami.Theme.textColor
        }

        Text {
            visible: !!item.entry.caption
            text: item.entry.caption || ""
            anchors.right: parent.right
            anchors.bottom: parent.bottom
            anchors.rightMargin: -Math.round(width * 0.1)
            anchors.bottomMargin: -Math.round(height * 0.2)
            font.family: item.textFont.family
            font.pixelSize: Math.max(6, Math.round(item.textFont.pixelSize * 0.55))
            font.bold: true
            color: Kirigami.Theme.textColor
            style: Text.Outline
            styleColor: Kirigami.Theme.backgroundColor
            renderType: Text.NativeRendering
        }
    }

    Row {
        visible: (item.entry.text || "") !== "" || (item.entry.suffix || "") !== ""
        spacing: 1
        Layout.alignment: Qt.AlignCenter

        PlasmaComponents3.Label {
            text: item.entry.text || ""
            font: item.textFont
            color: item.roleColor(item.entry.textRole)
            anchors.verticalCenter: parent.verticalCenter
        }
        PlasmaComponents3.Label {
            visible: (item.entry.suffix || "") !== ""
            text: item.entry.suffix || ""
            font.family: item.textFont.family
            font.pixelSize: Math.max(6, Math.round(item.textFont.pixelSize * 0.85))
            font.bold: true
            color: item.roleColor(item.entry.suffixRole)
            anchors.verticalCenter: parent.verticalCenter
        }
    }
}
