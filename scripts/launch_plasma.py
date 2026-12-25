#!/usr/bin/env python3
"""Launch Plasma Mobile (kwin_wayland + plasma-shell) on the Oppo A31 over telnet.

Modeled on launch_phosh_live.py. Requires the phone's telnet debug shell on 192.168.2.15:23
and the Android LXC container running (gralloc/hwcomposer available via libhybris).
"""
import phone_cmd

script = r"""
echo "=== 1. CLEAN OLD UI ==="
pkill -9 -f 'kwin_wayland' 2>/dev/null || true
pkill -9 -f 'plasma-shell' 2>/dev/null || true
pkill -9 -f 'plasmashell' 2>/dev/null || true
pkill -9 -f 'squeekboard' 2>/dev/null || true
sleep 1

echo "=== 2. PREPARE RUNTIME DIR + BACKLIGHT + VT ==="
mkdir -p /tmp/plasma-rt
chown droidian:droidian /tmp/plasma-rt 2>/dev/null || true
chmod 700 /tmp/plasma-rt 2>/dev/null || true
echo 1600 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
rm -f /tmp/plasma-live.log

echo "=== 3. LAUNCH KWIN_WAYLAND (DRM backend, Halium/hwcomposer) ==="
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/plasma-rt
export XDG_SESSION_TYPE=wayland
export QT_QPA_PLATFORM=wayland
export QT_WAYLAND_DISABLE_WINDOWDECORATION=1
export EGL_PLATFORM=hwcomposer
export GBM_BACKEND=hybris-drm
export LIBHYBRIS_HWCOMPOSER=1
export WLR_HWC_SKIP_VERSION_CHECK=1
export LIBSEAT_BACKEND=noop
export KWIN_DRM_NO_LIBINPUT=1
setsid /usr/bin/kwin_wayland --drm --nosplash </dev/null >/tmp/plasma-live.log 2>&1 &
'
sleep 7

echo "=== 4. LAUNCH PLASMA-SHELL ==="
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/plasma-rt
export XDG_SESSION_TYPE=wayland
export QT_QPA_PLATFORM=wayland
export QT_WAYLAND_DISABLE_WINDOWDECORATION=1
export EGL_PLATFORM=hwcomposer
setsid /usr/bin/plasma-shell --platform wayland </dev/null >>/tmp/plasma-live.log 2>&1 &
'
sleep 6

echo "=== 5. CHECK RUNNING PROCESSES ==="
ps -ef | grep -E "kwin|plasma|squeekboard|composer|gralloc|allocator|hwcomposer" | grep -v grep | head -n 30

echo "=== 6. PLASMA LOG (tail 40) ==="
tail -n 40 /tmp/plasma-live.log 2>&1

echo "=== 7. DRM / FB DEVICES ==="
ls -la /dev/dri /dev/fb* 2>&1
"""

print(phone_cmd.run(script, timeout=30.0))
