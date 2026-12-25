#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 WITH radioInterface=1.1 AND useDataProfiles=false ==="
cat > /etc/ofono/binder.conf <<'CONF'
[Settings]
ExpectSlots = slot1,slot2
RadioInterface = 1.1

[slot1]
path = /ril_0
slot = 0
useDataProfiles = false
defaultDataProfileId = 0

[slot2]
path = /ril_1
slot = 1
useDataProfiles = false
defaultDataProfileId = 0
CONF
systemctl restart ofono.service ModemManager.service
sleep 10
echo "=== CHECK CONNECTION ==="
journalctl -u ofono -n 15 --no-pager | grep -E 'Connected to|data|gprs|attach|error'
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultDataSim string:/ril_0 2>&1
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.SetDefaultVoiceSim string:/ril_0 2>&1
sleep 3
echo "=== /ril_0 NETREG & CONNMGR ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK /usr/share/ofono/scripts/list-contexts ==="
python3 /usr/share/ofono/scripts/list-contexts 2>&1 | head -n 30
'''

print(phone_cmd.run(script, timeout=35.0))
