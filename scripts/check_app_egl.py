import phone_cmd

script = r'''
echo "=== 1. CHECK /proc/<app>/maps FOR EGL/GLES/HYBRIS/SWRAST ==="
for app in gnome-usage droidian-camera kgx gnome-control-center; do
    p=$(pgrep -f "/usr/bin/$app" | head -n 1)
    if [ -n "$p" ]; then
        echo "--- $app (pid=$p) ---"
        grep -iE "egl|gles|hybris|mesa|gallium|llvm|swrast|pvr|IMG|cairo|vulkan" /proc/$p/maps | awk '{print $6}' | sort -u | head -n 30
    fi
done

echo "=== 2. CHECK /etc/profile.d/zz-* ==="
head -n 50 /etc/profile.d/zz-droidian.sh /etc/profile.d/zz-gnome-vars.sh 2>&1

echo "=== 3. CHECK libEGL.so & libGLESv2.so & ld.so.conf ==="
ls -la /usr/lib/aarch64-linux-gnu/libEGL* /usr/lib/aarch64-linux-gnu/libGLES* /usr/lib/aarch64-linux-gnu/libhybris* 2>&1 | head -n 25
cat /etc/ld.so.conf.d/* 2>&1 | grep -iE "hybris|droid|egl|gl"
echo "=== 4. CHECK /etc/ld.so.cache FOR libEGL ==="
ldconfig -p | grep -iE "libEGL|libGLESv2" | head -n 15

echo "=== 5. CHECK /proc/cmdline FULL & PAGE_OWNER ==="
ls -la /sys/kernel/debug/page_owner 2>&1
cat /proc/self/stat >/dev/null
'''

print(phone_cmd.run(script, timeout=18.0))
