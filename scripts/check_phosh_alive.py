import phone_cmd

script = r'''
echo "=== 1. UI PROCESSES ==="
ps -ef | grep -E "phoc|phosh|gnome-session|squeekboard|maliit|composer|gralloc|allocator|hwservicemanager" | grep -v grep | head -n 30
echo "=== 2. /tmp/phosh-live.log ==="
ls -lh /tmp/phosh-live.log 2>&1
cat /tmp/phosh-live.log 2>&1 | tail -n 35
echo "=== 3. PVR / RGX / HWC CHECK ==="
dmesg | grep -iE "pvr|rgx|reboot" | tail -n 15
echo "=== 4. BACKLIGHT ==="
cat /sys/class/leds/lcd-backlight/brightness
echo "=== 5. /run/user/32011 ==="
ls -la /run/user/32011 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
