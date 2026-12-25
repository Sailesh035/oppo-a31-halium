import phone_cmd

script = r'''
echo "=== 1. GENERATE & PLAY 0.5s TEST TONE ON SPEAKER ==="
python3 - <<'PY'
import math, struct, wave
with wave.open("/tmp/test_tone.wav", "w") as w:
    w.setnchannels(2)
    w.setsampwidth(2)
    w.setframerate(48000)
    frames = bytearray()
    for i in range(24000):
        s = int(12000 * math.sin(2 * math.pi * 440 * i / 48000))
        frames += struct.pack("<hh", s, s)
    w.writeframes(frames)
PY
chmod 644 /tmp/test_tone.wav
su -s /bin/sh droidian -c 'XDG_RUNTIME_DIR=/run/user/32011 PULSE_SERVER=unix:/run/user/32011/pulse/native paplay --device=sink.primary_output /tmp/test_tone.wav 2>&1; echo "PAPLAY_RC=$?"'

echo "=== 2. CHECK /vendor/lib/modules/wmt_drv.ko VERMAGIC ==="
python3 - <<'PY'
import pathlib, re
for fn in ["wmt_drv.ko", "wmt_chrdev_wifi.ko", "wlan_drv_gen4m.ko", "bt_drv.ko"]:
    d = pathlib.Path("/vendor/lib/modules") / fn
    b = d.read_bytes()
    m = re.search(rb"vermagic=[^\x00]+", b)
    dep = re.search(rb"depends=[^\x00]*", b)
    print(fn, m.group(0).decode("ascii", "ignore") if m else "NO_VERMAGIC", dep.group(0).decode("ascii", "ignore") if dep else "")
PY

echo "=== 3. CHECK DUAL-SIM (slot1 / slot2) IN OFONO & RIL ==="
grep -rn "IRadio" /android/vendor/etc/vintf/manifest.xml 2>&1 | head -n 10
ls -la /etc/dbus-1/system.d/*ofono* /usr/share/dbus-1/system.d/*ofono* 2>&1
cat /etc/dbus-1/system.d/ofono.conf 2>&1 || cat /usr/share/dbus-1/system.d/ofono.conf 2>&1 | head -n 50

echo "=== 4. CHECK POWER BUTTON / IDLE BLANK ==="
cat /etc/systemd/logind.conf 2>&1 | grep -iE "Power|Idle|Suspend" | head -n 15
su -s /bin/sh droidian -c 'DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings get org.gnome.desktop.session idle-delay 2>&1'
'''

print(phone_cmd.run(script, timeout=22.0))
