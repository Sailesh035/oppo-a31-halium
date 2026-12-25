#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== CONNSYS ==="
getprop vendor.connsys.driver.ready
echo "=== SET BT MAC ==="
mkdir -p /var/lib/bluetooth
BT_HEX="$(od -An -tx1 -N6 /mnt/vendor/nvdata/APCFG/APRDEB/BT_Addr 2>/dev/null | tr -s ' \n' ':' | sed 's/^://;s/:$//' | tr 'a-f' 'A-F')"
echo "BT_HEX=$BT_HEX"
[ ${#BT_HEX} -eq 17 ] && echo "$BT_HEX" > /var/lib/bluetooth/board-address
echo "=== INSMOD WLAN ==="
sync
insmod /tmp/wlan_drv_gen4m.ko
sleep 2
if [ ! -d /sys/class/net/wlan0 ]; then
    echo "wlan0 missing, writing 1 to /dev/wmtWifi"
    echo 1 > /dev/wmtWifi
    sleep 3
fi
echo "=== WLAN0 ==="
ip link show wlan0 2>&1
echo "=== WIFI RADIO ==="
nmcli radio wifi on 2>&1
sleep 2
nmcli device status 2>&1
echo "=== WIFI SCAN ==="
nmcli device wifi list 2>&1 | head -n 25
echo "=== BT ==="
systemctl restart bluebinder.service 2>&1
sleep 3
bluetoothctl list 2>&1
bluetoothctl show 2>&1
'''

print(phone_cmd.run(script, timeout=25.0))
