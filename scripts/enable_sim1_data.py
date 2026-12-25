#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== SET /ril_0 ONLINE + DEFAULT DATA/VOICE ==="
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultDataSim string:/ril_0 2>&1
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultVoiceSim string:/ril_0 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.Modem.SetProperty string:Online variant:boolean:false 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.Modem.SetProperty string:Online variant:boolean:true 2>&1
sleep 8
echo "=== NETREG /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== CONNMGR /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== ACTIVATE /ril_0/context1 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true 2>&1
sleep 4
echo "=== CONTEXT1 AFTER ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 55
echo "=== IP ADDR ccmni ==="
ip -brief addr show | grep -E 'ccmni|wlan'
echo "=== ROUTE ==="
ip route show 2>&1
'''

print(phone_cmd.run(script, timeout=30.0))
