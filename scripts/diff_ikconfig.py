#!/usr/bin/env python3
import gzip, pathlib, struct, sys

sys.path.insert(0, r"C:\Users\Unrealmac\source\repos\oppo-a31-halium\scripts")
import patch_boot_init

def extract_ikconfig(boot_path: Path) -> list[str]:
    k, _, _ = patch_boot_init.parse_boot_img(boot_path.read_bytes())
    dtb_off = k.find(b"\xd0\x0d\xfe\xed")
    img = gzip.decompress(k[:dtb_off])
    s = img.find(b"IKCFG_ST")
    e = img.find(b"IKCFG_ED", s)
    assert s > 0 and e > s, "IKCONFIG not found"
    cfg = gzip.decompress(img[s+8:e]).decode("utf-8", "replace").splitlines()
    return cfg

def extract_ikconfig_from_gzdtb(p: Path) -> list[str]:
    k = p.read_bytes()
    dtb_off = k.find(b"\xd0\x0d\xfe\xed")
    img = gzip.decompress(k[:dtb_off])
    s = img.find(b"IKCFG_ST")
    e = img.find(b"IKCFG_ED", s)
    assert s > 0 and e > s, "IKCONFIG not found"
    return gzip.decompress(img[s+8:e]).decode("utf-8", "replace").splitlines()

old_cfg = set(l for l in extract_ikconfig(pathlib.Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium\out\halium-boot-droidian-overlay.img")) if l.startswith("CONFIG_"))
new_cfg = set(l for l in extract_ikconfig_from_gzdtb(pathlib.Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium\out\Image.gz-dtb-btwifi")) if l.startswith("CONFIG_"))

print("=== REMOVED (in old working, missing in new) ===")
for l in sorted(old_cfg - new_cfg):
    print(" -", l)
print("=== ADDED (in new, missing in old working) ===")
for l in sorted(new_cfg - old_cfg):
    print(" +", l)
