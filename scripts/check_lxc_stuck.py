import phone_cmd

script = r'''
echo "=== PS ==="
ps -ef | grep -E "lxc-start|/init|servicemanager|hwservicemanager|gralloc|composer|allocator|configstore" | grep -v grep | head -n 40
echo "=== LXC DEBUG LOG SIZE + TAIL ==="
ls -lh /tmp/lxc-android-debug.log
tail -n 60 /tmp/lxc-android-debug.log
echo "=== /proc/113508 ==="
cat /proc/113508/cmdline 2>&1 | tr '\0' ' '; echo
cat /proc/113508/stack 2>&1 | head -n 20
echo "=== CONFIG ==="
cat /var/lib/lxc/android/config
echo "=== PRE-START ==="
cat /var/lib/lxc/android/pre-start.sh
'''

print(phone_cmd.run(script, timeout=15.0))
