#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 NOW ==="
journalctl -u ofono --no-pager | grep 'Connected to' | tail -n 6
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK OFONO-BINDER-PLUGIN EXT MTK ==="
echo "=== CHECK BINDER_GPRS STRINGS ==="
python3 - <<'PY'
import re
d = open("/usr/lib/aarch64-linux-gnu/ofono/plugins/binderplugin.so", "rb").read()
for s in re.findall(rb"[ -~]{12,}", d):
    if any(k in s for k in (b"Attached", b"attach", b"data_reg", b"DataReg", b"gprs", b"GPRS", b"DataAllowed", b"DataProfile")):
        print(s.decode("ascii", "ignore"))
PY
'''

print(phone_cmd.run(script, timeout=15.0))
