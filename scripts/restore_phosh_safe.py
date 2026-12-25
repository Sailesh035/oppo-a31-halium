#!/usr/bin/env python3
"""Restore Phosh/Phoc UI on the Oppo A31 (Halium/Droidian) — safe version.

No destructive rm -rf on device state. Just stops phoc, restarts LXC Android,
and relaunches Phosh.
"""
import phone_cmd

script = r"""
echo "=== 1. STOP STUCK PHOC ==="
pkill -9 -f 'kwin_wayland' 2>/dev/null || true
pkill -9 -f 'plasmashell' 2>/dev/null || true
pkill -9 -f 'plasma-shell' 2>/dev/null || true
pkill -9 -f '/usr/bin/phoc' 2>/dev/null || true
sleep 2

echo "=== 2. RESTART LXC@ANDROID ==="
systemctl restart lxc@android.service 2>/dev/null || true
sleep 8

echo "=== 3. PREPARE RUNTIME ==="
mkdir -p /tmp/xdg-droidian /dev/__properties__ /dev/socket
chmod 700 /tmp/xdg-droidian 2>/dev/null || true
chmod 755 /dev/__properties__ 2>/dev/null || true
chmod 777 /dev/socket 2>/dev/null || true
echo 1600 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
rm -f /tmp/phosh-live.log

echo "=== 4. LAUNCH PHOSH ==="
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/xdg-droidian
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
export LIBSEAT_BACKEND=noop
export G_RESOURCE_OVERLAYS=/org/gnome/gmobile/devices/display-panels=/var/lib/droidian/phosh-notch
setsid /usr/bin/phoc -v -S -C /usr/share/phosh/phoc.ini -E "bash -lc \"exec dbus-run-session -- gnome-session --disable-acceleration-check --session=phosh\"" </dev/null >/tmp/phosh-live.log 2>&1 &
'
sleep 10

echo "=== 5. CHECK UI ==="
ps -ef | grep -iE 'phoc|phosh|gnome-session|squeekboard|surfaceflinger|gralloc|hwcomposer' | grep -v grep | head -30

echo "=== 6. PHOC LOG (tail 40) ==="
tail -n 40 /tmp/phosh-live.log 2>&1

echo "=== 7. LOAD ==="
uptime
"""

print(phone_cmd.run(script, timeout=50.0))
