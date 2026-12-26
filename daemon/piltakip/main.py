"""pil-takipd: cihazları periyodik okur, $XDG_RUNTIME_DIR/pil-takip/state.json yazar."""
import argparse
import json
import logging
import os
import re
import signal
import sys
import threading
import time

from . import drivers
from .hidraw import enumerate_hid

log = logging.getLogger("piltakip")

DEFAULT_CFG = {
    "interval": 30,             # saniye
    "asleep_grace": 900,        # okunamayan cihaz bu kadar süre "uyuyor" + son değer olarak kalır (15 dk)
    "logitech_wake_ms": 2500,
    "beitong_kp70b": True,      # KP70B şifresiz sorgu, donanımda doğrulandı
    "no_charging": [],          # şarj bilgisi güvenilmez cihazlar (ör. sabit "şarjda" diyen alıcılar)
    "names": {},                # id -> görünen ad
    "captions": {},             # id -> en fazla 3 harf
    "headsetcontrol": os.path.expanduser("~/.local/bin/headsetcontrol"),
}

_KIND_ORDER = ["headset", "mouse", "keyboard", "gamepad", "speaker", "other"]
_GENERIC_WORDS = {"LOGITECH", "AJAZZ", "STEELSERIES", "ARCTIS", "WIRELESS", "MOUSE", "KEYBOARD", "KABLOSUZ",
                  "FARE", "KLAVYE", "BEITONG", "AULA", "ERGONOMIC", "VERTICAL", "THE"}


def config_path():
    return os.path.join(os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")), "pil-takip", "config.json")


def load_config():
    cfg = dict(DEFAULT_CFG)
    try:
        with open(config_path()) as f:
            cfg.update(json.load(f))
    except FileNotFoundError:
        pass
    except (OSError, ValueError) as e:
        log.warning("config okunamadı (%s), varsayılanlar kullanılıyor", e)
    return cfg


def state_path():
    rt = os.environ.get("XDG_RUNTIME_DIR") or f"/run/user/{os.getuid()}"
    return os.path.join(rt, "pil-takip", "state.json")


class State:
    def __init__(self):
        self.known = {}  # id -> {"reading": Reading, "seen": t}

    def merge(self, readings, cfg, now):
        seen_ids = set()
        for r in readings:
            seen_ids.add(r.id)
            self.known[r.id] = {"reading": r, "seen": now}
        devices = []
        for rid, k in list(self.known.items()):
            r = k["reading"]
            asleep = rid not in seen_ids
            fake_chg = rid in cfg.get("no_charging", [])
            if asleep and now - k["seen"] > cfg["asleep_grace"]:
                del self.known[rid]
                continue
            devices.append({
                "id": rid, "name": cfg["names"].get(rid, r.name), "kind": r.kind,
                "percent": r.percent if r.connected else None, "approx": r.approx,
                "charging": r.charging and not asleep and not fake_chg, "full": r.full and not asleep and not fake_chg,
                "asleep": asleep and r.connected, "connected": r.connected,
                "caption": "", "detail": r.detail, "parts": r.parts,
                "last_seen": int(k["seen"]),
            })
        _assign_captions(devices, cfg)
        devices.sort(key=lambda d: (_KIND_ORDER.index(d["kind"]) if d["kind"] in _KIND_ORDER else 99, d["name"]))
        return devices


def _assign_captions(devices, cfg):
    by_kind = {}
    for d in devices:
        if d["connected"]:
            by_kind.setdefault(d["kind"], []).append(d)
    for group in by_kind.values():
        if len(group) < 2:
            continue
        used = set()
        for i, d in enumerate(group, 1):
            cap = cfg["captions"].get(d["id"])
            if not cap:
                words = [w for w in re.split(r"[^A-Za-z0-9]+", d["name"].upper()) if w and w not in _GENERIC_WORDS]
                cap = ""
                if words:
                    w = words[0]
                    m = re.match(r"[A-Z]+", w)
                    # "AJ159" -> "AJ", "LIFT" -> "LIF", "G502" -> "G50"
                    cap = m.group(0)[:3] if m and len(m.group(0)) >= 2 else w[:3]
            if not cap or cap in used:
                cap = str(i)
            used.add(cap)
            d["caption"] = cap


def write_state(path, devices, cfg):
    os.makedirs(os.path.dirname(path), mode=0o700, exist_ok=True)
    data = {"version": 1, "updated": int(time.time()), "interval": cfg["interval"], "devices": devices}
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def poll_all(cfg, logi):
    hids = enumerate_hid()
    readings = []
    for name, fn in (("logitech", logi.poll), ("headsetcontrol", drivers.poll_headsetcontrol),
                     ("ajazz", drivers.poll_ajazz), ("sonix", drivers.poll_sonix),
                     ("beitong", drivers.poll_beitong), ("soundcore", drivers.poll_soundcore),
                     ("power_supply", drivers.poll_power_supply),
                     ("bluez", drivers.poll_bluez)):
        t = time.monotonic()
        try:
            got = fn(hids, cfg)
        except Exception:  # bir sürücünün hatası diğerlerini durdurmasın
            log.exception("%s sürücüsü hata verdi", name)
            got = []
        log.debug("%s: %d okuma, %.2fs", name, len(got), time.monotonic() - t)
        readings += got
    return readings


def main():
    ap = argparse.ArgumentParser(description="Kablosuz cihaz pil takip servisi")
    ap.add_argument("--once", action="store_true", help="bir kez oku, JSON'u ekrana yaz, çık")
    ap.add_argument("--debug", action="store_true", help="ham cevapları logla")
    args = ap.parse_args()
    logging.basicConfig(level=logging.DEBUG if args.debug or os.environ.get("PILTAKIP_DEBUG") else logging.INFO,
                        format="%(levelname)s %(message)s", stream=sys.stderr)

    cfg = load_config()
    logi = drivers.LogitechDriver()
    state = State()

    if args.once:
        devices = state.merge(poll_all(cfg, logi), cfg, time.time())
        print(json.dumps(devices, ensure_ascii=False, indent=1))
        return

    wake = threading.Event()
    stop = threading.Event()
    signal.signal(signal.SIGTERM, lambda *a: (stop.set(), wake.set()))
    signal.signal(signal.SIGINT, lambda *a: (stop.set(), wake.set()))
    signal.signal(signal.SIGUSR1, lambda *a: wake.set())  # hemen yenile
    signal.signal(signal.SIGHUP, lambda *a: wake.set())

    path = state_path()
    log.info("başladı, durum dosyası %s", path)
    while not stop.is_set():
        cfg = load_config()
        devices = state.merge(poll_all(cfg, logi), cfg, time.time())
        try:
            write_state(path, devices, cfg)
        except OSError as e:
            log.error("durum yazılamadı: %s", e)
        wake.wait(cfg["interval"])
        wake.clear()
    try:
        os.remove(path)
    except OSError:
        pass


if __name__ == "__main__":
    main()
