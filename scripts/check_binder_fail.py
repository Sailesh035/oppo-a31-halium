import phone_cmd

script = r'''
echo "=== 1. DMESG BINDER (first 30 + last 30) ==="
dmesg | grep -i binder | head -n 30
echo "---"
dmesg | grep -i binder | tail -n 30

echo "=== 2. CHECK /proc/cmdline + BINDER KERNEL ==="
ls -la /sys/kernel/debug/binder/ 2>&1
cat /sys/kernel/debug/binder/stats 2>&1 | head -n 25
cat /sys/kernel/debug/binder/failed_transaction_log 2>&1 | tail -n 25
echo "=== 3. CHECK /system/bin/hwservicemanager ==="
ls -la /var/lib/lxc/android/rootfs/system/bin/hwservicemanager
cat /sys/module/binder/parameters/* 2>&1
echo "=== 4. CHECK lxc@android / hwcomposer / phosh ==="
ps -ef | grep -E "hwservicemanager|servicemanager|lxc-start|/init$" | grep -v grep
echo "=== 5. TEST BINDER TRANSACTIONS ==="
cat /sys/kernel/debug/binder/transactions 2>&1 | head -n 30
echo "=== 6. CHECK /var/lib/lxc/android/rootfs/system/etc/vintf/ ==="
ls -la /var/lib/lxc/android/rootfs/system/etc/vintf/ /android/vendor/etc/vintf/ 2>&1
'''

print(phone_cmd.run(script, timeout=18.0))
