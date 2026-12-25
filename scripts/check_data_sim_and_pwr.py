#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== OFONO NEMOMOBILE MM ==="
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.GetAll 2>&1
echo "=== CHECK SET DATA SIM ==="
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultDataSim string:/ril_1 2>&1
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultVoiceSim string:/ril_1 2>&1
sleep 4
echo "=== CHECK /ril_1 AFTER SET DEFAULT DATA SIM ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK MMCLI / OFONO / NM ==="
nmcli -g NAME,TYPE,DEVICE connection show 2>&1
echo "=== CHECK MOBILE-POWER-SAVER & LOGIND ==="
dpkg -L mobile-power-saver-droidian-phosh 2>&1
echo "=== CHECK PHOC/PHOSH KEYBINDINGS & SCREENSAVER ==="
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings list-recursively sm.puri.phosh.lockscreen; DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.screensaver lock-enabled" 2>&1
echo "=== CHECK /sys/class/graphics/fb0/blank & BACKLIGHT ==="
cat /sys/class/graphics/fb0/blank 2>&1
cat /sys/class/leds/lcd-backlight/brightness 2>&1
echo "=== CHECK PHOSH POWER BUTTON ACTION ==="
grep -rn 'power-button\|XF86PowerOff\|KEY_POWER\|HandlePowerKey' /etc/ /usr/share/phosh/ /usr/share/glib-2.0/schemas/ 2>/dev/null | head -n 30
'''

print(phone_cmd.run(script, timeout=25.0))
