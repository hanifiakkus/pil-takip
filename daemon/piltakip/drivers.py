"""Cihaz sürücüleri. Her biri sadece belgelenmiş, salt-okuma pil sorguları gönderir.

Kaynak: reference/batteryhub-ce281f0 (GPL-3) ve reference/catalog.json.
Her poll_* fonksiyonu Reading listesi döndürür. Okunamayan cihaz için hiçbir şey döndürmez;
"uyuyor" kararını state yöneticisi verir. Sürücü bağlantının koptuğunu AÇIKÇA biliyorsa
connected=False döner.
"""
import json
import logging
import os
import re
import subprocess
import time
from dataclasses import dataclass, field

from .hidraw import Hid

log = logging.getLogger("piltakip")


@dataclass
class Reading:
    id: str
    name: str
    kind: str                 # headset, mouse, keyboard, gamepad, speaker, other
    percent: int | None = None
    approx: bool = False
    charging: bool = False
    full: bool = False
    connected: bool = True
    detail: str = ""
    parts: dict = field(default_factory=dict)  # left/right/case -> {"percent", "charging"[, "seen"]}
    raw: dict = field(default_factory=dict)


def _hex(b):
    return " ".join(f"{x:02X}" for x in b) if b else "-"


# --------------------------------------------------------------------------------------------
# Logitech HID++ (Bolt / Unifying / Lightspeed alıcıları), referans: logitech.cpp
# --------------------------------------------------------------------------------------------
_SWID = 0x0B
_LOGI_KIND = {0: "keyboard", 1: "other", 2: "keyboard", 3: "mouse", 4: "mouse", 5: "mouse", 8: "headset",
              0x0B: "gamepad", 0x0C: "gamepad"}
_LIION = [(4186, 100), (4067, 90), (3989, 80), (3922, 70), (3859, 60), (3811, 50), (3778, 40), (3751, 30),
          (3717, 20), (3671, 10), (3646, 5), (3579, 2), (3500, 0)]


def _interp(mv, table):
    if mv >= table[0][0]:
        return table[0][1]
    for (v1, p1), (v2, p2) in zip(table, table[1:]):
        if mv >= v2:
            return round(p2 + (p1 - p2) * (mv - v2) / (v1 - v2))
    return 0


class _Hidpp:
    def __init__(self, h):
        self.h = h

    def request(self, idx, b2, b3, params=(), timeout_ms=500, short=False):
        """1 = cevap (params), 0 = hata cevabı (kod), -1 = cevap yok."""
        msg = bytearray(7 if short else 20)
        msg[0] = 0x10 if short else 0x11
        msg[1], msg[2], msg[3] = idx, b2, b3
        for i, v in enumerate(params):
            msg[4 + i] = v
        self.h.write(msg)

        def match(r):
            if len(r) < 7 or r[0] not in (0x10, 0x11) or r[1] != idx:
                return False
            return (r[2] == b2 and r[3] == b3) or (r[2] in (0xFF, 0x8F) and r[3] == b2 and r[4] == b3)

        r = self.h.read_until(match, timeout_ms)
        if r is None:
            return -1, None
        if r[2] == b2 and r[3] == b3:
            return 1, bytes(r[4:])
        return 0, r[5]

    def call(self, idx, feat, fn, params=()):
        rc, p = self.request(idx, feat, (fn << 4) | _SWID, params)
        return p if rc == 1 else None

    def feature_index(self, idx, feature_id):
        p = self.call(idx, 0x00, 0, (feature_id >> 8, feature_id & 0xFF))
        return p[0] if p else 0


