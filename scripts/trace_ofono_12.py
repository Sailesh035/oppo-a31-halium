#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 WITH IRadio 1.2 + FULL binder_gprs/binder_data TRACE ==="
cat > /etc/ofono/binder.conf <<'CONF'
[Settings]
ExpectSlots = slot1

[slot1]
path = /ril_0
slot = 0
CONF
systemctl stop ofono.service
nohup /usr/sbin/ofonod -d 'src/binder_gprs.c,src/binder_data.c,src/binder_network.c' -n >/tmp/ofono_12.log 2>&1 &
OPID=$!
sleep 25
echo "=== /ril_0 STATE AT 25s ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== TRY SetProperty Active=true ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true 2>&1
kill $OPID 2>/dev/null || true
wait $OPID 2>/dev/null || true
systemctl start ofono.service
echo "=== LOG ==="
cat /tmp/ofono_12.log | tail -n 60
'''

print(phone_cmd.run(script, timeout=45.0))
