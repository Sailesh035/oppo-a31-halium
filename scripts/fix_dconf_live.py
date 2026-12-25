import phone_cmd

script = r'''
rm -f /etc/dconf/profile/user
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set org.gnome.desktop.interface enable-animations false 2>&1'
echo "enable-animations=$(su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.interface enable-animations 2>&1')"
'''
print(phone_cmd.run(script, timeout=12.0))
