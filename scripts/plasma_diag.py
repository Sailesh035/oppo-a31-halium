#!/usr/bin/env python3
"""Diagnose Plasma Mobile startup on the Oppo A31 over telnet."""
import phone_cmd

script = r"""
echo "=== 1. PLASMA PROCESSES ==="
ps -ef | grep -E "kwin_wayland|plasma-shell|plasmashell|squeekboard|kwin_x11" | grep -v grep | head -n 30

echo "=== 2. PLASMA LOG ==="
tail -n 60 /tmp/plasma-live.log 2>&1

echo "=== 3. DRM / FB / INPUT DEVICES ==="
ls -la /dev/dri /dev/fb* /dev/input/event* 2>&1

echo "=== 4. KWIN / QT ENV CHECK ==="
cat /etc/environment.d/oppo-a31-plasma.conf 2>&1 || echo "no env file"
echo "---"
cat /etc/plasma/kwinrc 2>&1 || echo "no kwinrc"

echo "=== 5. HWC / GRALLOC STATUS (from android lxc) ==="
PID=$(lxc-info -n android -pH 2>/dev/null || echo "")
if [ -n "$PID" ]; then
  timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE 'hwcomposer|gralloc|pvrsrv|surfaceflinger|allocator' | tail -n 25
else
  echo "android lxc not running"
fi

echo "=== 6. BACKLIGHT ==="
cat /sys/class/leds/lcd-backlight/brightness 2>&1 || echo "no backlight node"

echo "=== 7. VT / SEAT ==="
chvt 2>&1 || true
loginctl seat-status 2>&1 | head -n 20 || true
"""

print(phone_cmd.run(script, timeout=20.0))
