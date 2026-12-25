import phone_cmd

script = r'''
echo "=== 1. CHECK /lib/modules/oppo/ & /sys/fs/pstore/ ==="
ls -lh /lib/modules/oppo/ /sys/fs/pstore/ 2>&1
echo "=== 2. TRY insmod wmt_drv.ko ALONE ==="
sync
insmod /lib/modules/oppo/wmt_drv.ko 2>&1
echo "WMT_RC=$?"
sleep 2
lsmod
ls -la /dev/wmt* /dev/stp* 2>&1
dmesg | grep -iE "wmt|stp|consys|unknown symbol|disagrees|err|fail" | tail -n 35
'''

print(phone_cmd.run(script, timeout=18.0))
