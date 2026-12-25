import phone_cmd

script = r'''
echo "=== 1. EGL VENDOR PRIORITY (/usr/share/glvnd/egl_vendor.d) ==="
ls -la /usr/share/glvnd/egl_vendor.d/ 2>&1
head -n 20 /usr/share/glvnd/egl_vendor.d/* 2>&1

echo "=== 2. CHECK IF slub_debug=OFZPU IS ACTIVE IN KERNEL!! ==="
zcat /proc/config.gz 2>/dev/null | grep -E "CONFIG_SLUB_DEBUG|CONFIG_PAGE_OWNER|CONFIG_DEBUG_PREEMPT|CONFIG_LOCKDEP|CONFIG_PROVE_LOCKING|CONFIG_DEBUG_SPINLOCK|CONFIG_DEBUG_MUTEXES|CONFIG_SLUB_STATS"
for f in sanity_checks red_zone poison store_user; do
    echo -n "kmalloc-64 $f = "
    cat /sys/kernel/slab/kmalloc-64/$f 2>&1
done

echo "=== 3. CHECK /etc/profile.d/zz-gnome-vars.sh + WHICH GSK_RENDERER ==="
cat /usr/lib/aarch64-linux-gnu/libEGL_libhybris.so.0 >/dev/null && echo "hybris ok"
echo "=== 4. CHECK POWER/SCHED & BIG/LITTLE CORES ==="
cat /sys/devices/system/cpu/cpu*/cpufreq/scaling_cur_freq 2>/dev/null
echo "=== 5. CHECK IF MEOW/GIFT OR libEGL_libhybris IS SLOWING APPS ==="
PID=$(pgrep -f '/usr/bin/phoc' | head -n 1)
timeout 2 nsenter -t "$(pgrep -f '^/init$' | head -n 1)" -m -p -i -- /system/bin/getprop ro.vendor.mtk_meow_support 2>&1
ls -la /android/vendor/lib64/egl/
'''

print(phone_cmd.run(script, timeout=18.0))
