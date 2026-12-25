import phone_cmd

script = r'''
echo "=== 1. CHECK DMESG FOR PVR / DISP / FENCE / HWC WARNINGS ==="
dmesg | grep -iE "pvr|fence|timeout|drop|disp|ovl|cmdq|mmu|fault|throttle|thermal" | tail -n 30

echo "=== 2. CHECK LOGCAT (HWC / GRALLOC / MEOW / EGL / PVR) ==="
PID=$(pgrep -f '^/init$' | head -n 1)
timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "hwcomposer|HWC|gralloc|MEOW|libEGL|EGL|PVR|fence|drop|timeout|slow|warn|err" | tail -n 35

echo "=== 3. CHECK HYBRIS & MESA & GTK4 PACKAGES ==="
ls -la /usr/lib/aarch64-linux-gnu/libhybris/ 2>&1
env | grep -i hybris
echo "--- check gtk4 / phoc / wlroots versions ---"
dpkg -l libgtk-4-1 phoc phosh libhybris 2>&1 | grep "^ii"

echo "=== 4. CHECK ACTUAL CPU USAGE OF REAL SYSTEM (kill gnome-usage? no, just check 2s) ==="
ps -eo pid,pcpu,pmem,comm --sort=-pcpu | head -n 12
echo "--- check /proc/gpufreq/gpufreq_var_dump ---"
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq|clock freq|gpu_loading"

echo "=== 5. CHECK IF `test_egl` OR `eglinfo` EXISTS ==="
which eglinfo glxinfo test_egl_configs weston-simple-egl gtk4-demo 2>&1
'''

print(phone_cmd.run(script, timeout=18.0))
