import phone_cmd

script = r'''
echo "=== CHECK /system MOUNT ==="
ls -la /system /android/system /android/system/etc/init 2>&1 | head -n 20
grep -E "system|vendor|odm|cache" /proc/self/mountinfo
echo "=== CHECK 70-droidian.rules ==="
grep -E "binder|ashmem|ion|pvr|dri|fb0|mtk" /etc/udev/rules.d/70-droidian.rules /lib/udev/rules.d/65-android.rules /lib/udev/rules.d/99-android.rules 2>&1
echo "=== CHECK /usr/lib/halium-wrappers/android-service.sh ==="
cat /usr/lib/halium-wrappers/android-service.sh 2>&1
echo "=== CHECK /etc/systemd/system/lxc@android.service ==="
cat /etc/systemd/system/lxc@android.service
echo "=== CHECK /usr/lib/lxc-android/lxc-android-notify ==="
cat /usr/lib/lxc-android/lxc-android-notify 2>&1
echo "=== CHECK /var/lib/lxc/android/rootfs/ueventd.rc ==="
grep -E "binder|ashmem|ion|pvr|fb|mtk|dri" /var/lib/lxc/android/rootfs/ueventd.rc 2>&1
'''

print(phone_cmd.run(script, timeout=18.0))
