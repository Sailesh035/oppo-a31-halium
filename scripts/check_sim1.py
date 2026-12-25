#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== OFONO MODEMS ==="
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | grep -E 'object path|string "Online"|string "Powered"|string "org.ofono.ConnectionManager"|string "org.ofono.NetworkRegistration"' -A 1
echo "=== SIM /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.SimManager.GetProperties 2>&1 | grep -E 'Present|ServiceProviderName|MobileCountryCode|MobileNetworkCode|SubscriberIdentity' -A 1
echo "=== NETREG /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== CONNMGR /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CONTEXTS /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 45
echo "=== MMCLI -m 0 ==="
mmcli -L 2>&1
mmcli -m 0 2>&1 | grep -E 'device id|state:|access tech|signal quality|operator|registration|current:'
echo "=== IP ccmni ==="
ip -brief addr show | grep -E 'ccmni|wlan'
echo "=== RADIO PROPS ==="
getprop | grep -E 'persist.vendor.radio.(simswitch|mtk_ps2_rat|mtk_ps3_rat|ls1icid|ls2icid)' | sort
'''

print(phone_cmd.run(script, timeout=20.0))
