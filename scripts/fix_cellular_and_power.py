import phone_cmd

script = r'''
echo "=== 1. ENABLE DUAL-SIM (slot1 + slot2) IN OFONO ==="
cat > /etc/ofono/binder.conf <<'EOF'
[Settings]
ExpectSlots = slot1,slot2

[slot1]
path = /ril_0
slot = 0

[slot2]
path = /ril_1
slot = 1
EOF

echo "=== 2. ALLOW droidian USER TO ACCESS org.ofono (for gnome-calls) ==="
cat > /etc/dbus-1/system.d/99-ofono-droidian.conf <<'EOF'
<!DOCTYPE busconfig PUBLIC "-//freedesktop//DTD D-BUS Bus Configuration 1.0//EN"
 "http://www.freedesktop.org/standards/dbus/1.0/busconfig.dtd">
<busconfig>
  <policy user="droidian">
    <allow send_destination="org.ofono"/>
    <allow send_interface="org.ofono.SimToolkitAgent"/>
    <allow send_interface="org.ofono.PushNotificationAgent"/>
    <allow send_interface="org.ofono.SmartMessagingAgent"/>
    <allow send_interface="org.ofono.PositioningRequestAgent"/>
    <allow send_interface="org.ofono.HandsfreeAudioAgent"/>
    <allow send_interface="org.ofono.VoiceCallAgent"/>
    <allow send_interface="org.ofono.NetworkMonitorAgent"/>
  </policy>
</busconfig>
EOF
systemctl reload dbus 2>/dev/null || true
systemctl restart ofono.service 2>/dev/null || true
sleep 3

echo "=== 3. CHECK DUAL-SIM MODEMS & SIM PRESENCE ==="
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | grep -E 'object path|"Online"|"Powered"|"Present"' -A 1
for m in /ril_0 /ril_1; do
    echo "--- $m SIM ---"
    dbus-send --system --print-reply --dest=org.ofono "$m" org.ofono.SimManager.GetProperties 2>&1 | grep -E '"Present"|"ServiceProviderName"|"CardIdentifier"' -A 1
done

echo "=== 4. PREVENT POWER BUTTON SHUTDOWN (let Phosh blank/lock screen) ==="
mkdir -p /etc/systemd/logind.conf.d
cat > /etc/systemd/logind.conf.d/99-oppo-powerkey.conf <<'EOF'
[Login]
HandlePowerKey=ignore
HandlePowerKeyLongPress=poweroff
EOF
systemctl restart systemd-logind 2>/dev/null || true

echo "=== 5. SET SCREEN BLANK TIMEOUT TO 120s ==="
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set org.gnome.desktop.session idle-delay 120 2>&1'
'''

print(phone_cmd.run(script, timeout=22.0))
