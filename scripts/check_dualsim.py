import phone_cmd

script = r'''
systemctl --no-pager is-active ofono.service
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | grep -E 'object path|"Online"|"Powered"|"Revision"' -A 1
for m in /ril_0 /ril_1; do
    echo "--- $m SIM ---"
    dbus-send --system --print-reply --dest=org.ofono "$m" org.ofono.SimManager.GetProperties 2>&1 | grep -E '"Present"|"ServiceProviderName"|"CardIdentifier"' -A 1
done
journalctl --no-pager -u ofono.service -n 20 2>&1
'''

print(phone_cmd.run(script, timeout=15.0))
