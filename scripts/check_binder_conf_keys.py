#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 /vendor/manifest.xml IRadio ==="
grep -A 6 'hardware.radio' /android/vendor/manifest.xml 2>&1 | head -n 30
echo "=== CHECK ALL CONFIG KEYS IN binderplugin.so ==="
python3 - <<'PY'
import re
for p in ["/usr/lib/aarch64-linux-gnu/ofono/plugins/binderplugin.so", "/usr/lib/aarch64-linux-gnu/libgbinder-radio.so.1"]:
    try:
        d = open(p, "rb").read()
        print("FILE:", p)
        hits = sorted({m.decode("ascii") for m in re.findall(rb"[a-zA-Z][a-zA-Z0-9_]{3,35}", d)
                       if any(k in m.lower() for k in [b"datareg", b"dataprot", b"dataprof", b"dataallow", b"radiointerface", b"radioversion", b"ignoreapn", b"expectslot", b"empty", b"setdata", b"use_", b"lte", b"gprs", b"attach", b"slot", b"force", b"legacy", b"mtu", b"rat", b"reg_state", b"replace"])})
        for h in hits:
            if len(h) < 30:
                print(" ", h)
    except FileNotFoundError:
        pass
PY
echo "=== CHECK /ril_0 OFONO NOW ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
echo "=== CHECK /usr/share/ofono/scripts/enable-gprs ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.SetProperty string:Powered variant:boolean:true 2>&1
echo "=== CHECK LOGCAT FOR RILC getDataReg ==="
PID="$(pgrep -f '^/init$' | head -n 1)"
nsenter -t "$PID" -m -p -i -- /system/bin/logcat -b radio -d 2>&1 | grep -E 'RIL-Parcel.*data|getDataRegistrationState|dataReg' | tail -n 15
'''

print(phone_cmd.run(script, timeout=15.0))
