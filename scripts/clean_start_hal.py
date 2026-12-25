#!/usr/bin/env python3
import phone_cmd

cmd = r"""
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 1
rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
mkdir -p /dev/__properties__ /dev/socket
chmod 755 /dev/__properties__
chmod 777 /dev/socket
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true
mountpoint -q /android/system || (mkdir -p /android/system && mount --bind /var/lib/lxc/android/rootfs/system /android/system)
systemctl reset-failed
echo ---STARTING_LXC---
systemctl start lxc@android.service 2>&1
sleep 5
echo ---LXC_INFO---
lxc-info -n android 2>&1
echo ---RUNNING_HAL---
ps -ef | grep -E 'servicemanager|hwservice|composer|gralloc|allocator|audio|wifi|bluetooth|ril|phoc|phosh' | head -n 30
echo ---PROPS---
getprop init.svc.vendor.gralloc-2-0
getprop init.svc.vendor.hwcomposer-2-1
getprop init.svc.hwservicemanager
getprop sys.boot_completed
"""
print(phone_cmd.run(cmd, timeout=18.0))
