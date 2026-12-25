#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== TAIL OF /tmp/ofono_b.log ==="
tail -n 65 /tmp/ofono_b.log
echo "=== TEST radioInterface=1.0 IN [slot1] ==="
cat > /etc/ofono/binder.conf <<'CONF'
[Settings]
ExpectSlots = slot1,slot2

[slot1]
path = /ril_0
slot = 0
radioInterface = 1.0
useDataProfiles = false

[slot2]
path = /ril_1
slot = 1
radioInterface = 1.0
useDataProfiles = false
CONF
systemctl restart ofono.service ModemManager.service
sleep 12
echo "=== CHECK /ril_0 ==="
journalctl -u ofono --no-pager -n 30 | grep -iE 'Connected to|data|gprs|attach|error|fail|unexpected' | tail -n 15
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
'''

print(phone_cmd.run(script, timeout=35.0))
