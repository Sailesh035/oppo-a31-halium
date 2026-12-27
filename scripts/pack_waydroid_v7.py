#!/usr/bin/env python3
"""Pack out/halium-boot-droidian-btwifi-v7.img with extra static binder nodes for Waydroid.

Uses the verified v5 kernel (MDP/CMDQ 0x41487814 fix) + 4 MTK connectivity modules +
cmdline binder.devices=binder,hwbinder,vndbinder,anbox-binder,anbox-hwbinder,anbox-vndbinder.
"""

from __future__ import annotations

import gzip
import sys
from pathlib import Path

REPO = Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium")
sys.path.insert(0, str(REPO / "scripts"))
import pack_bootimg  # noqa: E402
import patch_boot_init  # noqa: E402

BOOT_BAK = REPO / "out" / "halium-boot-droidian.img.bak"
NEW_KERNEL = REPO / "out" / "Image.gz-dtb-btwifi"
MOD_DIR = REPO / "out" / "mtk-modules"
BOOT_OUT = REPO / "out" / "halium-boot-droidian-btwifi-v7.img"
DEVICEINFO = REPO / "deviceinfo"
MAKE_SH = REPO / "scripts" / "make_droidian_boot.sh"

BINDER_ARG = "binder.devices=binder,hwbinder,vndbinder,anbox-binder,anbox-hwbinder,anbox-vndbinder"


def make_dir_entry(name: bytes, ino: int) -> tuple[list[int], bytes, bytes]:
    fields = [ino, 0o040755, 0, 0, 2, 0, 0, 0, 0, 0, 0, len(name) + 1, 0]
    return (fields, name, b"")


def make_file_entry(name: bytes, data: bytes, ino: int, mode: int = 0o100644) -> tuple[list[int], bytes, bytes]:
    fields = [ino, mode, 0, 0, 1, 0, len(data), 0, 0, 0, 0, len(name) + 1, 0]
    return (fields, name, data)


def main() -> int:
    new_init = patch_boot_init.extract_init_from_sh(MAKE_SH)
    new_kernel = NEW_KERNEL.read_bytes()
    _, ramdisk_gz, cmdline = patch_boot_init.parse_boot_img(BOOT_BAK.read_bytes())

    if "binder.devices=" not in cmdline:
        cmdline = f"{cmdline} {BINDER_ARG}"
    assert len(cmdline) < 512, f"cmdline too long ({len(cmdline)} >= 512): {cmdline}"
    print(f"cmdline ({len(cmdline)} B): {cmdline}")

    entries = patch_boot_init.parse_cpio_newc(gzip.decompress(ramdisk_gz))
    max_ino = max(f[0] for f, _, _ in entries)
    new_entries = []
    seen_dirs = {n.lstrip(b"./") for _, n, _ in entries}
    replaced = False
    for fields, name, data in entries:
        if name in (b"init", b"./init"):
            f = list(fields)
            f[1] = 0o100755
            new_entries.append((f, name, new_init))
            replaced = True
        else:
            new_entries.append((fields, name, data))
    assert replaced, "init entry not found"

    for d in (b"lib", b"lib/modules", b"lib/modules/oppo"):
        if d not in seen_dirs:
            max_ino += 1
            new_entries.append(make_dir_entry(d, max_ino))
            seen_dirs.add(d)

    for ko_name in ("wmt_drv.ko", "wmt_chrdev_wifi.ko", "wlan_drv_gen4m.ko", "bt_drv.ko"):
        ko_bytes = (MOD_DIR / ko_name).read_bytes()
        max_ino += 1
        new_entries.append(make_file_entry(f"lib/modules/oppo/{ko_name}".encode("ascii"), ko_bytes, max_ino))
        print(f"Injected lib/modules/oppo/{ko_name} ({len(ko_bytes)} bytes)")

    new_cpio = patch_boot_init.build_cpio_newc(new_entries)
    new_ramdisk_gz = gzip.compress(new_cpio, compresslevel=9, mtime=0)
    info = pack_bootimg.parse_deviceinfo(DEVICEINFO)
    out_img = pack_bootimg.build_boot_img(new_kernel, new_ramdisk_gz, info, cmdline_override=cmdline)
    assert len(out_img) <= 32 * 1024 * 1024, f"boot.img exceeds 32 MiB: {len(out_img)}"
    BOOT_OUT.write_bytes(out_img)
    print(f"Wrote {BOOT_OUT} ({len(out_img)} bytes)")

    vk, vr, vc = patch_boot_init.parse_boot_img(out_img)
    assert vk == new_kernel
    assert vc == cmdline
    print("Roundtrip verification PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
