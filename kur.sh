#!/bin/sh
# Pil Takip kullanıcı kurulumu (root gerekmez). udev kuralı ayrı: sudo sh udev/kur.sh
set -eu
cd "$(dirname "$(readlink -f "$0")")"

# Servis
mkdir -p ~/.local/lib/pil-takip
rm -rf ~/.local/lib/pil-takip/piltakip
cp -r daemon/piltakip ~/.local/lib/pil-takip/
find ~/.local/lib/pil-takip -name __pycache__ -prune -exec rm -rf {} +
install -Dm644 systemd/pil-takipd.service ~/.config/systemd/user/pil-takipd.service
systemctl --user daemon-reload
systemctl --user enable --now pil-takipd.service
systemctl --user restart pil-takipd.service

# Panel widget'ı
if kpackagetool6 -t Plasma/Applet -l 2>/dev/null | grep -qx org.piltakip.bar; then
    kpackagetool6 -t Plasma/Applet -u plasmoid
else
    kpackagetool6 -t Plasma/Applet -i plasmoid
fi
echo "Tamam. Panele sağ tık > Gereç Ekle > 'Pil Takip'"
