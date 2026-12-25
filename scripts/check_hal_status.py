import phone_cmd

script = r'''
echo "=== PS HAL/LXC ==="
ps -ef | grep -E "lxc-start|/init$|servicemanager|hwservicemanager|vndservice|allocator|gralloc|composer|configstore|surfaceflinger|phoc|phosh" | grep -v grep

PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== ANDROID PID: $PID ==="

if [ -n "$PID" ]; then
    echo "=== GETPROP ==="
    for prop in init.svc.servicemanager init.svc.hwservicemanager init.svc.vndservicemanager init.svc.vendor.gralloc-2-0 init.svc.vendor.hwcomposer-2-1 init.svc.vendor.configstore-hal init.svc.hidl_memory; do
        v=$(timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$prop" 2>&1)
        echo "$prop = $v"
    done

    echo "=== LOGCAT (last 80 matching) ==="
    timeout 5 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "allocator|gralloc|composer|hwservicemanager|configstore|ISurfaceFlingerConfigs|pvrsrv|rgx|CANNOT LINK|dlopen|VINTF|manifest|binder|fatal|abort" | tail -n 80
fi

echo "=== DMESG (pvr/rgx/binder) ==="
dmesg | grep -iE "pvr|rgx|binder" | tail -n 40
'''

print(phone_cmd.run(script, timeout=15.0))

