import phone_cmd

script = r'''
echo "=== 1. VERIFY OFFSETS & PATCH becomeContextManager + flatten_binder ==="
python3 - <<'PY'
import pathlib, struct

STUB = bytes.fromhex("e0031f2ac0035fd6")
src1 = pathlib.Path("/var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so")
# Read unpatched original via overlay lower or check current
p_cur = pathlib.Path("/run/libhwbinder.so.patched")
b = bytearray(p_cur.read_bytes())

# 1. becomeContextManager: va=0x1e5c8 fo=0x1d5c8
# word 31: 528c41a1 (mov w1, #0x620d), word 32: 72a80301 (movk w1, #0x4018, lsl #16)
off_ext = 0x1d5c8 + 31 * 4
w31, w32 = struct.unpack_from("<II", b, off_ext)
print(f"becomeContextManager+0x7c: {w31:08x} {w32:08x}")
assert (w31, w32) == (0x528c41a1, 0x72a80301), f"unexpected words: {w31:08x} {w32:08x}"
# Replace with BINDER_SET_CONTEXT_MGR (0x40046207): 528c40e1 72a80081
# AND zero x2? Wait: BINDER_SET_CONTEXT_MGR in kernel ignores arg (takes 0)!
struct.pack_into("<II", b, off_ext, 0x528c40e1, 0x72a80081)

# 2. flatten_binder: va=0x17b98 fo=0x16b98
# find 0x52832009 inside [0x16b98, 0x16b98+328)
found = 0
for o in range(0x16b98, 0x16b98 + 328, 4):
    w = struct.unpack_from("<I", b, o)[0]
    if w == 0x52832009:
        print(f"flatten_binder mov w9, #0x1900 at fo=0x{o:x}")
        struct.pack_into("<I", b, o, 0x52812009)  # mov w9, #0x0900 (no TXN_SECURITY_CTX)
        found += 1
assert found == 1, f"expected 1 match for 0x52832009, got {found}"

dst = pathlib.Path("/run/libhwbinder.so.patched2")
dst.write_bytes(b)
dst.chmod(0o644)
print("PATCH2_OK")
PY

echo "=== 2. STOP LXC, SWAP BIND-MOUNT, START LXC ==="
systemctl stop phosh.service android-service@hwcomposer.service lxc@android.service 2>/dev/null || true
lxc-stop -k -n android 2>/dev/null || true
sleep 1
umount /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so 2>/dev/null || true
cp -f /run/libhwbinder.so.patched2 /run/libhwbinder.so.patched
mount --bind /run/libhwbinder.so.patched /var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so
rm -rf /dev/__properties__/* /dev/socket/* 2>/dev/null || true
chmod 666 /dev/binder /dev/hwbinder /dev/vndbinder /dev/ashmem /dev/ion /dev/pvr_sync /dev/dri/* /dev/fb0 /dev/mtk_* 2>/dev/null || true

lxc-start -d -n android
sleep 6

PID=$(pgrep -f '^/init$' | head -n 1)
echo "=== 3. ANDROID PID=$PID ==="
if [ -n "$PID" ]; then
    for prop in init.svc.servicemanager init.svc.hwservicemanager init.svc.vndservicemanager init.svc.vendor.gralloc-2-0 init.svc.vendor.hwcomposer-2-1 init.svc.vendor.configstore-hal init.svc.hidl_memory; do
        echo "$prop = $(timeout 2 nsenter -t "$PID" -m -p -i -- /system/bin/getprop "$prop" 2>&1)"
    done
    echo "=== 4. FAILED TXN LOG (last 8) ==="
    tail -n 8 /sys/kernel/debug/binder/failed_transaction_log
    echo "=== 5. RUNNING HAL PROCESSES ==="
    ps -ef | grep -E "servicemanager|hwservice|gralloc|composer|allocator|configstore|hidl|surfaceflinger" | grep -v grep | head -n 30
    echo "=== 6. LOGCAT (recent graphics/hwsm) ==="
    timeout 3 nsenter -t "$PID" -m -p -i -- /system/bin/logcat -d 2>&1 | grep -iE "gralloc|composer|allocator|configstore|hwservicemanager|FAILED_TRANSACTION|pvr|rgx|registerAsService|Registered" | tail -n 35
fi
'''

print(phone_cmd.run(script, timeout=25.0))
