#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 WITH useDataProfiles=true ==="
cat > /etc/ofono/binder.conf <<'CONF'
[Settings]
ExpectSlots = slot1

[slot1]
path = /ril_0
slot = 0
useDataProfiles = true
ignoreApnErrors = true
CONF
echo "=== CHECK IF AT+EGREG OR RIL CALLS setDataAllowed ==="
cat /var/lib/ofono/ril 2>&1
systemctl restart ofono.service ModemManager.service
sleep 12
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== TRY /ril_0/context1 ACTIVATE ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0/context1 org.ofono.ConnectionContext.SetProperty string:Active variant:boolean:true 2>&1
echo "=== CHECK RILC LOG ==="
python3 - <<'PY'
import subprocess
p = subprocess.check_output(["pgrep", "-f", "^/init$"]).decode().split()[0]
out = subprocess.check_output(["nsenter", "-t", p, "-m", "-p", "-i", "--", "/system/bin/logcat", "-b", "radio", "-d"], errors="replace")
for l in out.splitlines()[-250:]:
    if any(k in l for k in ("DataAllowed", "allowData", "setData", "SetData", "setupData", "SetupData", "dataCall", "RmcDcReq", "getDataReg")) and "initState" not in l:
        print(l)
PY
'''

print(phone_cmd.run(script, timeout=35.0))
