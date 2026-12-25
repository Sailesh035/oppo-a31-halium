#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 NETREG & CONNMGR ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== RADIO LOGCAT DATA REG & ALLOWED ==="
PID="$(pgrep -f '^/init$' | head -n 1)"
nsenter -t "$PID" -m -p -i -- /system/bin/logcat -b radio -d 2>&1 | grep -iE 'getDataReg|dataReg|SERVICE_STATE|setDataAllowed|allowData|initialAttach|InitialAttach|DATA_CALL|setupData|CREG|CGREG|CEREG|ps_reg' | tail -n 45
echo "=== OFONO BINDER PLUGIN / CONFIG ==="
dpkg -l | grep -iE 'ofono|gbinder|binder' | awk '{print $2, $3}'
'''

print(phone_cmd.run(script, timeout=15.0))
