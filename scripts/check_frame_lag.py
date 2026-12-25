import phone_cmd

script = r'''
echo "=== 1. CHECK pvr_counting_fence WARNING COUNT ==="
dmesg | grep -c "pvr_counting_fence_timeline_force_complete"

echo "=== 2. CHECK /usr/bin/phoc VSYNC / HWC DEBUG & ENV ==="
cat /proc/$(pgrep -f '/usr/bin/phoc' | head -n 1)/cmdline 2>/dev/null | tr '\0' ' '; echo
strings /usr/bin/phoc 2>/dev/null | grep -E "^WLR_HWC|^WLR_" | sort -u | head -n 20

echo "=== 3. CHECK ACTUAL /android/vendor/lib64/egl & gralloc PROPS ==="
PID=$(pgrep -f '^/init$' | head -n 1)
for p in ro.hardware.egl ro.hardware.gralloc ro.hardware.hwcomposer debug.hwc.nodirtyregion debug.hwc.winupdate debug.sf.latch_unsignaled ro.sf.lcd_density debug.egl.swapinterval; do
    echo "$p = $(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$p" 2>&1)"
done

echo "=== 4. CHECK HWC/MTK DEBUG PROPERTIES & GPUFREQ LOADING ==="
cat /proc/gpufreq/gpufreq_var_dump | grep -E "g_cur_opp_freq|real freq|clock freq|gpu_loading"
cat /sys/kernel/debug/displowpower/idletime 2>&1

echo "=== 5. TEST KILLING BG HOGS + CHECK IF camerahalserver CALMS DOWN ==="
systemctl stop packagekit.service 2>/dev/null || true
pkill -f 'gnome-initial-setup' 2>/dev/null || true
pkill -f 'gnome-software' 2>/dev/null || true
pkill -f 'packagekitd' 2>/dev/null || true
sleep 1
ps -eo pid,pcpu,pmem,comm --sort=-pcpu | head -n 12

echo "=== 6. CHECK /etc/xdg/autostart/ ==="
ls /etc/xdg/autostart/ | grep -iE "software|initial|tracker|evolution|tour"
'''

print(phone_cmd.run(script, timeout=18.0))
