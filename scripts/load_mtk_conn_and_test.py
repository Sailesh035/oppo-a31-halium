import phone_cmd

script = r'''
echo "=== 1. BT / WLAN KERNEL CONFIG ==="
zcat /proc/config.gz 2>/dev/null | grep -E "CONFIG_BT|CONFIG_CFG80211|CONFIG_WLAN|CONFIG_MTK_COMBO" | head -n 30
echo "=== 2. MODULE VERMAGIC vs UNAME ==="
uname -r
strings /vendor/lib/modules/wmt_drv.ko | grep "^vermagic=" | head -n 2
echo "=== 3. TRY INSMOD wmt_drv + wmt_chrdev_wifi + wlan_drv_gen4m + bt_drv ==="
for m in wmt_drv.ko wmt_chrdev_wifi.ko wlan_drv_gen4m.ko bt_drv.ko; do
    echo "--- insmod $m ---"
    insmod "/vendor/lib/modules/$m" 2>&1
    echo "RC=$?"
done
sleep 2
ls -la /dev/wmt* /dev/stp* 2>&1
dmesg | grep -iE "wmt|stp|wlan|bt_drv|vermagic|disagrees|unknown symbol" | tail -n 30
echo "=== 4. CHECK WIFI PROPERTY & INTERFACE ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop vendor.connsys.driver.ready 2>&1
if [ -e /dev/wmtWifi ]; then
    echo "1" > /dev/wmtWifi 2>&1
    sleep 2
fi
ip link show wlan0 2>&1
nmcli device status 2>&1 | grep -E "DEVICE|wlan|wifi|ril"
echo "=== 5. TEST SPEAKER SOUND VIA PULSEAUDIO ==="
su -s /bin/sh droidian -c 'XDG_RUNTIME_DIR=/run/user/32011 pactl set-sink-mute sink.primary_output 0; XDG_RUNTIME_DIR=/run/user/32011 pactl set-sink-volume sink.primary_output 60%; XDG_RUNTIME_DIR=/run/user/32011 pactl list short sinks'
echo "=== 6. CHECK /etc/ofono/binder.conf ==="
cat /etc/ofono/binder.conf
'''

print(phone_cmd.run(script, timeout=25.0))
