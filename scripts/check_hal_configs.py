import phone_cmd

script = r'''
echo "=== CHECK OVERLAY SUPPORT ==="
grep -E "overlay|tmpfs" /proc/filesystems
echo "=== CHECK /etc/systemd/system/lxc@android.service ==="
ls -la /lib/udev/rules.d/65-android.rules /lib/udev/rules.d/99-android.rules
cat /lib/udev/rules.d/65-android.rules
echo "---"
cat /lib/udev/rules.d/99-android.rules
echo "=== CHECK /var/lib/lxc/android/rootfs/system/etc/init/hw ==="
ls -la /var/lib/lxc/android/rootfs/system/build.prop /var/lib/lxc/android/rootfs/system/lib64/libc.so /android/system/lib64/libc.so 2>&1
echo "=== CHECK /android/vendor/etc/init/ ==="
ls /android/vendor/etc/init/ | grep -iE "gralloc|hwcomposer|allocator|composer|configstore"
echo "=== CHECK gralloc + hwcomposer .rc ==="
for f in /android/vendor/etc/init/*gralloc*.rc /android/vendor/etc/init/*composer*.rc; do
    [ -f "$f" ] && echo "--- $f ---" && cat "$f"
done
'''

print(phone_cmd.run(script, timeout=18.0))
