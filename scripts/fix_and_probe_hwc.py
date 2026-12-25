#!/usr/bin/env python3
import phone_cmd

cmd = r"""
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 1
rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
# Also ensure pre-start.sh wipes stale properties & sockets on every Halium 9 start
if ! grep -q '__properties__/\*' /var/lib/lxc/android/pre-start.sh; then
  sed -i '/# Halium 9/a \    rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true' /var/lib/lxc/android/pre-start.sh
fi
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
systemctl start lxc@android.service 2>&1
sleep 4
PID=$(lxc-info -n android -pH)
echo "=== LXC PID=$PID ==="
ps -ef | grep -E "servicemanager|hwservice|composer|gralloc|allocator|init" | head -n 20
echo "=== DIRS INSIDE CONTAINER ==="
ls -la /proc/$PID/root/dev/dri/ /proc/$PID/root/dev/mtk_disp_mgr /proc/$PID/root/dev/pvr_sync /proc/$PID/root/dev/ion /proc/$PID/root/dev/null 2>&1
echo "=== LOGCAT ==="
timeout 2 nsenter -t $PID -m -p -i -- /system/bin/logcat -d -t 80 2>&1 | grep -iE 'composer|gralloc|allocator|hwc|pvr|FATAL|CANNOT LINK|dlopen|error|failed|denied' | tail -n 30
echo "=== TRY ALLOCATOR ==="
timeout 2 nsenter -t $PID -m -p -i -- /vendor/bin/hw/android.hardware.graphics.allocator@2.0-service 2>&1 | head -n 20
echo "=== TRY COMPOSER ==="
timeout 2 nsenter -t $PID -m -p -i -- /vendor/bin/hw/android.hardware.graphics.composer@2.1-service 2>&1 | head -n 20
"""
print(phone_cmd.run(cmd, timeout=20.0))
