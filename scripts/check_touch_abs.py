import phone_cmd

script = r'''
echo "=== 1. /var/lib/droidian/phosh-notch/* ==="
head -n 30 /var/lib/droidian/phosh-notch/*
echo "=== 2. DMESG TOUCH (NVT-ts / touchpanel) ==="
dmesg | grep -iE "NVT-ts|touchpanel|nt36525|input2" | tail -n 30
echo "=== 3. /dev/input/event2 ABSINFO ==="
python3 - <<'PY'
import fcntl, struct
fd = open("/dev/input/event2", "rb")
# EVIOCGABS(axis) = _IOR('E', 0x40 + axis, struct input_absinfo (24 bytes))
def absinfo(axis):
    req = 0x80184540 + axis
    buf = fcntl.ioctl(fd, req, bytes(24))
    val, mn, mx, fuzz, flat, res = struct.unpack("iiiiii", buf)
    return val, mn, mx, fuzz, flat, res

axes = {
    0x2f: "ABS_MT_SLOT",
    0x30: "ABS_MT_TOUCH_MAJOR",
    0x31: "ABS_MT_TOUCH_MINOR",
    0x32: "ABS_MT_WIDTH_MAJOR",
    0x33: "ABS_MT_WIDTH_MINOR",
    0x34: "ABS_MT_ORIENTATION",
    0x35: "ABS_MT_POSITION_X",
    0x36: "ABS_MT_POSITION_Y",
    0x39: "ABS_MT_TRACKING_ID",
    0x3a: "ABS_MT_PRESSURE",
}
for code, name in axes.items():
    try:
        print(f"0x{code:02x} {name:20s}: {absinfo(code)}")
    except Exception as e:
        print(f"0x{code:02x} {name:20s}: err {e}")
# EVIOCGNAME
name = fcntl.ioctl(fd, 0x80404506, bytes(64)).split(b"\x00", 1)[0]
print("NAME:", name)
fd.close()
PY
echo "=== 4. /etc/udev/rules.d/90-touchscreen.rules ==="
cat /etc/udev/rules.d/90-touchscreen.rules 2>&1
'''

print(phone_cmd.run(script, timeout=18.0))
