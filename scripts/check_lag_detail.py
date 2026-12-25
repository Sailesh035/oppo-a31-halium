import phone_cmd

script = r'''
echo "=== 1. CHECK D-STATE THREADS ==="
ps -eo stat,pid,comm | awk '$1 ~ /D/' | head -n 30
echo "count D: $(ps -eo stat | grep -c D)"

echo "=== 2. CHECK CPU USAGE (1s sample) ==="
cat /proc/stat | head -n 1; sleep 1; cat /proc/stat | head -n 1

echo "=== 3. CHECK PVR / IMGSRV / HWC ==="
ls /sys/class/misc/ /sys/kernel/debug/pvr/ 2>&1 | head -n 20
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq|gpu_loading"

echo "=== 4. CHECK PHOC / HWCOMPOSER FPS / PROPS ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop debug.hwc.force_gpu_compose 2>&1
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop ro.sf.lcd_density 2>&1
echo "=== 5. DISABLE ANIMATIONS TEST? (keep note: reversible) ==="
echo "current enable-animations=$(su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.interface enable-animations 2>&1')"
echo "=== 6. CHECK /sys/module/pvrsrvkm/parameters/ ==="
head -n 1 /sys/module/pvrsrvkm/parameters/* 2>/dev/null | head -n 20
'''

print(phone_cmd.run(script, timeout=15.0))
