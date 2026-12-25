import phone_cmd

script = r'''
echo "=== CHECK /usr/lib/lxc-android/mount-android ==="
ls -la /usr/lib/lxc-android/mount-android
cat /usr/lib/lxc-android/mount-android
echo "=== CHECK /android ==="
ls -la /android
echo "=== JOURNALCTL android-mount.service ==="
journalctl --no-pager -u android-mount.service 2>&1 | tail -n 40
echo "=== MOUNT COUNT ==="
wc -l /proc/self/mountinfo
awk '{print $5}' /proc/self/mountinfo | sort | uniq -c | sort -rn | head -n 10
'''

print(phone_cmd.run(script, timeout=15.0))
