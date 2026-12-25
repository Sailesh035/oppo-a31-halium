import phone_cmd

script = r'''
echo "=== UPTIME ==="
uptime
echo "=== CHECK libhwbinder MOUNT ==="
grep libhwbinder /proc/self/mountinfo
ls -la /run/libhwbinder.so.patched 2>&1
echo "=== CHECK /tmp/phosh-live.log ==="
ls -la /tmp/phosh-live.log 2>&1
echo "=== CHECK PS ==="
ps -ef | grep -E "lxc-start|/init$|hwservicemanager|gralloc|composer|phoc|phosh" | grep -v grep | head -n 20
echo "=== CHECK DMESG ==="
dmesg | grep -E "reboot|panic|fatal|watchdog|DROIDIAN_OVERLAY" | tail -n 20
'''

print(phone_cmd.run(script, timeout=15.0))