class LogitechDriver:
    def __init__(self):
        self.meta = {}  # (node, idx) -> {name, kind, unit, battery feature}

    def poll(self, hids, cfg):
        out = []
        for info in hids:
            if info.vid != 0x046D or info.usage_page() != 0xFF00:
                continue
            try:
                with Hid(info) as h:
                    h.flush()
                    out += self._poll_receiver(info, _Hidpp(h), cfg)
            except OSError as e:
                log.debug("logitech %s: %s", info.label(), e)
        return out

    def _poll_receiver(self, info, hp, cfg):
        out = []
        wake_ms = int(cfg.get("logitech_wake_ms", 2500))
        for idx in range(1, 7):
            # Ping (root fn1). Uyuyan Bolt fare 400 ms'de cevap vermiyor: uzun bekle.
            rc, p = hp.request(idx, 0x00, 0x10 | _SWID, (0, 0, 0x5A), timeout_ms=wake_ms)
            if rc != 1 or not p or p[0] < 2:
                continue  # boş yuva / uyuyor / HID++ 1.0 (şimdilik desteklenmiyor)
            key = (info.node, idx)
            m = self.meta.get(key)
            if m is None:
                m = self._identify(hp, idx)
                self.meta[key] = m
            r = self._battery(hp, idx, m)
            if r is None:
                continue
            pct, charging, full, detail = r
            out.append(Reading(id=f"logi:{m['unit'] or info.label()+':'+str(idx)}", name=m["name"], kind=m["kind"],
                               percent=pct, charging=charging, full=full, detail="Logitech alıcı" + detail))
        return out

    def _identify(self, hp, idx):
        m = {"name": "Logitech cihaz", "kind": "other", "unit": "", "bat": None}
        f = hp.feature_index(idx, 0x0005)
        if f:
            p = hp.call(idx, f, 0)
            if p:
                length, name = p[0], b""
                while len(name) < length:
                    q = hp.call(idx, f, 1, (len(name),))
                    if not q:
                        break
                    chunk = q.split(b"\0")[0][: length - len(name)]
                    if not chunk:
                        break
                    name += chunk
                if name:
                    n = name.decode("ascii", "replace")
                    m["name"] = n if n.startswith(("Logitech", "MX", "G ")) else "Logitech " + n
            p = hp.call(idx, f, 2)
            if p:
                m["kind"] = _LOGI_KIND.get(p[0], "other")
        f = hp.feature_index(idx, 0x0003)
        if f:
            p = hp.call(idx, f, 0)
            if p and len(p) >= 5 and any(p[1:5]):
                m["unit"] = p[1:5].hex().upper()
        for fid in (0x1004, 0x1000, 0x1001):
            fi = hp.feature_index(idx, fid)
            if fi:
                m["bat"] = (fid, fi)
                break
        return m

    def _battery(self, hp, idx, m):
        if not m["bat"]:
            return None
        fid, fi = m["bat"]
        if fid == 0x1004:  # UNIFIED_BATTERY get_status
            p = hp.call(idx, fi, 1)
            if not p or len(p) < 3:
                return None
            soc, level, st = p[0], p[1], p[2]
            if 0 < soc <= 100:
                pct = soc
            elif level:
                pct = 100 if level & 8 else 60 if level & 4 else 20 if level & 2 else 5
            else:
                pct = None
            return pct, st in (1, 2, 3), st == 3, ""
        if fid == 0x1000:  # BATTERY_STATUS
            p = hp.call(idx, fi, 0)
            if not p or len(p) < 3:
                return None
            st = p[2]
            pct = p[0] if p[0] <= 100 else None
            if pct == 0 and st == 3:
                pct = 100
            return pct, 1 <= st <= 4, st == 3, ""
        p = hp.call(idx, fi, 0)  # BATTERY_VOLTAGE
        if not p or len(p) < 3:
            return None
        mv = (p[0] << 8) | p[1]
        return (_interp(mv, _LIION) if mv else None), bool(p[2] & 0x80), False, f" ({mv} mV)"


# --------------------------------------------------------------------------------------------
# SteelSeries Arctis Nova 7X: HeadsetControl (audio-autoswitch de kullanıyor)
# --------------------------------------------------------------------------------------------
def poll_headsetcontrol(hids, cfg):
    exe = cfg.get("headsetcontrol", "headsetcontrol")
    try:
        out = subprocess.run([exe, "-b", "-o", "json"], capture_output=True, text=True, timeout=10).stdout
        data = json.loads(out)
    except (OSError, subprocess.SubprocessError, ValueError) as e:
        log.debug("headsetcontrol: %s", e)
        return []
    res = []
    for d in data.get("devices", []):
        if d.get("status") not in ("success", "partial"):  # partial: kulaklık kapalı / cevap yok
            continue
        b = d.get("battery") or {}
        st, lvl = b.get("status"), b.get("level", -1)
        name = d.get("device") or "Kulaklık"
        if "Nova 7" in name and d.get("id_product", "").lower() == "0x22a5":
            name = "SteelSeries Arctis Nova 7X"
        rid = f"hsc:{d.get('id_vendor', '')}:{d.get('id_product', '')}"
        if st == "BATTERY_UNAVAILABLE":
            res.append(Reading(id=rid, name=name, kind="headset", connected=False, detail="kulaklık kapalı"))
        elif st in ("BATTERY_AVAILABLE", "BATTERY_CHARGING"):
            res.append(Reading(id=rid, name=name, kind="headset", percent=lvl if 0 <= lvl <= 100 else None,
                               charging=st == "BATTERY_CHARGING", detail="2.4 GHz alıcı"))
    return res


