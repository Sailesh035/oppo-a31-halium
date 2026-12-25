#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== NETREG /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== CONNMGR /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== ACTIVATE /ril_0/context1 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:AccessPointName variant:string:airtelgprs.com 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true 2>&1
sleep 5
echo "=== CONTEXT1 AFTER ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 55
echo "=== IP & ROUTE ==="
ip -brief addr show | grep -E 'ccmni|wlan'
ip route show 2>&1
echo "=== PING TEST (via cellular if up) ==="
ping -c 2 -W 3 1.1.1.1 2>&1
'''

print(phone_cmd.run(script, timeout=25.0))
