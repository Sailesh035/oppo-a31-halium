#!/usr/bin/env python3
"""Set OFONO_IMSI locally to include SIM-specific diagnostics. Keep logs private."""
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

imsi = os.environ.get("OFONO_IMSI", "")
if imsi and not re.fullmatch(r"[0-9]{5,15}", imsi):
    sys.exit("OFONO_IMSI must contain 5 to 15 ASCII digits")
script = r'''
echo "=== CHECK RILC getDataReg / setupData / setDataAllowed ==="
python3 - <<'PY'
import subprocess
p = subprocess.check_output(["pgrep", "-f", "^/init$"]).decode().split()[0]
out = subprocess.check_output(["nsenter", "-t", p, "-m", "-p", "-i", "--", "/system/bin/logcat", "-b", "radio", "-d"], errors="replace")
hits = [l for l in out.splitlines() if any(k in l for k in ("setupData", "SetupData", "setDataAllowed", "AllowData", "allowData", "RmcDc", "EPDN", "CGATT", "CEREG", "CGREG", "data_call", "setInitialAttach")) and "onLinkCapacityEstimate" not in l]
for l in hits[-35:]:
    print(l)
PY
echo "=== CHECK /var/lib/ofono ==="
if [ -n "@IMSI@" ]; then
    ls -la /var/lib/ofono/@IMSI@/ 2>&1
    cat /var/lib/ofono/@IMSI@/gprs 2>&1
else
    echo "Set OFONO_IMSI to include SIM-specific diagnostics"
fi
echo "=== CHECK OFONO /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
'''

print(phone_cmd.run(script.replace("@IMSI@", imsi), timeout=15.0))
