#!/usr/bin/env python3
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

script = r'''
echo "=== ANDROID RADIO PROPS ==="
getprop | grep -iE 'radio|ril|simswitch|data|lte|volte|gsm\.|telephony' | sort | head -n 60
echo "=== OFONO /etc/ofono ==="
ls -la /etc/ofono/ /var/lib/ofono/ 2>&1
cat /etc/ofono/binder.conf 2>&1
echo "=== OFONO CONTEXTS ==="
grep -rn . /var/lib/ofono/*/gprs* 2>&1 | head -n 30
echo "=== OFONO RADIO /ril_0 ==="
dbus-send --system --print-reply --dest=org.ofono /ril_0 org.ofono.SimManager.GetProperties 2>&1 | grep -E 'Present|ServiceProvider' -A 1
echo "=== CHECK LOGIND & PHOSH POWER CONFIGS ==="
ls -la /etc/systemd/logind.conf.d/ /usr/lib/systemd/logind.conf.d/ 2>&1
head -n 50 /etc/systemd/logind.conf.d/* /usr/lib/systemd/logind.conf.d/* 2>&1
echo "=== CHECK /usr/bin/droid & phosh-config-hwcomposer ==="
dpkg -L phosh-config-hwcomposer adaptation-hybris-phosh 2>&1 | head -n 50
echo "=== CHECK BACKLIGHT / BRIGHTNESS DBUS ==="
su -s /bin/sh droidian -c "DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.session idle-delay; DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus dbus-send --session --print-reply --dest=org.gnome.SettingsDaemon.Power /org/gnome/SettingsDaemon/Power org.freedesktop.DBus.Properties.GetAll string:org.gnome.SettingsDaemon.Power.Screen" 2>&1
echo "=== CHECK REPOWERD/PHOSH/LOGIND ==="
ps aux | grep -iE 'power|phosh|phoc|ofono|ril|modem' | grep -v grep
'''

print(phone_cmd.run(script, timeout=15.0))
