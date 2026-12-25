import phone_cmd

script = r'''
echo "=== MOUNTS ==="
wc -l /proc/self/mountinfo
echo "=== DEV NODES & FW ==="
ls -la /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /lib/firmware/rgx.fw 2>&1
echo "=== DMESG ==="
dmesg | grep -iE "DROIDIAN_OVERLAY|OPPO_A31|write.prot|pvr|rgx" | head -n 20
echo "=== SYSTEMD ==="
systemctl --no-pager is-active lxc@android.service android-service@hwcomposer.service phosh.service
PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== ANDROID PID=$PID ==="
if [ -n "$PID" ]; then
    echo "=== GETPROP ==="
    for prop in init.svc.servicemanager init.svc.hwservicemanager init.svc.vndservicemanager init.svc.vendor.gralloc-2-0 init.svc.vendor.hwcomposer-2-1 init.svc.vendor.configstore-hal; do
        echo "$prop = $(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$prop" 2>&1)"
    done
    echo "=== LOGCAT hwservicemanager / ServiceManagement / HwBinder / dlopen / passthrough ==="
    timeout 4 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "hwservicemanager|ServiceManagement|HidlServiceManagement|passthrough|CANNOT LINK|dlopen|composer-impl|gralloc.mt6765|hwcomposer.mt6765|libselinux|selinux|avc|manifest|vintf" | head -n 60
fi
'''

print(phone_cmd.run(script, timeout=18.0))
