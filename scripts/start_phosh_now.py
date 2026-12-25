import phone_cmd

script = r'''
echo "=== 1. CHECK BACKLIGHT & VT7 ==="
echo 1500 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
cat /sys/class/leds/lcd-backlight/brightness

echo "=== 2. SHOW PHOSH DROP-INS ==="
grep -rn "" /usr/lib/systemd/system/phosh.service.d/ /etc/systemd/system/phosh.service.d/ 2>/dev/null

echo "=== 3. LAUNCH PHOC + PHOSH DIRECTLY AS droidian ==="
mkdir -p /run/user/32011
chown droidian:droidian /run/user/32011
chmod 700 /run/user/32011
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/run/user/32011
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
nohup /usr/bin/phosh-session > /tmp/phosh-live.log 2>&1 &
'
sleep 8

echo "=== 4. CHECK RUNNING UI PROCESSES ==="
ps -ef | grep -E "phoc|phosh|squeekboard|maliit|composer|gralloc|allocator" | grep -v grep | head -n 30

echo "=== 5. /tmp/phosh-live.log ==="
cat /tmp/phosh-live.log 2>&1 | tail -n 50

echo "=== 6. LOGCAT (HWC / GRALLOC / PVR) ==="
PID=$(pgrep -f '^/init$' | head -n 1)
if [ -n "$PID" ]; then
    timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "HwcComposer|hwcomposer|gralloc|pvr|rgx|IMGSRV|EGL|composer|allocator|FAILED" | tail -n 35
fi
'''

print(phone_cmd.run(script, timeout=25.0))
