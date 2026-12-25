import phone_cmd

script = r'''
echo "=== 1. CHECK GPUFREQ INTERFACE & SET 680 MHz ==="
ls -la /proc/gpufreq/ 2>&1
cat /proc/gpufreq/gpufreq_opp_freq 2>&1
echo 680000 > /proc/gpufreq/gpufreq_opp_freq 2>&1 || true
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq|clock freq|gpu_loading"

echo "=== 2. CHECK & STOP CPU HOGS (gnome-software, packagekit, gnome-initial-setup, tracker, evolution) ==="
systemctl stop packagekit.service 2>/dev/null || true
pkill -f 'gnome-software' 2>/dev/null || true
pkill -f 'gnome-initial-setup' 2>/dev/null || true
pkill -f 'packagekitd' 2>/dev/null || true
pkill -f 'evolution-alarm-notify' 2>/dev/null || true
sleep 2

echo "=== 3. CHECK IF WMT LOADER/LAUNCHER ARE BUSY-LOOPING ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/ps -A 2>&1 | grep -E "wmt|logd|composer|gralloc|camerahal" | head -n 15

echo "=== 4. CHECK PHOSH / PHOC CPU & LOAD NOW ==="
uptime
ps -eo pid,pcpu,pmem,comm --sort=-pcpu | head -n 15
echo "=== 5. CHECK /proc/gpufreq + RENDER FPS HINT ==="
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq|gpu_loading"
echo "=== 6. CHECK /usr/share/phosh/phoc.ini & animations ==="
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.interface enable-animations 2>&1'
'''

print(phone_cmd.run(script, timeout=20.0))
