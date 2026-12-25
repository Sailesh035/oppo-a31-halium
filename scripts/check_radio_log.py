#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== /ril_0 RADIO & NETREG & CONNMGR ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.RadioSettings.GetProperties 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK /ril_0 CONTEXTS ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetContexts 2>&1 | grep -E 'object path|Active|AccessPointName|Protocol|Settings' -A 1 | head -n 30
echo "=== CHECK OFONO LOG ==="
journalctl -u ofono -n 20 --no-pager 2>&1
echo "=== ANDROID RADIO LOGCAT ==="
PID="$(pgrep -f '^/init$' | head -n 1)"
[ -n "$PID" ] && nsenter -t "$PID" -m -p -i -- /system/bin/logcat -b radio -d -t 80 2>&1 | grep -iE 'REG|ATTACH|DATA|GPRS|LTE|EPS|REJECT|DENIED|APN|ERR|FAIL|RAT|MODE|SLOT' | tail -n 45
'''

print(phone_cmd.run(script, timeout=20.0))
