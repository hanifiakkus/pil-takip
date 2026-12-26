import QtQuick
import QtQuick.Layouts
import org.kde.plasma.plasmoid
import org.kde.plasma.core as PlasmaCore
import org.kde.plasma.components as PlasmaComponents3
import org.kde.kirigami as Kirigami
import org.kde.plasma.plasma5support as Plasma5Support

PlasmoidItem {
    id: root

    // ---- Ayarlar -------------------------------------------------------
    readonly property int lowThreshold: Plasmoid.configuration.lowThreshold
    readonly property bool showDisconnected: Plasmoid.configuration.showDisconnected
    readonly property bool iconsAbove: Plasmoid.configuration.iconsAbove
    readonly property string statePath: (Plasmoid.configuration.statePath || "").trim()

    readonly property bool vertical: Plasmoid.formFactor === PlasmaCore.Types.Vertical
    readonly property bool horizontal: Plasmoid.formFactor === PlasmaCore.Types.Horizontal

    // ---- Durum ---------------------------------------------------------
    property var stateObj: null      // son başarıyla okunan JSON
    property bool fileMissing: true  // dosya yok / okunamıyor
    property real nowSec: Date.now() / 1000
    property string lastRaw: ""      // içerik değişmediyse yeniden çizme

    readonly property bool serviceDown: {
        if (fileMissing || !stateObj)
            return true;
        const updated = Number(stateObj.updated);
        if (!isFinite(updated) || updated <= 0)
            return true;
        const interval = Number(stateObj.interval);
        const limit = (isFinite(interval) && interval > 0) ? 3 * interval : 120;
        return (nowSec - updated) > limit;
    }

    readonly property var devices: sortDevices(stateObj && Array.isArray(stateObj.devices) ? stateObj.devices : [])

    readonly property var views: buildViews(devices, serviceDown, showDisconnected, lowThreshold)

    // ---- Yardımcılar ---------------------------------------------------
    readonly property var kindOrder: ({ headset: 0, mouse: 1, keyboard: 2, gamepad: 3, speaker: 4, other: 5 })

    function kindIcon(kind) {
        switch (kind) {
        case "headset":  return ["audio-headset-symbolic", "audio-headset"];
        case "mouse":    return ["input-mouse-symbolic", "input-mouse"];
        case "keyboard": return ["input-keyboard-symbolic", "input-keyboard"];
        case "gamepad":  return ["input-gaming-symbolic", "input-gamepad-symbolic"];
        case "speaker":  return ["audio-speakers-symbolic", "audio-speakers"];
        default:         return ["battery-symbolic", "battery-good-symbolic"];
        }
    }

    function sortDevices(list) {
        const arr = list.filter(d => d && typeof d === "object");
        arr.sort((a, b) => {
            const ka = kindOrder[a.kind] !== undefined ? kindOrder[a.kind] : 5;
            const kb = kindOrder[b.kind] !== undefined ? kindOrder[b.kind] : 5;
            if (ka !== kb)
                return ka - kb;
            return String(a.name || "").localeCompare(String(b.name || ""));
        });
        return arr;
    }

    function hasPercent(d) {
        return d.percent !== null && d.percent !== undefined && isFinite(Number(d.percent));
    }

    function percentText(d) {
        if (!hasPercent(d))
            return "?";
        const p = Math.max(0, Math.min(100, Math.round(Number(d.percent))));
        return (d.approx ? "~" : "") + p + "%";
    }

    function buildViews(devs, down, showDisc, low) {
        if (down)
            return [{ icon: "battery-missing-symbolic", fallback: "battery-good-symbolic",
                      text: "–", textRole: "", suffix: "", suffixRole: "", caption: "", dim: true }];
        const out = [];
        for (const d of devs) {
            const connected = d.connected !== false;
            if (!connected && !showDisc)
                continue;
            const ic = kindIcon(d.kind);
            const v = { icon: ic[0], fallback: ic[1], text: "", textRole: "",
                        suffix: "", suffixRole: "", caption: String(d.caption || "").slice(0, 3),
                        dim: false };
            if (!connected) {
                v.text = "×";
                v.dim = true;
            } else {
                v.text = percentText(d);
                if (hasPercent(d) && Number(d.percent) <= low && !d.charging)
                    v.textRole = "negative";
                if (d.charging) {
                    v.suffix = "⚡︎";
                    v.suffixRole = "link";
                } else if (d.full) {
                    v.suffix = "✓";
                    v.suffixRole = "positive";
                }
                v.dim = !!d.asleep;
            }
            out.push(v);
        }
        if (out.length === 0)
            return [{ icon: "battery-symbolic", fallback: "battery-good-symbolic",
                      text: "", textRole: "", suffix: "", suffixRole: "", caption: "", dim: true }];
        return out;
    }

    function deviceLine(d) {
        const flags = [];
        if (d.connected === false) {
            flags.push("bağlı değil");
        } else {
            if (d.charging) flags.push("şarj oluyor");
            if (d.full) flags.push("dolu");
            if (d.asleep) flags.push("uyuyor");
        }
        let line = String(d.name || d.id || "Bilinmeyen cihaz") + ": " + percentText(d);
        if (flags.length)
            line += " (" + flags.join(", ") + ")";
        if (d.detail)
            line += " — " + String(d.detail);
        return line;
    }

    function pad2(n) { return (n < 10 ? "0" : "") + n; }

    readonly property string lastUpdateText: {
        if (!stateObj || !isFinite(Number(stateObj.updated)) || Number(stateObj.updated) <= 0)
            return "";
        const t = new Date(Number(stateObj.updated) * 1000);
        return "Son güncelleme: " + pad2(t.getHours()) + ":" + pad2(t.getMinutes()) + ":" + pad2(t.getSeconds());
    }

    readonly property var tooltipLines: {
        const lines = [];
        if (serviceDown) {
            lines.push("Pil Takip servisi çalışmıyor");
        } else if (devices.length === 0) {
            lines.push("Cihaz bulunamadı");
        } else {
            for (const d of devices)
                lines.push(deviceLine(d));
        }
        if (lastUpdateText)
            lines.push(lastUpdateText);
        return lines;
    }

    // ---- Dosya okuma ---------------------------------------------------
    function shellQuote(s) {
        return "'" + s.replace(/'/g, "'\\''") + "'";
    }

    readonly property string readCommand: statePath !== ""
        ? "cat -- " + shellQuote(statePath)
        : "cat -- \"${XDG_RUNTIME_DIR:-/run/user/$(id -u)}/pil-takip/state.json\""

    function handleOutput(stdout, exitCode) {
        nowSec = Date.now() / 1000;
        if (exitCode !== 0 || !stdout || stdout.trim() === "") {
            fileMissing = true;
            stateObj = null;
            lastRaw = "";
            return;
        }
        if (stdout === lastRaw && !fileMissing)
            return;
        let obj = null;
        try {
            obj = JSON.parse(stdout);
        } catch (e) {
            obj = null;
        }
        if (!obj || typeof obj !== "object" || Array.isArray(obj)) {
            // Muhtemelen yarım yazılmış dosya: son iyi durumu koru,
            // bayatlık kontrolü zaten devreye girer.
            return;
        }
        fileMissing = false;
        lastRaw = stdout;
        stateObj = obj;
    }

    Plasma5Support.DataSource {
        id: executable
        engine: "executable"
        connectedSources: []
        onNewData: (sourceName, data) => {
            root.handleOutput(data["stdout"], data["exit code"]);
            disconnectSource(sourceName);
        }
    }

    function refresh() {
        // Önceki komut hâlâ asılıysa bırak, yenisini başlat.
        for (const s of executable.connectedSources)
            executable.disconnectSource(s);
        executable.connectSource(readCommand);
    }

    onReadCommandChanged: refresh()

    Timer {
        interval: 3000
        running: true
        repeat: true
        triggeredOnStart: true
        onTriggered: root.refresh()
    }

    // ---- Boyutlar ------------------------------------------------------
    PlasmaComponents3.Label {
        id: fontProbe
        visible: false
        text: "100%"
    }

    readonly property int basePx: Math.max(8, fontProbe.fontInfo.pixelSize || 13)

    // ---- Görünüm -------------------------------------------------------
    preferredRepresentation: compactRepresentation
    toolTipMainText: "Pil Takip"
    toolTipSubText: tooltipLines.join("\n")
    toolTipTextFormat: Text.PlainText

    compactRepresentation: MouseArea {
        id: compact

        readonly property int thickness: root.horizontal ? height : (root.vertical ? width : 0)

        readonly property int textPx: (root.horizontal && root.iconsAbove && thickness > 0)
            ? Math.max(7, Math.min(root.basePx, Math.round(thickness * 0.38)))
            : root.basePx

        readonly property int iconPx: {
            const wanted = Math.round(root.basePx * 1.35);
            if (root.horizontal && thickness > 0) {
                const avail = root.iconsAbove ? thickness - Math.ceil(textPx * 1.2) : thickness;
                return Math.max(8, Math.min(wanted, avail));
            }
            return wanted;
        }

        readonly property font barFont: Qt.font({
            family: Kirigami.Theme.defaultFont.family,
            pixelSize: textPx
        })

        Layout.minimumWidth: root.vertical ? -1 : grid.implicitWidth
        Layout.preferredWidth: grid.implicitWidth
        Layout.minimumHeight: root.vertical ? grid.implicitHeight : -1
        Layout.preferredHeight: grid.implicitHeight

        acceptedButtons: Qt.LeftButton
        hoverEnabled: true
        onClicked: root.expanded = !root.expanded

        GridLayout {
            id: grid
            anchors.centerIn: parent
            flow: root.vertical ? GridLayout.TopToBottom : GridLayout.LeftToRight
            rows: root.vertical ? Math.max(1, root.views.length) : 1
            columns: root.vertical ? 1 : Math.max(1, root.views.length)
            columnSpacing: Kirigami.Units.largeSpacing
            rowSpacing: Kirigami.Units.smallSpacing

            Repeater {
                model: root.views
                delegate: DeviceItem {
                    required property var modelData
                    entry: modelData
                    iconsAbove: root.iconsAbove
                    iconSize: compact.iconPx
                    textFont: compact.barFont
                    Layout.alignment: Qt.AlignCenter
                }
            }
        }
    }

    // Not: ColumnLayout'un kendi Layout.* değerini kendi implicitHeight'ına bağlamak Qt 6.8'de
    // sizeHint özyinelemesiyle plasmashell'i çökertiyordu; dışta düz Item, boyut içteki yerleşimden.
    fullRepresentation: Item {
        Layout.minimumWidth: Kirigami.Units.gridUnit * 16
        Layout.preferredWidth: Math.max(Kirigami.Units.gridUnit * 16, popupCol.implicitWidth)
        Layout.minimumHeight: popupCol.implicitHeight
        Layout.preferredHeight: popupCol.implicitHeight

    ColumnLayout {
        id: popupCol
        anchors.left: parent.left
        anchors.right: parent.right
        anchors.top: parent.top
        spacing: Kirigami.Units.smallSpacing

        Kirigami.Heading {
            level: 4
            text: "Pil Takip"
            Layout.fillWidth: true
        }

        Repeater {
            model: root.tooltipLines
            delegate: PlasmaComponents3.Label {
                required property var modelData
                required property int index
                text: modelData
                wrapMode: Text.Wrap
                opacity: (root.lastUpdateText !== "" && index === root.tooltipLines.length - 1) ? 0.7 : 1.0
                Layout.fillWidth: true
            }
        }
    }
    }
}
