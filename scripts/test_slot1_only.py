#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== TEST ExpectSlots=slot1 ONLY ==="
cat > /etc/ofono/binder.conf <<'CONF'
[Settings]
ExpectSlots = slot1

[slot1]
path = /ril_0
slot = 0
CONF
systemctl restart ofono.service ModemManager.service
sleep 12
echo "=== /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK /usr/share/ofono/scripts/enable-gprs ==="
python3 /usr/share/ofono/scripts/enable-gprs /ril_0 2>&1
sleep 4
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== TEST nmcli gsm ifname * ==="
nmcli connection delete Airtel 2>/dev/null || true
nmcli connection add type gsm ifname "*" con-name Airtel apn airtelgprs.com 2>&1
nmcli connection up Airtel 2>&1
sleep 4
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 45
ip -brief addr show | grep -E 'ccmni|wlan'
ip route show 2>&1
ping -c 2 -W 3 1.1.1.1 2>&1
'''

print(phone_cmd.run(script, timeout=45.0))
