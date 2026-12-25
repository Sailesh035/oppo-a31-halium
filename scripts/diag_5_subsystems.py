import phone_cmd

script = r'''
echo "=== 1. WIFI / WMT / CONSYS ==="
ls -la /dev/wmt* /dev/stp* /dev/conn* /dev/fm* /dev/gps* 2>&1
dmesg | grep -iE "wmt|stp|consys|wifi|wlan|mtk_wcn|btmtk" | tail -n 35
find /lib/modules /vendor/lib/modules -name "*.ko" 2>/dev/null | head -n 40
PID=$(pgrep -f '^/init$' | head -n 1)
echo "--- logcat wmt/wifi/bt ---"
timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "wmt|wlan|wifi|bt|bluetooth|stp|consys" | tail -n 35

echo "=== 2. BLUETOOTH / VHCI ==="
zcat /proc/config.gz 2>/dev/null | grep -E "CONFIG_BT_HCIVHCI|CONFIG_BT=|CONFIG_BT_BREDR|CONFIG_CFG80211|CONFIG_MTK_COMBO|CONFIG_WLAN" | head -n 25
journalctl --no-pager -u bluebinder.service -n 20 2>&1

echo "=== 3. CELLULAR / OFONO / MMCLI ==="
mmcli -L 2>&1
mmcli -m 0 2>&1 | head -n 35
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.SimManager.GetProperties 2>&1 | head -n 25

echo "=== 4. AUDIO (PULSEAUDIO / DROID) ==="
ls -la /run/user/32011/pulse/ 2>&1
su -s /bin/sh droidian -c 'XDG_RUNTIME_DIR=/run/user/32011 pactl info 2>&1; echo "--- SINKS ---"; XDG_RUNTIME_DIR=/run/user/32011 pactl list short sinks 2>&1; echo "--- CARDS ---"; XDG_RUNTIME_DIR=/run/user/32011 pactl list short cards 2>&1'
ls /usr/lib/pulse-*/modules/ 2>/dev/null | grep -iE "droid|hybris"
journalctl --no-pager --user -M droidian@ -u pulseaudio.service -n 25 2>&1
'''

print(phone_cmd.run(script, timeout=22.0))
