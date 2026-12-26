import QtQuick
import QtQuick.Controls as QQC2
import org.kde.kirigami as Kirigami

Kirigami.FormLayout {
    id: page

    property alias cfg_lowThreshold: lowThresholdSpin.value
    property alias cfg_showDisconnected: showDisconnectedCheck.checked
    property alias cfg_iconsAbove: iconsAboveCheck.checked
    // Gizli ayar: arayüzde gösterilmez, sadece elle (appletsrc) değiştirilir.
    property string cfg_statePath

    property int cfg_lowThresholdDefault
    property bool cfg_showDisconnectedDefault
    property bool cfg_iconsAboveDefault
    property string cfg_statePathDefault

    QQC2.SpinBox {
        id: lowThresholdSpin
        Kirigami.FormData.label: "Düşük pil eşiği:"
        from: 5
        to: 50
        stepSize: 1
        textFromValue: (value, locale) => "%" + value
        valueFromText: (text, locale) => parseInt(text.replace(/[^0-9]/g, ""))
    }

    QQC2.CheckBox {
        id: showDisconnectedCheck
        Kirigami.FormData.label: "Görünüm:"
        text: "Bağlı olmayan cihazları göster"
    }

    QQC2.CheckBox {
        id: iconsAboveCheck
        text: "Simgeler yüzdelerin üstünde"
    }
}
