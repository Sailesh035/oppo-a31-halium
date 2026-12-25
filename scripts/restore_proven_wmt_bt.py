#!/usr/bin/env python3
"""Save -mstrict-align builds and restore the 3 proven-stable wmt/bt/wmtWifi .ko files."""
import gzip
import shutil
import sys
from pathlib import Path

REPO = Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium")
sys.path.insert(0, str(REPO / "scripts"))
import patch_boot_init  # noqa: E402

MOD_DIR = REPO / "out" / "mtk-modules"
MOD_SA = REPO / "out" / "mtk-modules-sa"
BOOT_ORIG = REPO / "out" / "halium-boot-droidian-btwifi.img"

MOD_SA.mkdir(parents=True, exist_ok=True)
for f in ("wmt_drv.ko", "wmt_chrdev_wifi.ko", "wlan_drv_gen4m.ko", "bt_drv.ko"):
    shutil.copy2(MOD_DIR / f, MOD_SA / f)

_, ramdisk_gz, _ = patch_boot_init.parse_boot_img(BOOT_ORIG.read_bytes())
entries = patch_boot_init.parse_cpio_newc(gzip.decompress(ramdisk_gz))
want = {
    b"lib/modules/oppo/wmt_drv.ko": "wmt_drv.ko",
    b"lib/modules/oppo/wmt_chrdev_wifi.ko": "wmt_chrdev_wifi.ko",
    b"lib/modules/oppo/bt_drv.ko": "bt_drv.ko",
}
found = 0
for _, name, data in entries:
    norm = name.lstrip(b"./")
    if norm in want:
        out = MOD_DIR / want[norm]
        out.write_bytes(data)
        print(f"Restored proven {want[norm]} ({len(data)} bytes)")
        found += 1
assert found == 3, f"expected 3, got {found}"
print("Kept verified -mstrict-align wlan_drv_gen4m.ko:", (MOD_DIR / "wlan_drv_gen4m.ko").stat().st_size, "bytes")
