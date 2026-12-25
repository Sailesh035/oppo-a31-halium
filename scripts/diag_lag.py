import phone_cmd

script = r'''
echo "=== 1. LOAD, UPTIME, TOP CPU PROCESSES ==="
uptime
ps -eo pid,pcpu,pmem,comm,args --sort=-pcpu | head -n 25

echo "=== 2. CPU FREQS & GOVERNOR ==="
for c in 0 4; do
    if [ -d /sys/devices/system/cpu/cpu$c/cpufreq ]; then
        echo "cpu$c gov=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_governor 2>/dev/null) cur=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_cur_freq 2>/dev/null) min=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_min_freq 2>/dev/null) max=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_max_freq 2>/dev/null)"
    fi
done
echo "online=$(cat /sys/devices/system/cpu/online 2>/dev/null)"

echo "=== 3. MEM & OVERLAY USAGE ==="
free -h
df -h /overlay 2>&1

echo "=== 4. GPU / PVR FREQ ==="
cat /proc/gpufreq/gpufreq_opp_dump 2>/dev/null | head -n 10
cat /proc/gpufreq/gpufreq_var_dump 2>/dev/null | head -n 15

echo "=== 5. PHOC / HWCOMPOSER LOG ERRORS ==="
journalctl --no-pager -u phosh.service -n 30 2>&1
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "hwcomposer|HWC|ERR|drop|lag|timeout|fence|gralloc|PVR|IMGSRV|FPS" | tail -n 30

echo "=== 6. CHECK RESTARTING SERVICES ==="
systemctl --no-pager --failed
'''

print(phone_cmd.run(script, timeout=22.0))
