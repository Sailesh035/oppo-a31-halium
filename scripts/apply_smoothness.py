import phone_cmd

script = r'''
echo "=== 1. DISABLE GNOME ANIMATIONS FOR SNAPPY PHOSH ==="
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set org.gnome.desktop.interface enable-animations false 2>&1'
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.interface enable-animations 2>&1'

echo "=== 2. SILENCE IMGSRV PER-FRAME LOGCAT SPAM ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/setprop log.tag.IMGSRV S 2>&1
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/setprop persist.log.tag.IMGSRV S 2>&1

echo "=== 3. CONFIRM GPU AT 680 MHz ==="
echo 680000 > /proc/gpufreq/gpufreq_opp_freq 2>/dev/null || true
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq|clock freq"

echo "=== 4. CHECK PHOC/PHOSH PRIORITY (nice -5) ==="
PHOC_PID=$(pgrep -f '/usr/bin/phoc' | head -n 1)
[ -n "$PHOC_PID" ] && renice -n -5 -p "$PHOC_PID" 2>&1
HWC_PID=$(pgrep -f 'composer@2.1-service' | head -n 1)
[ -n "$HWC_PID" ] && renice -n -5 -p "$HWC_PID" 2>&1

echo "=== 5. TEST IF IMGSRV SPAM STOPPED ==="
timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -c 2>&1
sleep 1
echo "IMGSRV lines in 1s: $(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -c IMGSRV)"
'''

print(phone_cmd.run(script, timeout=18.0))
