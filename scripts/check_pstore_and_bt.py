import phone_cmd

script = r'''
echo "=== 1. PSTORE CRASH LOG ==="
ls -la /sys/fs/pstore/ 2>&1
for f in /sys/fs/pstore/*; do
    [ -f "$f" ] && echo "--- $f ---" && tail -n 50 "$f"
done

echo "=== 2. CHECK /usr/bin/droid/bluebinder_post.sh ==="
cat -n /usr/bin/droid/bluebinder_post.sh 2>&1
ls -la /var/lib/bluetooth/ 2>&1

echo "=== 3. LOAD 3 VERIFIED MODULES (wmt_drv, bt_drv, wmt_chrdev_wifi) ==="
sync
lsmod
if ! lsmod | grep -q '^wmt_drv '; then
    insmod /lib/modules/oppo/wmt_drv.ko && echo "wmt_drv OK"
    sleep 1
fi
if ! lsmod | grep -q '^bt_drv '; then
    insmod /lib/modules/oppo/bt_drv.ko && echo "bt_drv OK"
    sleep 1
fi
if ! lsmod | grep -q '^wmt_chrdev_wifi '; then
    insmod /lib/modules/oppo/wmt_chrdev_wifi.ko && echo "wmt_chrdev_wifi OK"
    sleep 1
fi
ls -la /dev/wmt* /dev/stp* /dev/vhci 2>&1
'''

print(phone_cmd.run(script, timeout=22.0))
