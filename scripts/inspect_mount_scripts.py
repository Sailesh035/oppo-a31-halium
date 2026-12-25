import phone_cmd

script = r'''
echo "=== /usr/sbin/mount-android.sh ==="
cat /usr/sbin/mount-android.sh
echo "=== android-mount.service ==="
systemctl --no-pager cat android-mount.service 2>&1
echo "=== /etc/systemd/system/lxc@android.service ==="
cat /etc/systemd/system/lxc@android.service
echo "=== LXC LOG ERRORS ==="
grep -iE "error|warn|fail" /tmp/lxc-android-debug.log | tail -n 40
echo "=== /usr/local/sbin/oppo-entry.sh ==="
cat /usr/local/sbin/oppo-entry.sh 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
