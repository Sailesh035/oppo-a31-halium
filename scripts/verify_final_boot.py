import phone_cmd

script = r'''
echo "=== 1. UPTIME, OVERLAY & MOUNTS ==="
uptime
wc -l /proc/self/mountinfo
grep -E "overlay|libhwbinder|libhidltransport" /proc/self/mountinfo

echo "=== 2. SYSTEMD SERVICES ==="
systemctl --no-pager is-active lxc@android.service android-service@hwcomposer.service phosh.service ofono.service ModemManager.service

echo "=== 3. GRAPHICS HALS & PHOC/PHOSH ==="
ps -ef | grep -E "hwservicemanager|allocator|composer|phoc|phosh|gnome-session|mtkfusionrild|pulseaudio" | grep -v grep | head -n 25

echo "=== 4. PHOC INPUT FDS (confirm event2 touchpanel!) ==="
PHOC_PID=$(pgrep -f '/usr/bin/phoc' | head -n 1)
if [ -n "$PHOC_PID" ]; then
    for p in /proc/$PHOC_PID/fd/*; do
        t=$(readlink "$p" 2>/dev/null)
        case "$t" in /dev/input/event*) echo "  $t" ;; esac
    done | sort
fi

echo "=== 5. SCALE, POWER KEY, GPU 680 MHz, ANIMATIONS, AUDIO SINKS, DUAL-SIM ==="
systemctl --no-pager is-active oppo-gpu-perf.service
cat /proc/gpufreq/gpufreq_var_dump 2>&1 | grep -E "g_cur_opp_freq|real freq"
echo "idletime=$(cat /sys/kernel/debug/displowpower/idletime 2>&1)"
grep GSK_RENDERER /etc/profile.d/zz-gnome-vars.sh
grep -A 1 "HWCOMPOSER-1" /usr/share/phosh/phoc.ini
cat /etc/systemd/logind.conf.d/99-oppo-powerkey.conf
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.interface enable-animations 2>&1'
su -s /bin/sh droidian -c 'XDG_RUNTIME_DIR=/run/user/32011 PULSE_SERVER=unix:/run/user/32011/pulse/native pactl list short sinks 2>&1'
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | grep -E 'object path|"Powered"|"Online"' -A 1
'''

print(phone_cmd.run(script, timeout=22.0))