# --------------------------------------------------------------------------------------------
# AJAZZ AJ-serisi / Rongyuan alıcıları (3151:402D vb.), referans: misc_mice.cpp, rongyuan.cpp
#   SET_FEATURE [00 F7 00 ...] (durum sorgusu, salt okuma) -> GET_FEATURE 05: [05 00 00 %]
# --------------------------------------------------------------------------------------------
def poll_ajazz(hids, cfg):
    res = []
    for info in hids:
        d = info.descriptor
        if info.vid != 0x3151 or info.iface != 2 or not d.startswith(b"\x06\xff\xff\x09\x02"):
            continue
        try:
            with Hid(info) as h:
                req = bytearray(65)
                req[1] = 0xF7
                h.set_feature(req)
                time.sleep(0.03)
                r = h.get_feature(0x05, 65)
        except OSError as e:
            log.debug("ajazz %s: %s", info.label(), e)
            continue
        log.debug("ajazz %s cevap: %s", info.label(), _hex(r[:12]))
        # Windows cevabın başına rapor ID'sini (05) koyar; Linux hidraw numarasız koleksiyonda
        # cihazın ham verisini verir (00 00 <yüzde> ...). İkisini aynı düzene getir.
        if r and r[0] != 0x05:
            r = b"\x05" + r
        if len(r) < 4 or r[0] != 0x05 or r[1] or r[2] or r[3] > 100:
            continue  # bozuk / yeniden bağlanma çerçevesi
        rid = f"ajazz:{info.vid:04X}:{info.pid:04X}"
        name = cfg.get("names", {}).get(rid, "AJAZZ fare")
        if r[3] == 0:
            res.append(Reading(id=rid, name=name, kind="mouse", connected=False, detail="fare kapalı"))
        else:
            res.append(Reading(id=rid, name=name, kind="mouse", percent=r[3], detail="2.4 GHz alıcı"))
    return res


# --------------------------------------------------------------------------------------------
# SONiX 2.4G klavye dongle'ları (AULA F75 Max 05AC:024F), referans: sonix.cpp
#   çıkış [00][20 01 00 ... toplam] (32 byte yük, son byte = ilk 31'in toplamı) -> [20 01 00 seviye]
# --------------------------------------------------------------------------------------------
_SONIX = {(0x05AC, 0x024F), (0x0C45, 0xFEFE), (0x0C45, 0xFDFD)}


def poll_sonix(hids, cfg):
    res = []
    for info in hids:
        if (info.vid, info.pid) not in _SONIX or info.iface != 3 or info.usage_page() != 0xFF60:
            continue
        payload = bytearray(32)
        payload[0], payload[1] = 0x20, 0x01
        payload[31] = sum(payload[:31]) & 0xFF
        level = None
        try:
            with Hid(info) as h:
                for _ in range(3):  # uyuyan klavye ilk istekleri kaçırır: ~4 sn boyunca 1.3 sn'de bir tekrar
                    h.flush()
                    h.write(b"\x00" + payload)
                    r = h.read_until(lambda r: len(r) >= 4 and r[0] == 0x20 and r[1] == 0x01 and r[2] == 0x00, 1300)
                    if r is not None:
                        log.debug("sonix %s cevap: %s", info.label(), _hex(r[:8]))
                        level = r[3]
                        break
        except OSError as e:
            log.debug("sonix %s: %s", info.label(), e)
            continue
        if level is None:
            continue
        rid = f"sonix:{info.vid:04X}:{info.pid:04X}"
        name = cfg.get("names", {}).get(rid, "Kablosuz klavye")
        if 1 <= level <= 100:
            res.append(Reading(id=rid, name=name, kind="keyboard", percent=level, detail="2.4 GHz alıcı"))
        else:
            res.append(Reading(id=rid, name=name, kind="keyboard", connected=False,
                               detail="klavye kapalı ya da 2.4G modunda değil"))
    return res


