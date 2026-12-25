import phone_cmd

script = r'''
echo "=== 1. STOP SYSTEMD LXC/PHOSH LOOP ==="
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 1

echo "=== 2. PATCH libhwbinder.so + libhidltransport.so INTO /run ==="
python3 - <<'PY'
import pathlib, struct

STUB = bytes.fromhex("e0031f2ac0035fd6")

b = bytearray(pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so").read_bytes())
assert b[0x1090c:0x10910] == bytes.fromhex("08400091")
assert b[0x10930:0x10934] == bytes.fromhex("f70f1cf8")
b[0x1090c:0x1090c+8] = STUB
b[0x10930:0x10930+8] = STUB
assert struct.unpack_from("<II", b, 0x1d5c8 + 31 * 4) == (0x528c41a1, 0x72a80301)
struct.pack_into("<II", b, 0x1d5c8 + 31 * 4, 0x528c40e1, 0x72a80081)
found = 0
for o in range(0x16b98, 0x16b98 + 328, 4):
    if struct.unpack_from("<I", b, o)[0] == 0x52832009:
        struct.pack_into("<I", b, o, 0x52812009)
        found += 1
assert found == 1
dst1 = pathlib.Path("/run/libhwbinder.so.patched")
dst1.write_bytes(b)
dst1.chmod(0o644)

b2 = bytearray(pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so").read_bytes())
assert b2[0x1fbb4:0x1fbb8] == bytes.fromhex("ff0302d1")
b2[0x1fbb4:0x1fbb4+8] = STUB
dst2 = pathlib.Path("/run/libhidltransport.so.patched")
dst2.write_bytes(b2)
dst2.chmod(0o644)
print("PATCH_ALL_OK")
PY

mountpoint -q /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so || mount --bind /run/libhwbinder.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so
mountpoint -q /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so || mount --bind /run/libhidltransport.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so

rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true

echo "=== 3. START LXC ==="
lxc-start -d -n android
sleep 5

PID=$(pgrep -f '^/init$' | head -n 1)
echo "ANDROID PID=$PID"
echo "gralloc=$(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop init.svc.vendor.gralloc-2-0 2>&1) hwc=$(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop init.svc.vendor.hwcomposer-2-1 2>&1)"

echo "=== 4. LAUNCH PHOSH-SESSION AS droidian ==="
echo 1500 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true
chvt 7 2>/dev/null || true
mkdir -p /run/user/32011
chown droidian:droidian /run/user/32011
chmod 700 /run/user/32011
rm -f /tmp/phosh-live.log
su -s /bin/sh droidian -c '
export XDG_RUNTIME_DIR=/run/user/32011
export WLR_BACKENDS=hwcomposer,libinput
export EGL_PLATFORM=hwcomposer
export WLR_HWC_SKIP_VERSION_CHECK=1
export XDG_SESSION_TYPE=wayland
nohup /usr/bin/phosh-session > /tmp/phosh-live.log 2>&1 &
'
sleep 7

echo "=== 5. CHECK PHOC / PHOSH PROCESSES ==="
ps -ef | grep -E "phoc|phosh|squeekboard|composer|gralloc|allocator" | grep -v grep | head -n 25
echo "=== 6. /tmp/phosh-live.log ==="
cat /tmp/phosh-live.log 2>&1 | tail -n 50
echo "=== 7. LOGCAT (HWC / GRALLOC / PVR / EGL) ==="
timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "HwcComposer|hwcomposer|gralloc|pvr|rgx|IMGSRV|EGL|wlroots|phoc" | tail -n 30
'''

print(phone_cmd.run(script, timeout=30.0))
