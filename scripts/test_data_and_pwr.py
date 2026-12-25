#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_1 AFTER OFONO POWER CYCLE ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.SetProperty string:Powered variant:boolean:false 2>&1
sleep 1
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.SetProperty string:Powered variant:boolean:true 2>&1
sleep 3
echo "=== CONNMGR ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== NETREG ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== TRY MMCLI SIMPLE CONNECT ==="
mmcli -m 0 --simple-connect="apn=airtelgprs.com,ip-type=ipv4v6" 2>&1
sleep 2
ip -brief addr show | grep -E 'ccmni|wlan'
echo "=== CHECK OFONO2MM LOG ==="
journalctl -u ofono2mm -n 15 --no-pager 2>&1
echo "=== CHECK 10_mobile_power_saver & media-keys ==="
cat /usr/share/glib-2.0/schemas/10_mobile_power_saver_droidian_phosh.gschema.override 2>&1
echo "=== CHECK GSETTINGS MEDIA-KEYS POWER ==="
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings list-recursively org.gnome.settings-daemon.plugins.media-keys | grep -iE 'power|screen|lock|suspend'" 2>&1
echo "=== TEST BACKLIGHT 0 -> 255 ==="
CUR=$(cat /sys/class/leds/lcd-backlight/brightness)
echo "current_bl=$CUR"
'''

print(phone_cmd.run(script, timeout=25.0))
