import phone_cmd

script = r'''
echo "=== 1. insmod bt_drv.ko ALONE ==="
sync
insmod /lib/modules/oppo/bt_drv.ko 2>&1
echo "BT_RC=$?"
sleep 2
ls -la /dev/stpbt /dev/vhci 2>&1
dmesg | grep -iE "stpbt|bt_drv|blue|wmt_func|mtk_wcn" | tail -n 20
echo "=== 2. RESTART bluebinder & CHECK bluetooth ==="
systemctl restart bluebinder.service 2>&1
sleep 4
systemctl --no-pager is-active bluebinder.service bluetooth.service
systemctl --no-pager status bluebinder.service bluetooth.service 2>&1 | head -n 30
bluetoothctl list 2>&1
bluetoothctl show 2>&1 | head -n 20
'''

print(phone_cmd.run(script, timeout=22.0))
