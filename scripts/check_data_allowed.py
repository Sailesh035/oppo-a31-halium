#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 DEFAULT DATA & ATTACH ==="
dbus-send --system --print-reply --dest=org.ofono / org.nemomobile.ofono.ModemManager.GetAll 2>&1
echo "=== CHECK RADIO LOGCAT FOR RmcDc / setDataAllowed / InitialAttach / PS ==="
PID="$(pgrep -f '^/init$' | head -n 1)"
nsenter -t "$PID" -m -p -i -- /system/bin/logcat -b radio -d 2>&1 | grep -iE 'RmcDc|allowData|DataAllowed|setInitialAttach|SetupData|CEREG|CGREG|ps_reg|ps_rat|EMM|ESM|reject' | tail -n 50
echo "=== CHECK /ril_0/context1 Protocol & ACTIVATE ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Protocol variant:string:dual 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true 2>&1
echo "=== CHECK OFONO /usr/share/ofono/scripts ==="
ls /usr/share/ofono/scripts/ 2>&1 | head -n 30
'''

print(phone_cmd.run(script, timeout=15.0))
