#!/usr/bin/env python3
"""Replace only the `init` script inside out/halium-boot-droidian.img (no WSL needed)."""

from __future__ import annotations

import gzip
import io
import re
import shutil
import struct
import sys
from pathlib import Path

REPO = Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium")
sys.path.insert(0, str(REPO / "scripts"))
import pack_bootimg  # noqa: E402

BOOT_IN = REPO / "out" / "halium-boot-droidian.img"
BOOT_BAK = REPO / "out" / "halium-boot-droidian.img.bak"
BOOT_OUT = REPO / "out" / "halium-boot-droidian-overlay.img"
DEVICEINFO = REPO / "deviceinfo"
MAKE_SH = REPO / "scripts" / "make_droidian_boot.sh"


def extract_init_from_sh(sh_path: Path) -> bytes:
    text = sh_path.read_text(encoding="utf-8").replace("\r\n", "\n")
    m = re.search(r"cat > \"\$STAGE_DIR/init\" <<'EOF'\n(.*?)\nEOF\n", text, re.S)
    if not m:
        raise RuntimeError("Could not locate init heredoc in make_droidian_boot.sh")
    return (m.group(1) + "\n").encode("utf-8")


def parse_boot_img(data: bytes) -> tuple[bytes, bytes, str]:
    magic, ksize, _kaddr, rsize, _raddr, ssize, _saddr, _taddr, page_size, hdr_ver, _osv = struct.unpack_from("<8s10I", data, 0)
    if magic != b"ANDROID!":
        raise ValueError(f"Bad boot magic: {magic!r}")
    assert ssize == 0, f"Unexpected second stage size {ssize}"
    cmd_main = data[64:64 + 512].split(b"\x00", 1)[0].decode("ascii")
    cmd_extra = data[608:608 + 1024].split(b"\x00", 1)[0].decode("ascii")
    cmdline = cmd_main + cmd_extra
    def align(n: int) -> int:
        return (n + page_size - 1) // page_size * page_size
    k_off = page_size
    r_off = k_off + align(ksize)
    kernel = data[k_off:k_off + ksize]
    ramdisk = data[r_off:r_off + rsize]
    print(f"Parsed boot.img v{hdr_ver}: page={page_size}, kernel={ksize}, ramdisk={rsize}, cmdline={cmdline!r}")
    return kernel, ramdisk, cmdline


def parse_cpio_newc(buf: bytes) -> list[tuple[list[int], bytes, bytes]]:
    entries: list[tuple[list[int], bytes, bytes]] = []
    pos = 0
    while pos + 110 <= len(buf):
        magic = buf[pos:pos + 6]
        if magic != b"070701":
            raise ValueError(f"Bad cpio magic at {pos}: {magic!r}")
        hdr = buf[pos + 6:pos + 110].decode("ascii")
        fields = [int(hdr[i:i + 8], 16) for i in range(0, 104, 8)]
        namesize = fields[11]
        filesize = fields[6]
        pos += 110
        name_raw = buf[pos:pos + namesize]
        pos += namesize
        pos = (pos + 3) & ~3
        data = buf[pos:pos + filesize]
        pos += filesize
        pos = (pos + 3) & ~3
        name = name_raw.rstrip(b"\x00")
        if name == b"TRAILER!!!":
            break
        entries.append((fields, name, data))
    return entries


def build_cpio_newc(entries: list[tuple[list[int], bytes, bytes]]) -> bytes:
    out = io.BytesIO()
    for fields, name, data in entries:
        f = list(fields)
        name_raw = name + b"\x00"
        f[6] = len(data)
        f[11] = len(name_raw)
        out.write(b"070701")
        out.write("".join(f"{v:08x}" for v in f).encode("ascii"))
        out.write(name_raw)
        while out.tell() % 4 != 0:
            out.write(b"\x00")
        out.write(data)
        while out.tell() % 4 != 0:
            out.write(b"\x00")
    trailer = b"TRAILER!!!\x00"
    tf = [0] * 13
    tf[11] = len(trailer)
    out.write(b"070701")
    out.write("".join(f"{v:08x}" for v in tf).encode("ascii"))
    out.write(trailer)
    while out.tell() % 4 != 0:
        out.write(b"\x00")
    # Pad to 512-byte block
    while out.tell() % 512 != 0:
        out.write(b"\x00")
    return out.getvalue()


def main() -> int:
    if not BOOT_BAK.exists():
        shutil.copy2(BOOT_IN, BOOT_BAK)
        print(f"Backed up {BOOT_IN} -> {BOOT_BAK}")

    new_init = extract_init_from_sh(MAKE_SH)
    raw_boot = BOOT_BAK.read_bytes()
    kernel, ramdisk_gz, cmdline = parse_boot_img(raw_boot)
    cpio_raw = gzip.decompress(ramdisk_gz)
    entries = parse_cpio_newc(cpio_raw)
    print(f"Parsed {len(entries)} cpio entries")

    replaced = False
    new_entries = []
    for fields, name, data in entries:
        norm = name.lstrip(b"./")
        if norm == b"init" and name in (b"init", b"./init"):
            f = list(fields)
            f[1] = 0o100755  # regular file, rwxr-xr-x
            new_entries.append((f, name, new_init))
            replaced = True
            print(f"Replaced {name!r}: {len(data)} -> {len(new_init)} bytes (mode 0755)")
        else:
            new_entries.append((fields, name, data))

    if not replaced:
        raise RuntimeError("Did not find `init` entry in ramdisk cpio!")

    new_cpio = build_cpio_newc(new_entries)
    new_ramdisk_gz = gzip.compress(new_cpio, compresslevel=9, mtime=0)
    info = pack_bootimg.parse_deviceinfo(DEVICEINFO)
    out_img = pack_bootimg.build_boot_img(kernel, new_ramdisk_gz, info, cmdline_override=cmdline)
    BOOT_OUT.write_bytes(out_img)
    print(f"Wrote {BOOT_OUT} ({len(out_img)} bytes; ramdisk_gz={len(new_ramdisk_gz)} bytes)")

    # Roundtrip verification
    vk, vr, vc = parse_boot_img(out_img)
    assert vk == kernel, "kernel mismatch"
    assert vc == cmdline, "cmdline mismatch"
    ventries = parse_cpio_newc(gzip.decompress(vr))
    assert len(ventries) == len(entries), "entry count mismatch"
    found = [d for _, n, d in ventries if n in (b"init", b"./init")]
    assert found == [new_init], "init content mismatch after roundtrip"
    print("Roundtrip verification PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
