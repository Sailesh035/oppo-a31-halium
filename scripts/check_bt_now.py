import phone_cmd

script = r'''
systemctl --no-pager is-active bluebinder.service bluetooth.service
journalctl --no-pager -u bluebinder.service -n 12 2>&1
bluetoothctl list 2>&1
bluetoothctl show 2>&1 | head -n 20
'''

print(phone_cmd.run(script, timeout=15.0))
