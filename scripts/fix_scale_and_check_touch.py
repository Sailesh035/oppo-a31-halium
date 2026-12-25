import phone_cmd

script = r'''
echo "=== 1. SET PHOC SCALE = 2 (720x1600 -> 360x800 logical) ==="
sed -i 's/^scale = 3$/scale = 2/' /usr/share/phosh/phoc.ini
grep -A 2 "HWCOMPOSER-1" /usr/share/phosh/phoc.ini

echo "=== 2. CHECK /proc/touchpanel & /sys/class/graphics/fb0/blank ==="
cat /sys/class/graphics/fb0/blank 2>&1
ls /proc/touchpanel/ 2>&1

echo "=== 3. RESTART PHOC + PHOSH WITH SCALE=2 & NO IDLE BLANK ==="
pkill -9 -f '/usr/bin/phoc' 2>/dev/null || true
pkill -9 -f 'gnome-session' 2>/dev/null || true
pkill -9 -f '/usr/libexec/phosh' 2>/dev/null || true
sleep 1

echo 0 > /sys/class/graphics/fb0/blank 2>/dev/null || true
echo 1600 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true

mkdir -p /tmp/xdg-droidian
chown droidian:droidian /tmp/xdg-droidian
chmod 700 /tmp/xdg-droidian
rm -f /tmp/phoc-live.log

su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/xdg-droidian
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
export LIBSEAT_BACKEND=noop
export G_RESOURCE_OVERLAYS=/org/gnome/gmobile/devices/display-panels=/var/lib/droidian/phosh-notch
setsid /usr/bin/phoc -v -S -C /usr/share/phosh/phoc.ini -E "bash -lc \"exec dbus-run-session -- bash -c '\''gsettings set org.gnome.desktop.session idle-delay 0; exec gnome-session --disable-acceleration-check --session=phosh'\''\"" </dev/null >/tmp/phoc-live.log 2>&1 &
'
sleep 7

echo "=== 4. CHECK PHOC / PHOSH + TP STATUS ==="
ps -ef | grep -E "phoc|phosh|gnome-session" | grep -v grep | head -n 15
echo "=== 5. LOGS (touchpanel / hwcomposer / scale) ==="
grep -iE "touchpanel|hwcomposer|output|scale|input|libinput" /tmp/phoc-live.log 2>&1 | tail -n 25
echo "=== 6. DMESG (touchpanel) ==="
dmesg | grep -iE "tp_resume|tp_suspend|NVT-ts" | tail -n 10
echo "=== 7. QUICK TOUCHPANEL OPEN CHECK (fuser/proc) ==="
for p in /proc/[0-9]*/fd/*; do
    t=$(readlink "$p" 2>/dev/null)
    case "$t" in
        /dev/input/event*) echo "$p -> $t ($(cat $(dirname $(dirname $p))/comm 2>/dev/null))" ;;
    esac
done | head -n 20
'''

print(phone_cmd.run(script, timeout=25.0))
