import phone_cmd

script = r'''
echo "=== 1. RAISE MTK DISPLOWPOWER IDLETIME 50ms -> 2000ms ==="
echo 2000 > /sys/kernel/debug/displowpower/idletime 2>&1
echo "idletime=$(cat /sys/kernel/debug/displowpower/idletime 2>&1)"

echo "=== 2. CHECK /sys/kernel/debug/displowpower/ ==="
ls /sys/kernel/debug/displowpower/ 2>&1

echo "=== 3. CHECK /etc/profile.d/zz-gnome-vars.sh + TRY GSK_RENDERER=cairo ON A REAL APP ==="
cat /etc/profile.d/zz-gnome-vars.sh
sed -i 's/^export GSK_RENDERER=gl$/export GSK_RENDERER=cairo/' /etc/profile.d/zz-gnome-vars.sh

echo "=== 4. CHECK CPU/GPU RIGHT NOW ==="
grep -E "g_cur_opp_freq|real freq|gpu_loading" /proc/gpufreq/gpufreq_var_dump

echo "=== 5. LAUNCH FRESH SETTINGS APP WITH GSK_RENDERER=cairo ==="
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/run/user/32011
export WAYLAND_DISPLAY=wayland-0
export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus
export GSK_RENDERER=cairo
export GDK_BACKEND=wayland
setsid /usr/bin/gnome-control-center </dev/null >/tmp/gcc-cairo.log 2>&1 &
'
sleep 3
ps -ef | grep gnome-control-center | grep -v grep | head -n 5
echo "--- /tmp/gcc-cairo.log ---"
cat /tmp/gcc-cairo.log 2>&1 | head -n 20
'''

print(phone_cmd.run(script, timeout=18.0))
