import phone_cmd

script = r'''
echo "=== PS ==="
ps -ef | grep -E "lxc|init|binder|pvr|phoc|phosh|halium|android" | grep -v grep | head -n 40
echo "=== DMESG PVR/RGX ==="
dmesg | grep -iE "pvr|rgx|firmware" | tail -n 30
echo "=== LXC LOGS ==="
ls -la /var/log/lxc/ /tmp/lxc* /run/lxc/ 2>&1
echo "=== LXC-START -F (dry test 5s) ==="
timeout 6 lxc-start -n android -l DEBUG -o /tmp/lxc-android-debug.log 2>&1
echo "RC=$?"
tail -n 60 /tmp/lxc-android-debug.log
echo "=== AFTER 3S PS ==="
sleep 3
ps -ef | grep -E "lxc-start|/init|servicemanager|hwservicemanager|gralloc|composer|allocator" | grep -v grep | head -n 30
'''

print(phone_cmd.run(script, timeout=20.0))
