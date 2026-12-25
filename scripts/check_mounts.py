import phone_cmd

script = r'''
echo "=== MOUNT COUNT ==="
wc -l /proc/self/mountinfo
echo "=== SAMPLE /mnt /android /apex /dev/socket MOUNTS ==="
grep -E " /mnt| /android| /apex| /dev/socket| /var/lib/lxc" /proc/self/mountinfo | head -n 40
echo "=== COUNT BY TARGET ==="
awk '{print $5}' /proc/self/mountinfo | sort | uniq -c | sort -rn | head -n 25
echo "=== LXC PROCESSES ==="
ps -ef | grep lxc-start | grep -v grep
echo "=== /tmp/lxc-android-debug.log TAIL ==="
ls -lh /tmp/lxc-android-debug.log
'''

print(phone_cmd.run(script, timeout=15.0))
