import phone_cmd

script = r'''
echo "=== 1. CHECK EV_ABS BITS + FIX min==max LIVE WITH EVIOCSABS ==="
python3 - <<'PY'
import fcntl, os, struct

fd = os.open("/dev/input/event2", os.O_RDWR)
# EVIOCGBIT(EV_ABS=3, 8 bytes) = _IOC(_IOC_READ, 'E', 0x20 + 3, 8) = 0x80084523
bits_raw = fcntl.ioctl(fd, 0x80084523, bytes(8))
bits = struct.unpack("<Q", bits_raw)[0]
print(f"EV_ABS bitmap: 0x{bits:016x}")
for code in range(64):
    if bits & (1 << code):
        req_g = 0x80184540 + code
        req_s = 0x401845c0 + code
        val, mn, mx, fuzz, flat, res = struct.unpack("iiiiii", fcntl.ioctl(fd, req_g, bytes(24)))
        print(f"  axis 0x{code:02x}: val={val} min={mn} max={mx} fuzz={fuzz} flat={flat} res={res}")
        if mn == mx:
            new_mx = 255
            buf = struct.pack("iiiiii", val, mn, new_mx, fuzz, flat, res)
            fcntl.ioctl(fd, req_s, buf)
            val2, mn2, mx2, fuzz2, flat2, res2 = struct.unpack("iiiiii", fcntl.ioctl(fd, req_g, bytes(24)))
            print(f"    -> FIXED 0x{code:02x}: min={mn2} max={mx2}")
        elif code in (0x35, 0x36) and res == 0:
            # 720px / 68mm = 10.6 px/mm -> res=11
            buf = struct.pack("iiiiii", val, mn, mx, fuzz, flat, 11)
            fcntl.ioctl(fd, req_s, buf)
            print(f"    -> SET res=11 on 0x{code:02x}")
os.close(fd)
PY

echo "=== 2. RESTART PHOC + PHOSH (scale=2) ==="
pkill -9 -f '/usr/bin/phoc' 2>/dev/null || true
pkill -9 -f 'gnome-session' 2>/dev/null || true
pkill -9 -f '/usr/libexec/phosh' 2>/dev/null || true
sleep 1

echo 0 > /sys/class/graphics/fb0/blank 2>/dev/null || true
echo 1600 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
rm -f /tmp/phoc-live.log

su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/tmp/xdg-droidian
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
export LIBSEAT_BACKEND=noop
export G_RESOURCE_OVERLAYS=/org/gnome/gmobile/devices/display-panels=/var/lib/droidian/phosh-notch
setsid /usr/bin/phoc -v -S -C /usr/share/phosh/phoc.ini -E "bash -lc \"exec dbus-run-session -- bash -c '\''gsettings set org.gnome.desktop.session idle-delay 0; exec gnome-session --disable-acceleration-check --session=phosh'\''\"" </dev/null >/tmp/phoc-live.log 2>&1 &
'
sleep 7

echo "=== 3. CHECK PHOC INPUT FDS ==="
PHOC_PID=$(pgrep -f '/usr/bin/phoc' | head -n 1)
echo "PHOC_PID=$PHOC_PID"
for p in /proc/$PHOC_PID/fd/*; do
    t=$(readlink "$p" 2>/dev/null)
    case "$t" in
        /dev/input/event*) echo "  $p -> $t" ;;
    esac
done
echo "=== 4. CHECK PHOC LOG FOR libinput / touchpanel ==="
grep -iE "libinput|touchpanel|event2|output|scale" /tmp/phoc-live.log 2>&1 | tail -n 20
'''

print(phone_cmd.run(script, timeout=25.0))
