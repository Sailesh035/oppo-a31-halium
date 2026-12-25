#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 ON IRadio 1.2 ==="
journalctl -u ofono --no-pager | grep 'Connected to' | tail -n 4
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK nmcli gsm connect ==="
nmcli connection delete Airtel 2>/dev/null || true
nmcli connection add type gsm ifname /ril_0 con-name Airtel apn airtelgprs.com 2>&1
nmcli connection up Airtel 2>&1
sleep 4
echo "=== CHECK AFTER nmcli ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
ip -brief addr show | grep -E 'ccmni|wlan'
ip route show 2>&1
ping -c 2 -W 3 1.1.1.1 2>&1
'''

print(phone_cmd.run(script, timeout=30.0))
