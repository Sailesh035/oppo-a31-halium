import phone_cmd

script = r'''
echo "=== CHECK /sys/kernel/debug/binder/proc/$HWSM ==="
HWSM=$(pgrep -f '/system/bin/hwservicemanager' | head -n 1)
head -n 30 /sys/kernel/debug/binder/proc/$HWSM 2>&1
echo "=== CHECK /system/lib64/libhwbinder.so SYMBOLS ==="
python3 - <<'PY'
import pathlib, struct

def dump_syms(path, pats):
    d = pathlib.Path(path).read_bytes()
    e_shoff = struct.unpack_from("<Q", d, 40)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", d, 58)
    secs = [struct.unpack_from("<IIQQQQIIQQ", d, e_shoff + i * e_shentsize) for i in range(e_shnum)]
    e_phoff = struct.unpack_from("<Q", d, 32)[0]
    e_phentsize, e_phnum = struct.unpack_from("<HH", d, 54)
    loads = []
    for i in range(e_phnum):
        p_type, p_flags, p_offset, p_vaddr, p_paddr, p_filesz, p_memsz, p_align = struct.unpack_from("<IIQQQQQQ", d, e_phoff + i * e_phentsize)
        if p_type == 1:
            loads.append((p_vaddr, p_filesz, p_offset))
    def v2f(va):
        for v, sz, fo in loads:
            if v <= va < v + sz:
                return fo + (va - v)
        return None
    for s in secs:
        if s[1] == 11:
            symoff, symsz, link, entsz = s[4], s[5], s[6], s[9]
            strtab = secs[link]
            strdata = d[strtab[4]:strtab[4]+strtab[5]]
            for p in range(symoff, symoff + symsz, entsz):
                st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from("<IBBHQQ", d, p)
                end = strdata.find(b"\x00", st_name)
                name = strdata[st_name:end].decode("ascii", "ignore")
                if any(t in name for t in pats):
                    fo = v2f(st_value)
                    print(f"va=0x{st_value:x} fo=0x{fo if fo else 0:x} sz={st_size} {name}")
                    if fo is not None and st_size > 0 and st_size <= 400:
                        # dump 4-byte LE instructions for inspection
                        words = [struct.unpack_from("<I", d, fo + k)[0] for k in range(0, st_size, 4)]
                        print("  words:", " ".join(f"{w:08x}" for w in words[:48]))

print("--- libhwbinder.so ---")
dump_syms("/run/libhwbinder.so.patched", ["becomeContextManager", "ContextObject", "flatten_binder", "transact", "setRequestingSid", "isRequestingSid"])
print("--- hwservicemanager ---")
dump_syms("/var/lib/lxc/android/rootfs/system/bin/hwservicemanager", ["becomeContextManager", "main"])
PY
'''

print(phone_cmd.run(script, timeout=18.0))
