import phone_cmd

script = r'''
echo "=== UPTIME & MOUNTS ==="
uptime
wc -l /proc/self/mountinfo
awk '{print $5}' /proc/self/mountinfo | sort | uniq -c | sort -rn | head -n 10

echo "=== PS HAL/LXC/PHOSH ==="
ps -ef | grep -E "lxc-start|/init$|servicemanager|hwservicemanager|vndservice|allocator|gralloc|composer|configstore|surfaceflinger|phoc|phosh" | grep -v grep

PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== ANDROID PID: $PID ==="

if [ -n "$PID" ]; then
    echo "=== GETPROP ==="
    for prop in init.svc.servicemanager init.svc.hwservicemanager init.svc.vndservicemanager init.svc.vendor.gralloc-2-0 init.svc.vendor.hwcomposer-2-1 init.svc.vendor.configstore-hal init.svc.hidl_memory; do
        v=$(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$prop" 2>&1)
        echo "$prop = $v"
    done

    echo "=== LOGCAT (last 60 matching) ==="
    timeout 4 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "allocator|gralloc|composer|hwservicemanager|configstore|ISurfaceFlingerConfigs|pvrsrv|rgx|CANNOT LINK|dlopen|VINTF|manifest|fatal|abort" | tail -n 60
fi

echo "=== DMESG (pvr/rgx) ==="
dmesg | grep -iE "pvr|rgx|firmware" | tail -n 30

echo "=== SYSTEMD STATUS ==="
systemctl --no-pager is-active lxc@android.service android-service@hwcomposer.service phosh.service
systemctl --no-pager --failed
'''

print(phone_cmd.run(script, timeout=18.0))
