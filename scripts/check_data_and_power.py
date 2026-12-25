#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_1 ATTACH & ACTIVATE ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.SetProperty string:RoamingAllowed variant:boolean:true 2>&1
sleep 1
dbus-send --system --print-reply --dest=org.ofono /ril_1/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true 2>&1
sleep 4
echo "=== CONNMGR AFTER ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CONTEXT1 AFTER ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 45
echo "=== NETREG AFTER ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== IP ADDR ccmni ==="
ip -brief addr show | grep -E 'ccmni|wlan'
echo "=== POWER / PHOSH ==="
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings list-recursively org.gnome.settings-daemon.plugins.power" 2>&1 | grep -iE 'button|sleep|idle|power|screen|ambient'
echo "=== CHECK KEY_POWER & BACKLIGHT ==="
python3 - <<'PY'
import fcntl, os
for dev in ["/dev/input/event0", "/dev/input/event1", "/dev/input/event2", "/dev/input/event4"]:
    try:
        fd = os.open(dev, os.O_RDONLY)
        name = fcntl.ioctl(fd, 0x80404506, bytes(64)).split(b"\x00", 1)[0].decode(errors="replace")
        ev = int.from_bytes(fcntl.ioctl(fd, 0x80044520, bytes(4)), "little")
        keys = fcntl.ioctl(fd, 0x80204521, bytes(32))
        has_pwr = bool(keys[116 // 8] & (1 << (116 % 8)))
        os.close(fd)
        print(dev, name, "has_KEY_POWER=", has_pwr)
    except Exception as e:
        print(dev, e)
PY
ls -la /sys/class/graphics/fb0/blank /sys/class/leds/lcd-backlight/brightness 2>&1
echo "=== CHECK WHICH POWER/DISPLAY PACKAGES ==="
which wlopm wlr-randr droidian-power-key-daemon mce hybris-backlight 2>&1
dpkg -l | grep -iE 'phosh|phoc|gnome-settings|repowers|droidian-.*power|sensor|wlopm' | awk '{print $2, $3}'
'''

print(phone_cmd.run(script, timeout=25.0))
