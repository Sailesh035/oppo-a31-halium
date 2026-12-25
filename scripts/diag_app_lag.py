import phone_cmd

script = r'''
echo "=== 1. TOP CPU & MEM RIGHT NOW ==="
ps -eo pid,pcpu,pmem,comm,args --sort=-pcpu | head -n 20

echo "=== 2. CPU FREQS & THERMALS ==="
for c in 0 4; do
    echo "cpu$c gov=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_governor 2>/dev/null) cur=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_cur_freq 2>/dev/null) max=$(cat /sys/devices/system/cpu/cpu$c/cpufreq/scaling_max_freq 2>/dev/null)"
done
for t in /sys/class/thermal/thermal_zone*; do
    echo "$(basename $t) $(cat $t/type 2>/dev/null): $(cat $t/temp 2>/dev/null)"
done | head -n 15

echo "=== 3. GPU FREQ & LOADING ==="
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq|clock freq|gpu_loading|g_limited"

echo "=== 4. CHECK WHAT RENDERER / EGL / GSK ENV PHOSH & APPS GET ==="
PHOSH_PID=$(pgrep -f '/usr/libexec/phosh$' | head -n 1)
PHOC_PID=$(pgrep -f '/usr/bin/phoc' | head -n 1)
echo "PHOSH_PID=$PHOSH_PID PHOC_PID=$PHOC_PID"
if [ -n "$PHOSH_PID" ]; then
    tr '\0' '\n' < /proc/$PHOSH_PID/environ | grep -E "GSK|GDK|EGL|WLR|LIBGL|MESA|WAYLAND|XDG|DRI|QT|WEBKIT|CLUTTER|PULSE|HYBRIS" | sort
fi
echo "--- libGL/libEGL mapped in phosh ---"
[ -n "$PHOSH_PID" ] && grep -iE "egl|gles|hybris|llvmpipe|swrast|mesa|pvr|IMG|dri" /proc/$PHOSH_PID/maps | awk '{print $6}' | sort -u | head -n 30

echo "=== 5. CHECK /etc/environment, /etc/profile.d, /usr/lib/environment.d ==="
cat /etc/environment 2>&1
grep -rn "GSK\|EGL\|WLR\|LIBGL\|MESA\|DRI\|HYBRIS" /etc/environment.d/ /usr/lib/environment.d/ /etc/profile.d/ 2>/dev/null | head -n 30

echo "=== 6. CHECK SLAB / SLUB_DEBUG!! ==="
cat /proc/cmdline | tr ' ' '\n' | grep -iE "slub|page_owner|debug|vmalloc|console"
cat /proc/meminfo | grep -E "MemTotal|MemFree|MemAvailable|Slab|SReclaimable|SUnreclaim|PageTables|Shmem|Tmp"
'''

print(phone_cmd.run(script, timeout=22.0))