# --------------------------------------------------------------------------------------------
# BEITONG XInput alıcıları. Pil sorgusu: rapor 02, komut 0x15 ("temel bilgi"), cevap 02 15 <pil> ?? <şarj>.
# KP20 (5128): referans beitong.cpp, baytlar nibble şifreli (iControl SetHidWriteEnc 1).
# KP40D (515C): referansa göre şifreli (donanımda denenmemiş).
# KP70B (5160): iControl 1.0.5 kp70b.js -> SetHidWriteEnc 0, yani ŞİFRESİZ; 19.11.2026 donanımda doğrulandı.
#   Kumanda kapalıyken dongle hiç cevap vermez. charge & 0xF == 1 -> şarj oluyor.
# --------------------------------------------------------------------------------------------
_NIB = [0x0, 0xA, 0x6, 0xF, 0x1, 0xC, 0x2, 0x9, 0xE, 0x3, 0x7, 0xD, 0x4, 0xB, 0x5, 0x8]


def _enc(x):
    return (_NIB[x >> 4] << 4) | ((x & 0x0F) ^ 0x08)


def _dec(x):
    return (_NIB.index(x >> 4) << 4) | ((x & 0x0F) ^ 0x08)


_BEITONG = {0x5128: "BEITONG KP20", 0x515C: "BEITONG KP40D", 0x5160: "BEITONG KP70B"}
_BEITONG_PLAIN = {0x5160}  # şifresiz konuşan alıcılar


def _xpad_event_nodes(info):
    """Aynı USB alıcının diğer arayüzlerindeki (xpad) evdev düğümleri."""
    dev = os.path.realpath(f"/sys/class/hidraw/{os.path.basename(info.node)}/device")
    usb = os.path.dirname(os.path.dirname(dev))  # .../1-5.3.3
    out = []
    try:
        for itf in os.listdir(usb):
            if ":" not in itf or os.path.join(usb, itf) == os.path.dirname(dev):
                continue
            idir = os.path.join(usb, itf, "input")
            for inp in os.listdir(idir) if os.path.isdir(idir) else []:
                for ev in os.listdir(os.path.join(idir, inp)):
                    if ev.startswith("event"):
                        out.append("/dev/input/" + ev)
    except OSError:
        pass
    return out


def poll_beitong(hids, cfg):
    res = []
    for info in hids:
        if info.vid != 0x20BC or info.pid not in _BEITONG or not info.descriptor.startswith(b"\x05\xff\x09\x03"):
            continue
        if info.pid == 0x5160 and not cfg.get("beitong_kp70b", True):
            continue
        enc, dec = (lambda x: x, lambda x: x) if info.pid in _BEITONG_PLAIN else (_enc, _dec)
        # KP70B: xpad, oyun girişi biri tarafından açılmadan alıcının IN ucunu dinlemiyor; o zaman alıcı
        # vendor sorgusuna da cevap vermiyor. Sorgu süresince xpad evdev düğümünü sadece AÇIK tutuyoruz.
        holds = []
        if info.pid == 0x5160:
            for ev in _xpad_event_nodes(info):
                try:
                    holds.append(os.open(ev, os.O_RDONLY | os.O_NONBLOCK | os.O_CLOEXEC))
                except OSError as e:
                    log.debug("beitong xpad %s: %s", ev, e)
            if holds:
                time.sleep(0.2)
        try:
            with Hid(info) as h:
                h.flush()
                h.write(bytes([0x02, enc(0x15)]) + bytes(62))  # rapor 02, 63 byte; dolgu düz sıfır
                r = h.read_until(lambda r: len(r) >= 5 and r[0] == 0x02 and dec(r[1]) == 0x15, 800)
        except OSError as e:
            log.debug("beitong %s: %s", info.label(), e)
            continue
        finally:
            for fd in holds:
                os.close(fd)
        if r is None:
            continue
        log.debug("beitong %s cevap: %s", info.label(), _hex(r[:8]))
        level, charge = dec(r[2]), dec(r[4])
        if info.pid in (0x515C, 0x5160):
            charge &= 0x0F
        if level > 100:
            continue
        rid = f"beitong:{info.pid:04X}"
        res.append(Reading(id=rid, name=cfg.get("names", {}).get(rid, _BEITONG[info.pid]), kind="gamepad",
                           percent=level, charging=charge == 1, detail="2.4 GHz alıcı"))
    return res


