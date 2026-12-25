#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== MMCLI BEARER 0 ==="
mmcli -b 0 2>&1
echo "=== OFONO CONTEXTS AFTER CONNECT ==="
dbus-send --system --print-reply --dest=org.ofono /ril_1 org.ofono.ConnectionManager.GetContexts 2>&1 | head -n 45
echo "=== OFONO LOGS ==="
journalctl -u ofono -n 30 --no-pager 2>&1
echo "=== CHECK /etc/phosh /usr/share/glib-2.0/schemas/00_mobi.Phosh.gschema.override ==="
grep -rn 'power\|blank\|backlight\|screen' /usr/share/glib-2.0/schemas/00_mobi.Phosh.gschema.override /etc/dconf/ 2>&1 | head -n 30
echo "=== CHECK BACKLIGHT TEST (check if 0 works) ==="
cat /sys/class/leds/lcd-backlight/brightness
echo "=== CHECK PHOC/HWCOMPOSER BLANK ==="
journalctl -u phosh -n 25 --no-pager 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
