import phone_cmd

script = r'''
echo "=== 1. CLEAN OLD PHOC/PHOSH ==="
pkill -9 -f '/usr/bin/phoc' 2>/dev/null || true
pkill -9 -f 'gnome-session' 2>/dev/null || true
pkill -9 -f '/usr/libexec/phosh' 2>/dev/null || true
sleep 1

echo "=== 2. PREPARE RUNTIME DIR + BACKLIGHT + VT7 ==="
mkdir -p /tmp/xdg-droidian
chown droidian:droidian /tmp/xdg-droidian
chmod 700 /tmp/xdg-droidian
echo 1600 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
rm -f /tmp/phoc-live.log

echo "=== 3. LAUNCH PHOC + PHOSH DETACHED ==="
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/xdg-droidian
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
export LIBSEAT_BACKEND=noop
export G_RESOURCE_OVERLAYS=/org/gnome/gmobile/devices/display-panels=/var/lib/droidian/phosh-notch
setsid /usr/bin/phoc -v -S -C /usr/share/phosh/phoc.ini -E "bash -lc \"exec dbus-run-session -- gnome-session --disable-acceleration-check --session=phosh\"" </dev/null >/tmp/phoc-live.log 2>&1 &
'
sleep 8

echo "=== 4. CHECK RUNNING UI ==="
ps -ef | grep -E "phoc|phosh|gnome-session|squeekboard|stevia|composer|gralloc" | grep -v grep | head -n 30
echo "=== 5. /tmp/phoc-live.log (tail 30) ==="
tail -n 30 /tmp/phoc-live.log 2>&1
'''

print(phone_cmd.run(script, timeout=22.0))
