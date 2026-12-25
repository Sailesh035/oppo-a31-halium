#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
cat > /usr/local/sbin/oppo-powerkey.py <<'PWRPY'
#!/usr/bin/env python3
"""Toggle lcd-backlight on short KEY_POWER press while keeping audio playing."""
import os
import struct
import subprocess
import time

EVENT_DEV = "/dev/input/event1"  # mtk-kpd
BL_PATH = "/sys/class/leds/lcd-backlight/brightness"
EV_KEY = 1
KEY_POWER = 116
SHORT_PRESS_MAX = 0.8

saved_bl = 512
t_down = None

def read_bl() -> int:
    try:
        with open(BL_PATH, "r") as f:
            return int(f.read().strip())
    except Exception:
        return 0

def write_bl(val: int) -> None:
    try:
        with open(BL_PATH, "w") as f:
            f.write(f"{val}\n")
    except Exception:
        pass

def set_screensaver(active: bool) -> None:
    arg = "boolean:true" if active else "boolean:false"
    try:
        subprocess.Popen(
            [
                "su", "-s", "/bin/sh", "droidian", "-c",
                f"DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus "
                f"dbus-send --session --dest=org.gnome.ScreenSaver "
                f"/org/gnome/ScreenSaver org.gnome.ScreenSaver.SetActive {arg}",
            ],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    except Exception:
        pass

def main() -> None:
    global saved_bl, t_down
    ev_fmt = "llHHi"
    ev_size = struct.calcsize(ev_fmt)
    while not os.path.exists(EVENT_DEV):
        time.sleep(1.0)
    fd = os.open(EVENT_DEV, os.O_RDONLY)
    try:
        while True:
            raw = os.read(fd, ev_size)
            if not raw or len(raw) < ev_size:
                time.sleep(0.05)
                continue
            _, _, ev_type, code, value = struct.unpack(ev_fmt, raw)
            if ev_type != EV_KEY or code != KEY_POWER:
                continue
            if value == 1:
                t_down = time.monotonic()
            elif value == 0 and t_down is not None:
                held = time.monotonic() - t_down
                t_down = None
                if held < SHORT_PRESS_MAX:
                    cur = read_bl()
                    if cur > 0:
                        if cur >= 64:
                            saved_bl = cur
                        write_bl(0)
                        set_screensaver(True)
                        time.sleep(0.3)
                        if read_bl() != 0:
                            write_bl(0)
                    else:
                        set_screensaver(False)
                        write_bl(saved_bl)
    finally:
        os.close(fd)

if __name__ == "__main__":
    main()
PWRPY
chmod 755 /usr/local/sbin/oppo-powerkey.py

cat > /etc/systemd/system/oppo-powerkey.service <<'PWRSVC'
[Unit]
Description=Oppo A31 short power-key screen-off toggle (keeps audio playing)
After=systemd-logind.service phosh.service

[Service]
Type=simple
ExecStart=/usr/bin/python3 /usr/local/sbin/oppo-powerkey.py
Restart=always
RestartSec=2

[Install]
WantedBy=multi-user.target
PWRSVC

systemctl daemon-reload
systemctl enable --now oppo-powerkey.service
systemctl --no-pager status oppo-powerkey.service | head -n 12
echo "=== CHECK BACKLIGHT NOW ==="
cat /sys/class/leds/lcd-backlight/brightness
'''

print(phone_cmd.run(script, timeout=15.0))
