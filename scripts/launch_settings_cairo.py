import phone_cmd

script = r'''
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/run/user/32011
export WAYLAND_DISPLAY=wayland-0
export DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus
export XDG_CURRENT_DESKTOP=Phosh:GNOME
export XDG_SESSION_DESKTOP=phosh
export GSK_RENDERER=cairo
export GDK_BACKEND=wayland
dbus-update-activation-environment --systemd GSK_RENDERER=cairo
setsid /usr/bin/gnome-control-center </dev/null >/tmp/gcc-cairo.log 2>&1 &
'
sleep 2
ps -ef | grep -E "gnome-control-center" | grep -v grep | head -n 5
cat /tmp/gcc-cairo.log 2>&1 | head -n 10
'''

print(phone_cmd.run(script, timeout=15.0))
