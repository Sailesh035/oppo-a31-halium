#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /usr/bin/gbinder* ==="
ls /usr/bin/gbinder* 2>&1
echo "=== CHECK /ril_0 IN OFONO NOW ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== CHECK NetworkManager LOG FOR Airtel ==="
journalctl -u NetworkManager -n 25 --no-pager 2>&1 | grep -iE 'ril|airtel|gsm|modem|fail|error|activate' | tail -n 20
echo "=== CHECK OFONO LOG FOR /ril_0 DATA ==="
journalctl -u ofono -n 40 --no-pager 2>&1 | grep -iE 'data|gprs|attach|error|fail|unexpected|Connected|low data' | tail -n 20
echo "=== CHECK POWERKEY SERVICE ==="
systemctl is-active oppo-powerkey.service
cat /sys/class/leds/lcd-backlight/brightness
echo "=== CHECK Wi-Fi & BT ==="
nmcli radio wifi
bluetoothctl show 2>&1 | grep -E 'Controller|Powered|PowerState'
echo "=== CHECK OFONO EXT / DATA IN /etc/ofono ==="
cat /etc/ofono/binder.conf
'''

print(phone_cmd.run(script, timeout=15.0))
