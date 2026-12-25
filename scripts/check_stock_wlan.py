import phone_cmd

script = r'''
echo "=== CHECK ANDROID wlan_drv / ro.vendor.wlan.* PROPS ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop 2>&1 | grep -iE "wlan|wifi|connsys|wmt"
echo "=== CHECK STOCK /vendor/lib/modules/wlan_drv_gen4m.ko HINTS ==="
python3 - <<'PY'
import pathlib, re
b = pathlib.Path("/vendor/lib/modules/wlan_drv_gen4m.ko").read_bytes()
for pat in [rb"WIFI_RAM_CODE[^\x00]{0,40}", rb"soc1_0[^\x00]{0,40}", rb"mediatek,[^\x00]{0,40}", rb"CONNAC[^\x00]{0,20}", rb"mt6765[^\x00]{0,20}"]:
    hits = sorted(set(m.group(0).decode("ascii", "ignore") for m in re.finditer(pat, b)))
    if hits:
        print(pat.decode(), "->", hits[:8])
PY
echo "=== CHECK DT node for wifi ==="
ls -d /proc/device-tree/*wifi* /proc/device-tree/*consys* /proc/device-tree/soc/*wifi* /proc/device-tree/soc/*consys* 2>/dev/null
'''

print(phone_cmd.run(script, timeout=18.0))
