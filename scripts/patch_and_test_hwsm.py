import phone_cmd

script = r'''
echo "=== 1. CHECK SIZE OF libhwbinder.so / libhidltransport.so / android-rootfs.img ==="
ls -lh /var/lib/lxc/android/android-rootfs.img /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so 2>&1

echo "=== 2. CREATE PATCHED COPIES IN /run (0 overlay copy-up) ==="
python3 - <<'PY'
import pathlib, shutil

STUB = bytes.fromhex("e0031f2ac0035fd6")  # mov w0, wzr; ret

# libhwbinder.so
src1 = pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so")
dst1 = pathlib.Path("/run/libhwbinder.so.patched")
b1 = bytearray(src1.read_bytes())
assert b1[0x1090c:0x10910] == bytes.fromhex("08400091"), f"unexpected bytes at 0x1090c: {b1[0x1090c:0x10910].hex()}"
assert b1[0x10930:0x10934] == bytes.fromhex("f70f1cf8"), f"unexpected bytes at 0x10930: {b1[0x10930:0x10934].hex()}"
b1[0x1090c:0x1090c+8] = STUB
b1[0x10930:0x10930+8] = STUB
dst1.write_bytes(b1)
dst1.chmod(0o644)

# libhidltransport.so
src2 = pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so")
dst2 = pathlib.Path("/run/libhidltransport.so.patched")
b2 = bytearray(src2.read_bytes())
assert b2[0x1fbb4:0x1fbb8] == bytes.fromhex("ff0302d1"), f"unexpected bytes at 0x1fbb4: {b2[0x1fbb4:0x1fbb8].hex()}"
b2[0x1fbb4:0x1fbb4+8] = STUB
dst2.write_bytes(b2)
dst2.chmod(0o644)
print("PATCHED_OK")
PY

echo "=== 3. STOP LXC/PHOSH, BIND-MOUNT PATCHED LIBS, RESTART LXC ==="
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 1

mountpoint -q /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so || mount --bind /run/libhwbinder.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so
mountpoint -q /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so || mount --bind /run/libhidltransport.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so

rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true

lxc-start -d -n android
sleep 6

PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== 4. ANDROID PID=$PID ==="
if [ -n "$PID" ]; then
    for prop in init.svc.servicemanager init.svc.hwservicemanager init.svc.vndservicemanager init.svc.vendor.gralloc-2-0 init.svc.vendor.hwcomposer-2-1 init.svc.vendor.configstore-hal init.svc.hidl_memory; do
        echo "$prop = $(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$prop" 2>&1)"
    done
    echo "=== 5. RUNNING HAL PROCESSES ==="
    ps -ef | grep -E "servicemanager|hwservice|gralloc|composer|allocator|configstore|hidl|surfaceflinger" | grep -v grep | head -n 25
    echo "=== 6. LOGCAT (recent errors) ==="
    timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "gralloc|composer|allocator|configstore|hwservicemanager|FAILED_TRANSACTION|pvr|rgx|fatal|abort|registerAsService" | tail -n 35
fi
'''

print(phone_cmd.run(script, timeout=25.0))
