"""Linux hidraw erişimi: cihaz listeleme, rapor yazma/okuma, feature raporları (sadece stdlib)."""
import fcntl
import os
import re
import select
import time
from dataclasses import dataclass


def _ioc(direction, nr, size):
    return (direction << 30) | (size << 16) | (ord("H") << 8) | nr


def _hidiocsfeature(n):
    return _ioc(3, 0x06, n)  # _IOC_READ|_IOC_WRITE


def _hidiocgfeature(n):
    return _ioc(3, 0x07, n)


@dataclass
class HidInfo:
    node: str          # /dev/hidrawN
    vid: int
    pid: int
    iface: int         # USB arayüz numarası (-1: USB değil)
    name: str          # HID_NAME
    descriptor: bytes  # rapor tanımlayıcısı (çekirdeğin önbelleği)

    def usage_page(self):
        """Tanımlayıcının ilk Usage Page öğesi (yoksa -1)."""
        d = self.descriptor
        if len(d) >= 3 and d[0] == 0x06:
            return d[1] | (d[2] << 8)
        if len(d) >= 2 and d[0] == 0x05:
            return d[1]
        return -1

    def label(self):
        return f"{self.vid:04X}:{self.pid:04X} if{self.iface} {self.node}"


_HID_RE = re.compile(r"^[0-9A-Fa-f]{4}:([0-9A-Fa-f]{4}):([0-9A-Fa-f]{4})\.[0-9A-Fa-f]+$")


def enumerate_hid():
    out = []
    base = "/sys/class/hidraw"
    try:
        names = sorted(os.listdir(base), key=lambda n: int(n[6:]) if n[6:].isdigit() else 0)
    except OSError:
        return out
    for n in names:
        dev = os.path.realpath(os.path.join(base, n, "device"))
        m = _HID_RE.match(os.path.basename(dev))
        if not m:
            continue
        parent = os.path.basename(os.path.dirname(dev))  # ör. 1-1:1.2
        iface = -1
        if ":" in parent and "." in parent:
            try:
                iface = int(parent.rsplit(".", 1)[1])
            except ValueError:
                pass
        name = ""
        try:
            with open(os.path.join(dev, "uevent")) as f:
                for line in f:
                    if line.startswith("HID_NAME="):
                        name = line.split("=", 1)[1].strip()
        except OSError:
            pass
        try:
            with open(os.path.join(dev, "report_descriptor"), "rb") as f:
                desc = f.read()
        except OSError:
            desc = b""
        out.append(HidInfo("/dev/" + n, int(m.group(1), 16), int(m.group(2), 16), iface, name, desc))
    return out


class Hid:
    """Tek bir hidraw düğümü. `with Hid(info) as h:` ile kullan."""

    def __init__(self, info):
        self.info = info
        self.fd = os.open(info.node, os.O_RDWR | os.O_CLOEXEC | os.O_NONBLOCK)

    def close(self):
        if self.fd is not None:
            os.close(self.fd)
            self.fd = None

    def __enter__(self):
        return self

    def __exit__(self, *a):
        self.close()

    def write(self, data):
        return os.write(self.fd, bytes(data)) == len(data)

    def read(self, timeout_ms):
        """Bir input raporu; zaman aşımında None. Numaralı raporlarda ilk byte rapor ID'sidir."""
        r, _, _ = select.select([self.fd], [], [], max(0, timeout_ms) / 1000)
        if not r:
            return None
        try:
            return os.read(self.fd, 1024)
        except BlockingIOError:
            return None

    def flush(self):
        while self.read(0) is not None:
            pass

    def read_until(self, match, timeout_ms):
        """match(rapor) True olan ilk raporu döndürür; yoksa None."""
        end = time.monotonic() + timeout_ms / 1000
        while True:
            left = int((end - time.monotonic()) * 1000)
            if left <= 0:
                return None
            r = self.read(left)
            if r is not None and match(r):
                return r

    def set_feature(self, data):
        buf = bytearray(data)
        fcntl.ioctl(self.fd, _hidiocsfeature(len(buf)), buf)
        return True

    def get_feature(self, report_id, length):
        """length: rapor ID byte'ı dahil toplam uzunluk. Dönen veri ID ile başlar."""
        buf = bytearray(length)
        buf[0] = report_id
        n = fcntl.ioctl(self.fd, _hidiocgfeature(length), buf)
        return bytes(buf[: n if isinstance(n, int) and n > 0 else length])
