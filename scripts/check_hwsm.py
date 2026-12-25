import phone_cmd

script = r'''
PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== ANDROID PID: $PID ==="
echo "=== BINDER NODES ==="
ls -la /dev/*binder* /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* 2>&1
echo "=== CONTAINER BINDER NODES ==="
timeout 2 nsenter -t "$PID" -m -p -i -- ls -la /dev/*binder* /dev/ashmem /dev/ion 2>&1
echo "=== LOGCAT hwservicemanager / ServiceManagement / HwBinder / avc ==="
timeout 4 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "hwservicemanager|ServiceManagement|HwBinder|libhwbinder|selinux|avc|manifest|vintf|hwbinder|add\(" | head -n 80
echo "=== LOGCAT gralloc / composer ==="
timeout 4 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "gralloc|composer|allocator|pvr|rgx" | tail -n 40
echo "=== /proc/cmdline selinux ==="
cat /proc/cmdline
echo "=== /sys/fs/selinux/enforce ==="
cat /sys/fs/selinux/enforce 2>&1
echo "=== PHOSH STATUS ==="
ps -ef | grep -E "phoc|phosh|wayland|wlr" | grep -v grep
'''

print(phone_cmd.run(script, timeout=18.0))
