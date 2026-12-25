import phone_cmd

script = r'''
echo "=== 1. CHECK /dev/dri & /dev/input PERMS ==="
ls -la /dev/dri/* /dev/input/* /dev/pvr_sync /dev/ion /dev/fb0 /dev/mtk_* 2>&1 | head -n 30
echo "=== 2. CHECK droidian GROUPS ==="
id droidian
echo "=== 3. RUN PHOC DIRECTLY WITH STDERR CAPTURED (10s) ==="
mkdir -p /tmp/xdg-droidian
chown droidian:droidian /tmp/xdg-droidian
chmod 700 /tmp/xdg-droidian
chvt 7 2>/dev/null || true
echo 1500 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/xdg-droidian
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
export LIBSEAT_BACKEND=noop
timeout 10 /usr/bin/phoc -v -S -C /usr/share/phosh/phoc.ini -E "bash -lc \"exec gnome-session --disable-acceleration-check --session=phosh\"" > /tmp/phoc-stderr.log 2>&1
echo "PHOC_RC=$?"
'
echo "=== 4. /tmp/phoc-stderr.log ==="
cat /tmp/phoc-stderr.log 2>&1 | tail -n 80
'''

print(phone_cmd.run(script, timeout=22.0))
