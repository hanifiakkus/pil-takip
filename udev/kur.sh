#!/bin/sh
# pil-takip udev kuralını kurar, BatteryHub'ın eski kuralını kaldırır (Logitech satırı yeni dosyada).
set -eu
[ "$(id -u)" -eq 0 ] || { echo "sudo ile çalıştır"; exit 1; }
DIR=$(dirname "$(readlink -f "$0")")
install -m 644 "$DIR/70-pil-takip.rules" /etc/udev/rules.d/70-pil-takip.rules
rm -f /etc/udev/rules.d/70-batteryhub-logitech.rules
udevadm control --reload-rules
udevadm trigger --subsystem-match=hidraw --action=change
udevadm settle
echo "Kullanıcı erişimi olan hidraw'lar:"
for d in /dev/hidraw*; do
    if getfacl -p "$d" 2>/dev/null | grep -q "^user:${SUDO_USER:-x}:"; then
        echo "  $d  $(udevadm info -q path -n "$d" | grep -oE '[0-9]+:1\.[0-9]+/0003:[0-9A-F:]+')"
    fi
done
