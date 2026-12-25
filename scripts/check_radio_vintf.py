#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== VINTF IRADIO ==="
grep -rn -A 5 'hardware.radio' /android/vendor/etc/vintf/ 2>&1 | head -n 30
echo "=== CHECK /ril_0 OFONO ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK binder_gprs_probe / set_attached IN LOG ==="
journalctl -u ofono --no-pager -n 100 | grep -iE 'gprs|attach|data|error|fail|unexpected|radio|slot|binder|ril_0' | tail -n 40
echo "=== CHECK IF useDataProfiles OR radioInterface=1.1 HELP ==="
cat /etc/ofono/binder.conf
echo "=== CHECK OFONO LOG OF getDataRegistrationState ==="
python3 - <<'PY'
import pathlib, subprocess
p = subprocess.check_output(["pgrep", "-f", "^/init$"]).decode().split()[0]
out = subprocess.check_output(["nsenter", "-t", p, "-m", "-p", "-i", "--", "/system/bin/logcat", "-b", "radio", "-d"], errors="replace")
for line in out.splitlines():
    if any(k in line for k in ("RmcDc", "DataReg", "dataReg", "dataCall", "setData", "allowData", "EPDN", "CGATT", "CEREG", "CGREG", "EREG", "EGREG", "ps_reg")):
        if "onLinkCapacityEstimate" not in line:
            print(line)
PY
'''

print(phone_cmd.run(script, timeout=15.0))
