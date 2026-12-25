#!/usr/bin/env python3
import phone_cmd

cmd = r"""
echo "=== 1. STOP DUPLICATE LXC/PHOSH ==="
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
pkill -9 -f 'lxc-start -d -n android' 2>/dev/null || true
pkill -9 -f 'lxc-android-notify' 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 2

echo "=== 2. CLEAN PROPS + LINK FIRMWARE + DEV PERMS ==="
rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
mkdir -p /dev/__properties__ /dev/socket /lib/firmware
chmod 755 /dev/__properties__
chmod 777 /dev/socket
ln -sf /android/vendor/firmware/* /lib/firmware/ 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
mountpoint -q /android/system || (mkdir -p /android/system && mount --bind /var/lib/lxc/android/rootfs/system /android/system)
ls -la /lib/firmware/rgx.fw

echo "=== 3. START LXC@ANDROID ONCE (DIRECTLY, NO SYSTEMD RACE) ==="
systemctl reset-failed
lxc-start -d -n android
sleep 6

PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== LXC INIT PID=$PID ==="
ps -ef | grep -E 'servicemanager|hwservice|composer|gralloc|allocator|surfaceflinger|wmt|ccci' | grep -v grep | head -n 25

echo "=== 4. CHECK PROPS & PVR DMESG ==="
echo "hwsm=$(getprop init.svc.hwservicemanager) gralloc=$(getprop init.svc.vendor.gralloc-2-0) hwc=$(getprop init.svc.vendor.hwcomposer-2-1)"
dmesg | grep -iE 'pvr|rgx' | tail -n 15

echo "=== 5. LOGCAT ALLOCATOR / HWC / HWSM ==="
if [ -n "$PID" ]; then
  timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE 'allocator|gralloc|composer|hwc|hwservicemanager|manifest|vintf|pvr|rgx|CANNOT LINK|dlopen|ISurfaceFlinger' | tail -n 35
fi
"""
print(phone_cmd.run(cmd, timeout=25.0))
