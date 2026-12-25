import phone_cmd

script = r'''
echo "=== 1. CHECK /usr/bin/droid/bluebinder_post.sh ==="
cat /usr/bin/droid/bluebinder_post.sh 2>&1
echo "=== 2. FIX bluebinder_post.sh (== -> = and fallback board-address) & RESTART ==="
sed -i 's/ == / = /g' /usr/bin/droid/bluebinder_post.sh
echo "=== 3. TEST insmod wlan_drv_gen4m.ko ==="
sync
insmod /lib/modules/oppo/wlan_drv_gen4m.ko 2>&1
echo "WLAN_RC=$?"
sleep 2
echo 1 > /dev/wmtWifi 2>&1
sleep 3
ip link show wlan0 2>&1
nmcli radio 2>&1
nmcli device status 2>&1 | grep -E "DEVICE|wlan|wifi"
dmesg | grep -iE "wlan|wmtWifi|MT6765|gen4m|fw_dl|wifi|err|fail" | tail -n 25
'''

print(phone_cmd.run(script, timeout=25.0))
