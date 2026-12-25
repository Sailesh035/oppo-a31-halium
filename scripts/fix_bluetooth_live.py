import phone_cmd

script = r'''
echo "=== 1. CHECK REAL BT ADDRESS FROM ANDROID PROPS ==="
PID=$(pgrep -f '^/init$' | head -n 1)
for p in ro.bt.bdaddr_path ro.vendor.bt.bdaddr_path persist.vendor.service.bdroid.bdaddr vendor.connsys.driver.ready; do
    echo "$p = $(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$p" 2>&1)"
done
ls -la /mnt/vendor/nvdata/APCFG/APRDEB/BT_Addr 2>&1

echo "=== 2. FIX bluebinder_post.sh + SET /var/lib/bluetooth/board-address ==="
sed -i 's/ == / = /g' /usr/bin/droid/bluebinder_post.sh
mkdir -p /var/lib/bluetooth
if [ ! -s /var/lib/bluetooth/board-address ]; then
    # Try reading 6-byte BT MAC from MediaTek nvdata BT_Addr; fall back to local unicast MAC derived from serial
    python3 - <<'PY'
import pathlib, hashlib
p = pathlib.Path("/mnt/vendor/nvdata/APCFG/APRDEB/BT_Addr")
mac = None
if p.exists():
    raw = p.read_bytes()[:6]
    if len(raw) == 6 and any(raw) and raw != b"\xff"*6:
        mac = ":".join(f"{b:02X}" for b in raw)
if not mac:
    h = hashlib.sha256(b"oppo-a31-bt-CY8POJTKEE7TORIV").digest()
    mac = ":".join([f"{(h[0] & 0xFE) | 0x02:02X}"] + [f"{b:02X}" for b in h[1:6]])
out = pathlib.Path("/var/lib/bluetooth/board-address")
out.write_text(mac + "\n")
out.chmod(0o644)
print("WROTE_BT_ADDR:", mac)
PY
fi

echo "=== 3. RESTART bluebinder.service & VERIFY BLUETOOTH ==="
systemctl restart bluebinder.service 2>&1
sleep 4
systemctl --no-pager is-active bluebinder.service bluetooth.service
journalctl --no-pager -u bluebinder.service -n 12 2>&1
bluetoothctl list 2>&1
bluetoothctl show 2>&1 | head -n 20
'''

print(phone_cmd.run(script, timeout=22.0))
