#!/usr/bin/env python3
"""Restore Phosh/Phoc UI on the Oppo A31 (Halium/Droidian).

Kills any leftover Plasma processes, restarts Phoc + Phosh over telnet.
Run from your PC: python3 scripts/restore_phosh.py
"""
import phone_cmd

script = r"""
echo "=== 1. STOP ANY PLASMA ==="
pkill -9 -f 'kwin_wayland' 2>/dev/null || true
pkill -9 -f 'plasmashell' 2>/dev/null || true
pkill -9 -f 'plasma-shell' 2>/dev/null || true
sleep 1

echo "=== 2. CLEAN RUNTIME ==="
rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
mkdir -p /dev/__properties__ /dev/socket
chmod 755 /dev/__properties__
chmod 777 /dev/socket
rm -f /tmp/plasma-live.log /tmp/launch_plasma*.out /tmp/launch_plasma*.sh

echo "=== 3. RESTART LXC@ANDROID (clean container state) ==="
systemctl restart lxc@android.service 2>/dev/null || true
sleep 5

echo "=== 4. LAUNCH PHOSH ==="
mkdir -p /tmp/xdg-droidian
chown droidian:droidian /tmp/xdg-droidian 2>/dev/null || true
chmod 700 /tmp/xdg-droidian 2>/dev/null || true
echo 1600 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
rm -f /tmp/phosh-live.log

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
sleep 8

echo "=== 5. CHECK UI ==="
ps -ef | grep -iE 'phoc|phosh|gnome-session|squeekboard|composer|gralloc|allocator' | grep -v grep | head -30

echo "=== 6. PHOC LOG (tail 40) ==="
tail -n 40 /tmp/phosh-live.log 2>&1

echo "=== 7. LOAD ==="
uptime
"""

print(phone_cmd.run(script, timeout=40.0))
