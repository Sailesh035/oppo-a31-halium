#!/usr/bin/env python3
"""Parse Android boot.img headers (v0, v1, v2) and optionally update a Halium deviceinfo file.

Zero external dependencies (Python stdlib only). Works on Windows and Linux.
"""

from __future__ import annotations

import argparse
import re
import struct
import sys
from pathlib import Path

BOOT_MAGIC = b"ANDROID!"
DEFAULT_KERNEL_OFFSET = 0x00008000


def parse_boot_header(data: bytes) -> dict[str, object]:
    if len(data) < 2048:
        raise ValueError(f"boot.img too small ({len(data)} bytes)")
    magic = data[:8]
    if magic != BOOT_MAGIC:
        raise ValueError(f"Invalid boot magic {magic!r}; expected {BOOT_MAGIC!r}")

    (
        kernel_size,
        kernel_addr,
        ramdisk_size,
        ramdisk_addr,
        second_size,
        second_addr,
        tags_addr,
        page_size,
        header_version,
        os_version_raw,
    ) = struct.unpack_from("<10I", data, 8)

    board = data[48:64].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    cmdline = data[64:576].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    extra_cmdline = data[608:1632].split(b"\x00", 1)[0].decode("ascii", errors="replace")
    if extra_cmdline:
        cmdline = f"{cmdline} {extra_cmdline}".strip()

    base = kernel_addr - DEFAULT_KERNEL_OFFSET

    os_ver = os_version_raw >> 11
    os_a = (os_ver >> 14) & 0x7F
    os_b = (os_ver >> 7) & 0x7F
    os_c = os_ver & 0x7F
    patch_raw = os_version_raw & 0x7FF
    patch_year = 2000 + (patch_raw >> 4)
    patch_month = patch_raw & 0xF

    info: dict[str, object] = {
        "header_version": header_version,
        "page_size": page_size,
        "base": base,
        "kernel_size": kernel_size,
        "kernel_addr": kernel_addr,
        "kernel_offset": kernel_addr - base,
        "ramdisk_size": ramdisk_size,
        "ramdisk_addr": ramdisk_addr,
        "ramdisk_offset": ramdisk_addr - base,
        "second_size": second_size,
        "second_addr": second_addr,
        "second_offset": second_addr - base,
        "tags_addr": tags_addr,
        "tags_offset": tags_addr - base,
        "os_version": f"{os_a}.{os_b}.{os_c}",
        "os_patch_level": f"{patch_year:04d}-{patch_month:02d}",
        "board": board,
        "cmdline": cmdline,
        "dtb_offset": "",
        "dtb_size": 0,
        "recovery_dtbo_size": 0,
        "header_size": 0,
    }

    if header_version >= 1:
        rec_dtbo_size, _rec_dtbo_off, header_size = struct.unpack_from("<IQI", data, 1632)
        info["recovery_dtbo_size"] = rec_dtbo_size
        info["header_size"] = header_size
    if header_version >= 2:
        dtb_size, dtb_addr = struct.unpack_from("<IQ", data, 1648)
        info["dtb_size"] = dtb_size
        info["dtb_offset"] = dtb_addr - base if dtb_addr else ""

    return info


def to_deviceinfo_map(info: dict[str, object]) -> dict[str, str]:
    dtb_off = info["dtb_offset"]
    dtb_off_str = f"0x{dtb_off:08x}" if isinstance(dtb_off, int) else ""
    return {
        "deviceinfo_bootimg_header_version": str(info["header_version"]),
        "deviceinfo_bootimg_os_version": str(info["os_version"]),
        "deviceinfo_bootimg_os_patch_level": str(info["os_patch_level"]),
        "deviceinfo_bootimg_board": str(info["board"]),
        "deviceinfo_bootimg_cmdline": str(info["cmdline"]),
        "deviceinfo_flash_pagesize": str(info["page_size"]),
        "deviceinfo_flash_offset_base": f"0x{info['base']:08x}",
        "deviceinfo_flash_offset_kernel": f"0x{info['kernel_offset']:08x}",
        "deviceinfo_flash_offset_ramdisk": f"0x{info['ramdisk_offset']:08x}",
        "deviceinfo_flash_offset_second": f"0x{info['second_offset']:08x}",
        "deviceinfo_flash_offset_tags": f"0x{info['tags_offset']:08x}",
        "deviceinfo_flash_offset_dtb": dtb_off_str,
    }


def update_deviceinfo(path: Path, updates: dict[str, str]) -> None:
    text = path.read_text(encoding="utf-8")
    for key, val in updates.items():
        line = f'{key}="{val}"'
        pattern = re.compile(rf"^{re.escape(key)}=.*$", re.MULTILINE)
        if pattern.search(text):
            text = pattern.sub(line, text)
        else:
            text = text.rstrip() + f"\n{line}\n"
    path.write_text(text, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("boot_img", type=Path, help="Path to Android boot.img")
    parser.add_argument(
        "--update-deviceinfo",
        type=Path,
        default=None,
        help="Update matching keys in the given deviceinfo file",
    )
    args = parser.parse_args()

    data = args.boot_img.read_bytes()
    info = parse_boot_header(data)
    page_size = int(info["page_size"])
    kernel_size = int(info["kernel_size"])
    kernel_end = page_size + kernel_size
    kernel_blob = data[page_size:kernel_end]

    print(f"# Parsed: {args.boot_img}")
    print(f"# kernel_size={kernel_size} ramdisk_size={info['ramdisk_size']} second_size={info['second_size']}")
    is_gzip = kernel_blob[:2] == b"\x1f\x8b"
    fdt_off = kernel_blob.find(b"\xd0\x0d\xfe\xed")
    print(f"# kernel_is_gzip={is_gzip} appended_fdt_offset={fdt_off}")
    print()
    updates = to_deviceinfo_map(info)
    for k, v in updates.items():
        print(f'{k}="{v}"')

    if args.update_deviceinfo:
        update_deviceinfo(args.update_deviceinfo, updates)
        print(f"\nUpdated {args.update_deviceinfo}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
