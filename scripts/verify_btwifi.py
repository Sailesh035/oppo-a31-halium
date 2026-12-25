import phone_cmd

script = r'''
echo "=== 1. KERNEL & LOADED MODULES ==="
uname -a
lsmod
echo "=== 2. CONSYS & BT DEVICE NODES ==="
ls -la /dev/wmt* /dev/stp* /dev/vhci 2>&1
echo "=== 3. CONSYS READY PROP & DMESG ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop vendor.connsys.driver.ready 2>&1
dmesg | grep -iE "wmt|stp|consys|wlan|wifi|bt_drv|vhci|bluetooth" | tail -n 30
echo "=== 4. WIFI (wlan0 + nmcli) ==="
ip link show wlan0 2>&1
nmcli radio 2>&1
nmcli device status 2>&1 | grep -E "DEVICE|wlan|wifi|ril"
echo "=== 5. BLUETOOTH (bluebinder + bluetoothd + hciconfig) ==="
systemctl --no-pager is-active oppo-conn-init.service bluebinder.service bluetooth.service phosh.service lxc@android.service
ls -la /sys/class/bluetooth/ 2>&1
bluetoothctl list 2>&1
echo "=== 6. CHECK GPU & SMOOTHNESS ==="
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq"
echo "idletime=$(cat /sys/kernel/debug/displowpower/idletime 2>&1)"
'''

print(phone_cmd.run(script, timeout=25.0))
