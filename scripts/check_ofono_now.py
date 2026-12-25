import phone_cmd

script = r'''
echo "=== CHECK /ril_0 /ril_1 NOW ==="
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | head -n 45
echo "=== CHECK IRadio/slot2 ==="
journalctl --no-pager -u ofono.service -n 10 2>&1
'''

print(phone_cmd.run(script, timeout=12.0))
