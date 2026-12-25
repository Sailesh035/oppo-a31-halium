import phone_cmd

script = r'''
echo "=== TAIL mount-android.sh ==="
tail -n 120 /usr/sbin/mount-android.sh
echo "=== CHECK /vendor /odm /cache /android ==="
ls -ld /vendor /odm /cache /system /android /android/* /var/lib/lxc/android/rootfs /var/lib/lxc/android/rootfs/vendor 2>&1
echo "=== CHECK /lib/firmware/rgx* ==="
ls -la /lib/firmware/rgx* 2>&1
echo "=== CHECK /android/vendor/firmware/rgx* ==="
ls -la /android/vendor/firmware/rgx* 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
