#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== MMCLI ==="
mmcli -L 2>&1
mmcli -m 0 2>&1 | head -n 40
mmcli -m 1 2>&1 | head -n 40
echo "=== OFONO / ORG.OFONO.MANAGER ==="
dbus-send --system --print-reply --dest=org.ofono / org.freedesktop.DBus.Introspectable.Introspect 2>&1 | grep -i 'interface name'
echo "=== OFONO DATA / MODEM SWITCH ==="
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Ext.GetProperties 2>&1 | head -n 20
cat /etc/ofono/binder.conf
echo "=== CHECK /usr/bin/ofono2mm & nm ==="
nmcli radio 2>&1
echo "=== CHECK SCREENSAVER & BACKLIGHT ==="
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.settings-daemon.plugins.power power-button-action; DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings range org.gnome.settings-daemon.plugins.power power-button-action" 2>&1
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus dbus-send --session --print-reply --dest=org.gnome.ScreenSaver /org/gnome/ScreenSaver org.gnome.ScreenSaver.GetActive" 2>&1
cat /sys/class/leds/lcd-backlight/brightness
echo "=== CHECK PHOSH POWER KEY BINDING ==="
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.mutter.keybindings 2>&1 || true; DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings list-recursively sm.puri.phosh | grep -iE 'power|lock|blank|sleep|screen'" 2>&1
echo "=== CHECK MOBILE-POWER-SAVER ==="
cat /etc/mobile-power-saver* 2>&1 | head -n 20
'''

print(phone_cmd.run(script, timeout=20.0))
