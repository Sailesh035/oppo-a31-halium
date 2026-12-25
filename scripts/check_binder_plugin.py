#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== OFONO /ril_0 CONNMGR NOW ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK /etc/ofono & ofono-configs-binder-common ==="
dpkg -L ofono-configs-binder-common 2>&1
echo "=== CHECK OFONO SERVICE & BINDER PLUGIN ==="
cat /lib/systemd/system/ofono.service 2>&1
cat /etc/ofono/binder.d/* 2>&1
echo "=== CHECK BINDER.SO KEYS ==="
python3 - <<'PY'
import re
for p in ["/usr/lib/aarch64-linux-gnu/ofono/plugins/binderplugin.so", "/usr/lib/aarch64-linux-gnu/ofono/plugins/binder.so"]:
    try:
        d = open(p, "rb").read()
        print("FILE:", p, len(d))
        for kw in [b"Attached", b"gprs_attached", b"data_reg", b"DataReg", b"radio_interface", b"setDataAllowed", b"initialAttach", b"SetInitialAttach", b"mtu", b"useDataProfiles", b"ignore"]:
            hits = sorted({m.decode("ascii", "ignore") for m in re.findall(rb"[ -~]*" + kw + rb"[ -~]*", d)})[:8]
            if hits:
                print(" ", kw.decode(), hits)
    except FileNotFoundError:
        pass
PY
'''

print(phone_cmd.run(script, timeout=15.0))
