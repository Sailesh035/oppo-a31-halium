import phone_cmd

script = r'''
echo "=== 1. CHECK BLUETOOTH STATUS NOW ==="
systemctl --no-pager is-active bluebinder.service bluetooth.service
bluetoothctl list 2>&1
bluetoothctl show 2>&1 | head -n 15
journalctl --no-pager -u bluebinder.service -n 10 2>&1

echo "=== 2. insmod wmt_chrdev_wifi.ko ALONE ==="
sync
insmod /lib/modules/oppo/wmt_chrdev_wifi.ko 2>&1
echo "WMTWIFI_RC=$?"
sleep 1
ls -la /dev/wmtWifi 2>&1
lsmod
dmesg | grep -iE "wmtWifi|wmt_chrdev|bt|stp" | tail -n 15
'''

print(phone_cmd.run(script, timeout=18.0))
