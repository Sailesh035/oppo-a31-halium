import phone_cmd

script = r'''
echo "=== CHECK hwservicemanager & libhwbinder for TXN_SECURITY_CTX / setRequestingSid / CONTEXT_MGR_EXT ==="
python3 - <<'PY'
import pathlib, re
for p in [
    "/var/lib/lxc/android/rootfs/system/bin/hwservicemanager",
    "/var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so",
    "/var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so",
    "/var/lib/lxc/android/rootfs/system/lib64/libbinder.so",
]:
    data = pathlib.Path(p).read_bytes()
    hits = []
    for pat in [b"RequestingSid", b"SecurityContext", b"TXN_SECURITY_CTX", b"BINDER_SET_CONTEXT_MGR", b"isHandling", b"selinux", b"getCallingSid"]:
        for m in re.finditer(rb"[A-Za-z0-9_]{0,30}" + pat + rb"[A-Za-z0-9_]{0,30}", data, re.I):
            hits.append(m.group(0).decode("ascii", "ignore"))
    # Search for ioctl code BINDER_SET_CONTEXT_MGR_EXT = 0x4018620d (LE: 0d 62 18 40)
    # and BINDER_SET_CONTEXT_MGR = 0x40046207 (LE: 07 62 04 40)
    ext = data.count(b"\x0d\x62\x18\x40")
    mgr = data.count(b"\x07\x62\x04\x40")
    print(f"=== {p} (EXT={ext}, MGR={mgr}) ===")
    for h in sorted(set(hits))[:25]:
        print(" ", h)
PY
echo "=== CHECK /proc/kallsyms FOR security_secid_to_secctx ==="
grep -E "security_secid_to_secctx|binder_transaction|security_binder" /proc/kallsyms 2>&1 | head -n 20
echo "=== CHECK /var/lib/lxc/android/rootfs/system/etc/init/hwservicemanager.rc ==="
cat /var/lib/lxc/android/rootfs/system/etc/init/hwservicemanager.rc 2>&1
'''

print(phone_cmd.run(script, timeout=18.0))
