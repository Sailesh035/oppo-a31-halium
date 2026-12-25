import phone_cmd

script = r'''
echo "=== /tmp/lxc-android-debug.log TAIL ==="
tail -n 60 /tmp/lxc-android-debug.log
echo "=== /usr/lib/lxc-android/mount-android ==="
cat /usr/lib/lxc-android/mount-android
echo "=== lxc@android.service ==="
systemctl cat lxc@android.service 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
