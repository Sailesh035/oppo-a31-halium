import phone_cmd

script = r'''
echo "=== 1. INPUT DEVICES ==="
cat /proc/bus/input/devices
echo "=== 2. /dev/input PERMS ==="
ls -la /dev/input/ /dev/input/by-path/ 2>&1
echo "=== 3. LIBINPUT / UDEV PROPS ON event0..4 ==="
for e in /dev/input/event*; do
    echo "--- $e ---"
    udevadm info --query=property --name="$e" 2>&1 | grep -E "ID_INPUT|ID_SEAT|LIBINPUT|NAME|DEVNAME"
done
echo "=== 4. PHOC LOG (libinput / touch / output / scale) ==="
grep -iE "input|touch|seat|output|scale|hwcomposer|err|warn|crit" /tmp/phoc-live.log 2>&1 | head -n 50
echo "=== 5. /usr/share/phosh/phoc.ini & /etc/phosh ==="
cat /usr/share/phosh/phoc.ini 2>&1
echo "--- /etc/phosh ---"
ls -la /etc/phosh/ 2>&1
cat /etc/phosh/phoc.ini 2>&1
echo "=== 6. /var/lib/droidian/phosh-notch ==="
ls -la /var/lib/droidian/phosh-notch/ 2>&1
echo "=== 7. libinput list-devices (if installed) ==="
which libinput >/dev/null && libinput list-devices 2>&1 | head -n 60
echo "=== 8. PHOC STILL RUNNING? ==="
ps -ef | grep -E "phoc|phosh" | grep -v grep | head -n 10
'''

print(phone_cmd.run(script, timeout=18.0))