# --------------------------------------------------------------------------------------------
# Anker Soundcore (Motion+ A3116) Bluetooth RFCOMM, protokol: OpenSCQ30 (a3116).
# SADECE RequestState (01 01) gönderilir: salt okuma. Ayar/kapatma komutları (01 81, 01 83, 01 85...) YOK.
# Hoparlör zaten bağlıysa (BlueZ Connected) sorulur; bilgisayar kendisi bağlantı başlatmaz.
# Cevap: 09 FF 00 00 01 01 01 <len16> <şarj> <seviye 0-5> ... (seri no vb. kaydedilmez)
# --------------------------------------------------------------------------------------------
_SC_REQ = bytes([0x08, 0xEE, 0x00, 0x00, 0x00, 0x01, 0x01, 0x0A, 0x00, 0x02])
_SC_HDR = bytes([0x09, 0xFF, 0x00, 0x00, 0x01, 0x01, 0x01])
_sc_cache = {}  # mac -> (zaman, Reading)


def _bt_connected(mac):
    path = "/org/bluez/hci0/dev_" + mac.replace(":", "_")
    try:
        out = subprocess.run(["busctl", "--system", "get-property", "org.bluez", path, "org.bluez.Device1",
                              "Connected"], capture_output=True, text=True, timeout=3).stdout
    except (OSError, subprocess.SubprocessError):
        return False
    return out.strip() == "b true"


def _sdp_rfcomm_channel(mac, uuid128):
    """SDP ServiceSearchAttribute ile servisin RFCOMM kanalı (hoparlör her bağlantıda değiştirebiliyor)."""
    import socket
    s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_SEQPACKET, socket.BTPROTO_L2CAP)
    try:
        s.settimeout(5)
        s.connect((mac, 1))
        body = b"\x35\x11\x1c" + uuid128 + b"\xff\xff" + b"\x35\x03\x09\x00\x04" + b"\x00"
        s.send(bytes([0x06, 0x00, 0x01, len(body) >> 8, len(body) & 0xFF]) + body)
        r = s.recv(1024)
    finally:
        s.close()
    i = r.find(b"\x19\x00\x03\x08")  # RFCOMM UUID16 + uint8 kanal
    return r[i + 4] if r[:1] == b"\x07" and i >= 0 else None


_SC_UUID = bytes.fromhex("0cf12d31fac34553bd80d6832e7b3116")


def _soundcore_query(mac, channel):
    import socket
    channel = _sdp_rfcomm_channel(mac, _SC_UUID) or channel
    s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
    try:
        s.settimeout(5)
        s.connect((mac, channel))
        s.send(_SC_REQ)
        buf, end = b"", time.monotonic() + 3
        s.settimeout(0.5)
        while time.monotonic() < end:
            try:
                d = s.recv(1024)
            except socket.timeout:
                d = None
            if d:
                buf += d
            i = buf.find(_SC_HDR)
            if i >= 0 and len(buf) >= i + 11:
                return buf[i + 9], buf[i + 10]
            if d == b"":
                break
    finally:
        s.close()
    return None


def poll_soundcore(hids, cfg):
    res = []
    every = cfg.get("soundcore_interval", 600)
    for dev in cfg.get("soundcore", []):
        mac, ch = dev["mac"].upper(), int(dev.get("channel", 1))
        rid = f"soundcore:{mac}"
        if not _bt_connected(mac):
            _sc_cache.pop(mac, None)
            continue
        cached = _sc_cache.get(mac)
        if cached and time.monotonic() - cached[0] < every:
            res.append(cached[1])
            continue
        try:
            r = _soundcore_query(mac, ch)
        except OSError as e:
            log.debug("soundcore %s: %s", mac, e)
            r = None
        if r is None:
            if cached:  # kısa süreli hata: son değeri koru, 1 dk sonra tekrar dene
                _sc_cache[mac] = (time.monotonic() - every + 60, cached[1])
                res.append(cached[1])
            continue
        charging, level = r
        if level > 5:
            continue
        log.debug("soundcore %s: şarj=%d seviye=%d", mac, charging, level)
        rd = Reading(id=rid, name=cfg.get("names", {}).get(rid, "Soundcore"), kind="speaker",
                     percent=level * 20, approx=True, charging=charging == 1, full=level == 5 and charging == 1,
                     detail="Bluetooth (seviye %d/5)" % level)
        _sc_cache[mac] = (time.monotonic(), rd)
        res.append(rd)
    return res


