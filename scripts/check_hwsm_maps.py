import phone_cmd

script = r'''
HWSM=$(pgrep -f '/system/bin/hwservicemanager' | head -n 1)
echo "=== HWSM PID=$HWSM ==="
if [ -n "$HWSM" ]; then
    grep -E "libhwbinder|libhidltransport|libselinux" /proc/$HWSM/maps
fi
echo "=== FAILED TXN LOG (last 15) ==="
tail -n 15 /sys/kernel/debug/binder/failed_transaction_log
echo "=== CHECK BINDER NODES FOR HWSM ($HWSM) ==="
grep -A 5 "proc $HWSM" /sys/kernel/debug/binder/transactions 2>&1 | head -n 20
echo "=== CHECK /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so MOUNT ==="
grep -E "libhwbinder|libhidltransport" /proc/self/mountinfo
echo "=== CHECK /proc/self/mountinfo FOR hwservicemanager ==="
grep -E "libhwbinder|libhidltransport" /proc/$HWSM/mountinfo 2>&1
echo "=== CHECK IF libhwbinder.so IS 32-BIT OR 64-BIT OR vndk ==="
find /var/lib/lxc/android/rootfs/system /android/vendor -name "libhwbinder.so" 2>/dev/null
'''

print(phone_cmd.run(script, timeout=15.0))
