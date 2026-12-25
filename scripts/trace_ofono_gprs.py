#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
systemctl stop ofono.service
nohup /usr/sbin/ofonod -d 'src/binder_gprs.c,src/binder_data.c,src/binder_network.c,src/binder_netreg.c' -n >/tmp/ofono_g.log 2>&1 &
OPID=$!
sleep 32
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.ConnectionManager.GetProperties 2>&1
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.NetworkRegistration.GetProperties 2>&1 | grep -E 'Status|Technology|Name|Strength' -A 1
kill $OPID 2>/dev/null || true
wait $OPID 2>/dev/null || true
systemctl start ofono.service
grep -iE 'slot1|data|gprs|attach|allow|reg|error|fail|unexpected|Connected' /tmp/ofono_g.log | tail -n 80
'''

print(phone_cmd.run(script, timeout=50.0))