# --------------------------------------------------------------------------------------------
# Google Fast Pair Message Stream: kulaklığın sol / sağ / kutu pili. Kanal açık tutulur, kulaklık seviyeyi
# bağlanınca ve her değişimde kendisi gönderir; cihaza hiçbir şey yazılmaz.
# Çerçeve: [grup][kod][len16 BE][veri]; grup 3 kod 3 = pil, bayt başına üst bit şarj, alt 7 bit yüzde, 0x7F = bilgi yok
# https://developers.google.com/nearby/fast-pair/specifications/extensions/messagestream
# --------------------------------------------------------------------------------------------
_FP_UUID = "df21fe2c-2515-4fdb-8886-f12c4d67927c"
_FP_RETRY = 300      # kanal açılamazsa tekrar deneme aralığı (sn)
_FP_REFRESH = 1800   # bu kadar süre haber gelmezse kanalı yeniden aç
_fp = {}  # mac -> _FastPair


def _fp_byte(b):
    return None if b & 0x7F > 100 else {"percent": b & 0x7F, "charging": bool(b & 0x80)}


class _FastPair:
    def __init__(self, mac):
        self.mac, self.sock, self.buf = mac, None, b""
        self.pods, self.case = {}, None
        self.heard, self.retry_at = 0.0, 0.0

    def close(self):
        if self.sock:
            self.sock.close()
        self.sock, self.buf = None, b""

    def _open(self):
        import socket
        s = None
        try:
            ch = _sdp_rfcomm_channel(self.mac, bytes.fromhex(_FP_UUID.replace("-", "")))
            if ch is None:
                raise OSError("Fast Pair kanalı yok")
            s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
            s.settimeout(5)
            s.connect((self.mac, ch))
        except OSError as e:
            log.debug("fast pair %s: %s", self.mac, e)
            if s:
                s.close()
            self.retry_at = time.monotonic() + _FP_RETRY
            return
        self.sock, self.buf, self.heard = s, b"", time.monotonic()
        # İlk pil mesajı bağlantıdan ~0,2 sn sonra gelir.
        end = time.monotonic() + 1.5
        while self.sock and not self.pods and time.monotonic() < end:
            self._drain(0.3)

    def _drain(self, timeout):
        """Birikmiş mesajları oku; bağlantı kapandıysa soketi bırak."""
        self.sock.settimeout(timeout)
        while True:
            try:
                d = self.sock.recv(1024)
            except (TimeoutError, BlockingIOError):
                return
            except OSError:
                d = b""
            if not d:
                self.close()
                return
            self.feed(d)
            self.sock.settimeout(0)

    def feed(self, data):
        self.buf += data
        while len(self.buf) >= 4:
            n = 4 + (self.buf[2] << 8 | self.buf[3])
            if len(self.buf) < n:
                return
            group, code, p = self.buf[0], self.buf[1], self.buf[4:n]
            self.buf = self.buf[n:]
            if (group, code) != (3, 3) or len(p) != 3:
                continue
            self.heard = time.monotonic()
            log.debug("fast pair %s: %s", self.mac, _hex(p))
            self.pods = {k: v for k, v in (("left", _fp_byte(p[0])), ("right", _fp_byte(p[1]))) if v}
            case = _fp_byte(p[2])
            if case:
                self.case = dict(case, seen=int(time.time()))
            elif self.case:
                self.case["charging"] = False  # kutu artık bildirmiyor: son yüzde kalır, şarj bilgisi eskidir

    def poll(self):
        if self.sock and time.monotonic() - self.heard > _FP_REFRESH:
            self.close()
        if self.sock:
            self._drain(0)
        if not self.sock:
            self.pods = {}
            if time.monotonic() >= self.retry_at:
                self._open()
        if not self.pods:
            return {}
        return dict(self.pods, **({"case": dict(self.case)} if self.case else {}))


def _fp_parts(mac):
    return _fp.setdefault(mac, _FastPair(mac)).poll()


def _fp_disconnected(connected):
    for mac, f in _fp.items():
        if mac not in connected:
            f.close()
            f.pods, f.retry_at = {}, 0.0  # kutunun son değeri kalır


# --------------------------------------------------------------------------------------------
# PASİF kaynaklar: çekirdeğin power_supply düğümleri ve BlueZ Battery1. Cihaza hiçbir şey yazılmaz.
# --------------------------------------------------------------------------------------------
_PS = "/sys/class/power_supply"
_LEVEL_PCT = {"Critical": 5, "Low": 20, "Normal": 60, "High": 80, "Full": 100}


