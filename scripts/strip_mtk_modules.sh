#!/usr/bin/env bash
set -euo pipefail
SRC="$HOME/cph2015-halium/mtk-modules"
DST="$HOME/cph2015-halium/mtk-modules-stripped"
WIN_OUT="/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/mtk-modules"
mkdir -p "$DST" "$WIN_OUT"
for f in wmt_drv.ko wmt_chrdev_wifi.ko wlan_drv_gen4m.ko bt_drv.ko; do
    cp -f "$SRC/$f" "$DST/$f"
    aarch64-linux-gnu-strip --strip-unneeded "$DST/$f"
    cp -f "$DST/$f" "$WIN_OUT/$f"
    echo "=== $f ==="
    modinfo "$DST/$f" | grep -E "name:|vermagic:|depends:"
done
echo "=== SIZES ==="
ls -lh "$DST/"
cp -f "$HOME/cph2015-halium/out/arch/arm64/boot/Image.gz-dtb" "/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/Image.gz-dtb-btwifi"
ls -lh "/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/Image.gz-dtb-btwifi"
