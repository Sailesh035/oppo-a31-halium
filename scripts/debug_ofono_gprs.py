#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CHECK /ril_0 NOW ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
echo "=== OFONO FULL DEBUG (10s) ==="
systemctl stop ofono.service
timeout 10 /usr/sbin/ofonod -d -n >/tmp/ofono_full.log 2>&1 || true
systemctl start ofono.service
sleep 4
echo "=== GREP DATA/GPRS/ATTACH/REG ==="
grep -iE 'gprs|attach|set_data|dataAllowed|DataReg|reg_state|ril_0.*data|binder_gprs|setInitial|ps_reg|online' /tmp/ofono_full.log | tail -n 80
'''

print(phone_cmd.run(script, timeout=30.0))
