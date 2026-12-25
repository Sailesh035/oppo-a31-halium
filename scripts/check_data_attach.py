#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 CONNMGR + ACTIVATE ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== TRY /ril_0 ATTACH ==="
PID="$(pgrep -f '^/init$' | head -n 1)"
nsenter -t "$PID" -m -p -i -- /system/bin/logcat -b radio -d 2>&1 | grep -iE 'DATA_ALLOW|ALLOW_DATA|SETUP_DATA|INITIAL_ATTACH|ATTACH|CGATT|CEREG|CGREG|PS_REG|REJECT|deny|EMM|data_state|ps_state' | tail -n 55
'''

print(phone_cmd.run(script, timeout=15.0))
