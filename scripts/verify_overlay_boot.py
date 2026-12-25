import phone_cmd

script = r'''
echo "=== 1. ROOT & OVERLAY & MOUNTS ==="
grep -E " / |overlay" /proc/self/mountinfo
echo "mountinfo lines: $(wc -l < /proc/self/mountinfo)"
awk '{print $5}' /proc/self/mountinfo | sort | uniq -c | sort -rn | head -n 10
dmesg | grep -E "DROIDIAN_OVERLAY|OPPO_A31|write protection" | head -n 15

echo "=== 2. DEV NODES & FIRMWARE ==="
ls -la /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /lib/firmware/rgx.fw 2>&1
ls -la /android/system/lib64/libc.so 2>&1

echo "=== 3. SYSTEMD & PROCESSES ==="
systemctl --no-pager is-active lxc@android.service android-service@hwcomposer.service phosh.service
ps -ef | grep -E "lxc-start|/init$|servicemanager|hwservicemanager|vndservice|allocator|gralloc|composer|configstore|phoc|phosh" | grep -v grep | head -n 30

PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== 4. ANDROID PID=$PID GETPROP ==="
if [ -n "$PID" ]; then
    for prop in init.svc.servicemanager init.svc.hwservicemanager init.svc.vndservicemanager init.svc.vendor.gralloc-2-0 init.svc.vendor.hwcomposer-2-1 init.svc.vendor.configstore-hal init.svc.hidl_memory; do
        v=$(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$prop" 2>&1)
        echo "$prop = $v"
    done
    echo "=== 5. LOGCAT (last 60 relevant) ==="
    timeout 4 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "allocator|gralloc|composer|hwservicemanager|configstore|ISurfaceFlingerConfigs|pvrsrv|rgx|CANNOT LINK|dlopen|VINTF|manifest|fatal|abort|registerAsService" | tail -n 60
fi

echo "=== 6. PHOSH JOURNAL ==="
journalctl --no-pager -u phosh.service -n 25 2>&1
'''

print(phone_cmd.run(script, timeout=20.0))
