import phone_cmd

script = r'''
python3 - <<'PY'
import pathlib, struct

def find_dynsym(path, targets):
    d = pathlib.Path(path).read_bytes()
    e_shoff = struct.unpack_from("<Q", d, 40)[0]
    e_shentsize, e_shnum, e_shstrndx = struct.unpack_from("<HHH", d, 58)
    secs = []
    for i in range(e_shnum):
        off = e_shoff + i * e_shentsize
        secs.append(struct.unpack_from("<IIQQQQIIQQ", d, off))
    # map vaddr -> file offset via PT_LOAD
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
        if s[1] == 11: # SHT_DYNSYM
            symoff, symsz, link, entsz = s[4], s[5], s[6], s[9]
            strtab = secs[link]
            strdata = d[strtab[4]:strtab[4]+strtab[5]]
            for p in range(symoff, symoff + symsz, entsz):
                st_name, st_info, st_other, st_shndx, st_value, st_size = struct.unpack_from("<IBBHQQ", d, p)
                end = strdata.find(b"\x00", st_name)
                name = strdata[st_name:end].decode("ascii", "ignore")
                if any(t in name for t in targets):
                    fo = v2f(st_value)
                    code = d[fo:fo+min(st_size, 32)].hex() if fo is not None else "N/A"
                    print(f"{path}: {name} va=0x{st_value:x} fo=0x{fo if fo else 0:x} sz={st_size} code={code}")

find_dynsym("/var/lib/lxc/android/rootfs/system/lib64/libhwbinder.so", ["RequestingSid"])
find_dynsym("/var/lib/lxc/android/rootfs/system/lib64/libhidltransport.so", ["RequestingSid"])
find_dynsym("/var/lib/lxc/android/rootfs/system/bin/hwservicemanager", ["RequestingSid"])
find_dynsym("/var/lib/lxc/android/rootfs/system/lib64/libselinux_stubs.so", ["selinux"])
PY
'''

print(phone_cmd.run(script, timeout=15.0))
