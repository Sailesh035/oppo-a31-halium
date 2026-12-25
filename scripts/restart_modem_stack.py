#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== UNITS ==="
systemctl list-unit-files | grep -iE 'ofono|modem'
systemctl restart ofono.service ModemManager.service 2>&1 || true
sleep 6
echo "=== OFONO MODEMS ==="
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | grep -E 'object path|Online|Powered|ConnectionManager|NetworkRegistration' -A 1
echo "=== /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultDataSim string:/ril_0 2>&1
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultVoiceSim string:/ril_0 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK /ril_0/context1 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 30
echo "=== CHECK mmcli & nmcli ==="
mmcli -L 2>&1
nmcli device status 2>&1 | grep -E 'DEVICE|ril|wlan'
'''

print(phone_cmd.run(script, timeout=25.0))
