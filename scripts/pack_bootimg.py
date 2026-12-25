#!/usr/bin/env python3
"""Pack an Android boot.img (header v1) using only the Python standard library.

Avoids external mkbootimg dependencies; reads defaults directly from deviceinfo.
"""

from __future__ import annotations

import argparse
import hashlib
import re
import struct
import sys
from pathlib import Path

BOOT_MAGIC = b"ANDROID!"
HEADER_V1_SIZE = 1648


def parse_deviceinfo(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    for raw in path.read_text(encoding="utf-8").splitlines():
        line = raw.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        values[k.strip()] = v.strip().strip('"').strip("'")
    return values


def encode_os_version(os_version: str, patch_level: str) -> int:
    parts = [int(p) for p in os_version.split(".")]
    while len(parts) < 3:
        parts.append(0)
    a, b, c = parts[:3]
    m = re.fullmatch(r"(\d{4})-(\d{2})", patch_level)
    if not m:
        raise ValueError(f"Invalid os_patch_level {patch_level!r}; expected YYYY-MM")
    year = int(m.group(1)) - 2000
    month = int(m.group(2))
    ver_bits = ((a & 0x7F) << 14) | ((b & 0x7F) << 7) | (c & 0x7F)
    patch_bits = ((year & 0x7F) << 4) | (month & 0x0F)
    return (ver_bits << 11) | patch_bits


def pad_to(data: bytes, page_size: int) -> bytes:
    rem = len(data) % page_size
    if rem == 0:
        return data
    return data + b"\x00" * (page_size - rem)


def build_boot_img(
    kernel: bytes,
    ramdisk: bytes,
    info: dict[str, str],
    cmdline_override: str | None = None,
) -> bytes:
    page_size = int(info.get("deviceinfo_flash_pagesize", "2048"), 0)
    base = int(info["deviceinfo_flash_offset_base"], 0)
    kernel_addr = base + int(info["deviceinfo_flash_offset_kernel"], 0)
    ramdisk_addr = base + int(info["deviceinfo_flash_offset_ramdisk"], 0)
    second_addr = base + int(info.get("deviceinfo_flash_offset_second", "0x00f00000"), 0)
    tags_addr = base + int(info["deviceinfo_flash_offset_tags"], 0)
    hdr_ver = int(info.get("deviceinfo_bootimg_header_version", "1"), 0)
    if hdr_ver not in (0, 1):
        raise ValueError(f"Unsupported header_version={hdr_ver}; supported: 0 or 1")

    os_ver_raw = encode_os_version(
        info.get("deviceinfo_bootimg_os_version", "9.0.0"),
        info.get("deviceinfo_bootimg_os_patch_level", "2022-01"),
    )
    board = info.get("deviceinfo_bootimg_board", "").encode("ascii")[:16].ljust(16, b"\x00")
    full_cmdline = (cmdline_override if cmdline_override is not None else info.get("deviceinfo_bootimg_cmdline", "")).encode("ascii")
    if len(full_cmdline) > 511 + 1023:
        raise ValueError(f"cmdline too long ({len(full_cmdline)} bytes)")
    cmd_main = full_cmdline[:511].ljust(512, b"\x00")
    cmd_extra = full_cmdline[511:].ljust(1024, b"\x00")

    sha = hashlib.sha1()
    for blob in (kernel, ramdisk, b""):
        sha.update(blob)
        sha.update(struct.pack("<I", len(blob)))
    digest = sha.digest().ljust(32, b"\x00")

    header = bytearray(page_size)
    struct.pack_into(
        "<8s10I16s512s32s1024s",
        header,
        0,
        BOOT_MAGIC,
        len(kernel),
        kernel_addr,
        len(ramdisk),
        ramdisk_addr,
        0,
        second_addr,
        tags_addr,
        page_size,
        hdr_ver,
        os_ver_raw,
        board,
        cmd_main,
        digest,
        cmd_extra,
    )
    if hdr_ver == 1:
        struct.pack_into("<IQI", header, 1632, 0, 0, HEADER_V1_SIZE)

    return bytes(header) + pad_to(kernel, page_size) + pad_to(ramdisk, page_size)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--deviceinfo", type=Path, required=True)
    parser.add_argument("--kernel", type=Path, required=True)
    parser.add_argument("--ramdisk", type=Path, default=None)
    parser.add_argument("--cmdline", type=str, default=None)
    parser.add_argument("-o", "--output", type=Path, required=True)
    args = parser.parse_args()

    info = parse_deviceinfo(args.deviceinfo)
    kernel = args.kernel.read_bytes()
    ramdisk = args.ramdisk.read_bytes() if args.ramdisk else b""
    img = build_boot_img(kernel, ramdisk, info, cmdline_override=args.cmdline)
    args.output.write_bytes(img)
    print(f"Wrote {args.output} ({len(img)} bytes; kernel={len(kernel)}, ramdisk={len(ramdisk)})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