def _rd(path, default=""):
    try:
        with open(path) as f:
            return f.read().strip()
    except OSError:
        return default


def poll_power_supply(hids, cfg):
    res = []
    try:
        names = os.listdir(_PS)
    except OSError:
        return res
    for n in names:
        d = os.path.join(_PS, n)
        # Logitech'i kendimiz, SteelSeries'i headsetcontrol ile okuyoruz. Çekirdek 7.3'ün hid_steelseries_arctis
        # sürücüsü kulaklık kapalıyken de alıcı için sabit %100 veriyor.
        if _rd(f"{d}/scope") != "Device" or n.startswith(("hidpp_battery", "steelseries_headset_battery")):
            continue
        cap, level, status = _rd(f"{d}/capacity"), _rd(f"{d}/capacity_level"), _rd(f"{d}/status")
        approx = False
        if cap.isdigit():
            pct = int(cap)
        elif level in _LEVEL_PCT:
            pct, approx = _LEVEL_PCT[level], True
        else:
            pct = None
        model = _rd(f"{d}/model_name") or n
        kind = "gamepad" if n.startswith(("nintendo_", "sony_", "ps_controller", "xpadneo")) else "other"
        # Ad sonundaki HID sıra numarası (.004E) her takışta değişir; kararlı kimlik için at, UNIQ (BT'de MAC) ekle.
        uniq = ""
        for line in _rd(f"{d}/device/uevent").splitlines():
            if line.startswith("HID_UNIQ="):
                uniq = line.split("=", 1)[1]
        base = re.sub(r"\.[0-9A-Fa-f]{4,}$", "", n)
        rid = f"ps:{base}" + (f":{uniq}" if uniq else "")
        res.append(Reading(id=rid, name=cfg.get("names", {}).get(rid, model), kind=kind, percent=pct, approx=approx,
                           charging=status == "Charging", full=status == "Full", detail="çekirdek power_supply"))
    return res


_BT_KIND = {"audio-headset": "headset", "audio-headphones": "headset", "input-mouse": "mouse",
            "input-keyboard": "keyboard", "input-gaming": "gamepad", "audio-card": "speaker",
            "audio-speakers": "speaker"}


def poll_bluez(hids, cfg):
    try:
        out = subprocess.run(["busctl", "--system", "--json=short", "call", "org.bluez", "/",
                              "org.freedesktop.DBus.ObjectManager", "GetManagedObjects"],
                             capture_output=True, text=True, timeout=5).stdout
        objs = json.loads(out)["data"][0]
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError) as e:
        log.debug("bluez: %s", e)
        return []
    _fp_disconnected({i["org.bluez.Device1"]["Address"]["data"] for i in objs.values()
                      if i.get("org.bluez.Device1", {}).get("Connected", {}).get("data")})
    res = []
    for path, ifs in objs.items():
        dev, bat = ifs.get("org.bluez.Device1"), ifs.get("org.bluez.Battery1")
        if not dev or not bat or not dev.get("Connected", {}).get("data"):
            continue
        pct = bat.get("Percentage", {}).get("data")
        mac = dev.get("Address", {}).get("data", path.rsplit("dev_", 1)[-1])
        if mac.upper() in {d["mac"].upper() for d in cfg.get("soundcore", [])}:
            continue  # kendi sürücüsü okuyor (BlueZ'un değeri sabit/şüpheli)
        rid = f"bt:{mac}"
        kind = _BT_KIND.get(dev.get("Icon", {}).get("data", ""), "other")
        parts, charging = {}, False
        if kind == "headset" and _FP_UUID in dev.get("UUIDs", {}).get("data", []):
            parts = _fp_parts(mac)
            pods = [parts[k] for k in ("left", "right") if k in parts]
            if pods:
                # Kullanımdaki (şarjda olmayan) kulaklıkların en düşüğü; ikisi de kutudaysa hepsinin en düşüğü.
                pct = min(p["percent"] for p in ([p for p in pods if not p["charging"]] or pods))
                charging = all(p["charging"] for p in pods)
        res.append(Reading(id=rid, name=cfg.get("names", {}).get(rid, dev.get("Alias", {}).get("data", mac)),
                           kind=kind, percent=pct if isinstance(pct, int) else None, charging=charging,
                           detail="Bluetooth", parts=parts))
    return res
