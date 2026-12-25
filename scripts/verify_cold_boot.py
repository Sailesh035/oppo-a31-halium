#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== KERNEL & MODULES ==="
uname -a
lsmod
echo "=== DEV NODES ==="
ls -la /dev/wmt* /dev/stpbt /dev/vhci 2>&1
echo "=== CONN INIT SERVICE ==="
cat /run/oppo-conn.log 2>&1
systemctl --no-pager status oppo-conn-init.service 2>&1 | head -n 15
dmesg | grep 'oppo-conn:' | tail -n 15
echo "=== BLUETOOTH ==="
cat /var/lib/bluetooth/board-address 2>&1
bluetoothctl list 2>&1
bluetoothctl show 2>&1 | grep -E 'Controller|Manufacturer|Version|Powered|PowerState|Audio|Headset'
echo "=== WIFI ==="
ip link show wlan0 2>&1
nmcli radio wifi 2>&1
nmcli device status 2>&1 | grep -E 'DEVICE|wlan0|ril_|p2p'
nmcli device wifi list 2>&1 | head -n 15
echo "=== UI / PERF / POWER ==="
systemctl is-active phosh.service oppo-gpu-perf.service 2>&1
grep '^scale =' /usr/share/phosh/phoc.ini 2>&1
cat /proc/gpufreq/gpufreq_opp_freq 2>&1
cat /sys/kernel/debug/displowpower/idletime 2>&1
cat /etc/systemd/logind.conf.d/99-oppo-powerkey.conf 2>&1
echo "=== OFONO ==="
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | grep -E 'object path|string "Online"|string "Powered"|string "Manufacturer"|string "Revision"' | head -n 20
'''

print(phone_cmd.run(script, timeout=20.0))
