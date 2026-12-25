#!/usr/bin/env bash
set -euo pipefail

cd "$HOME/cph2015-build/oppo-a31/vendor/mediatek/kernel_modules/connectivity/wlan/core/gen4m"
git checkout -- chips/common/fw_dl.c os/linux/gl_init.c common/wlan_lib.c os/linux/hif/axi/axi.c os/linux/hif/common/hal_pdma.c
python3 /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts/apply_clean_wlan_fixes.py
bash /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts/build_mtk_conn_modules.sh

echo "=== VERIFY NO STUR/LDUR #4 IN hal_pdma.o ==="
if aarch64-linux-gnu-objdump -d os/linux/hif/common/hal_pdma.o | grep -E '(stur|ldur)\s+x.*,#4\]'; then
    echo "WARNING: FOUND UNALIGNED #4 ACCESS!"
else
    echo "ZERO_UNALIGNED_4"
fi

echo "=== VERIFY halWpdmaWriteCmd STORES ==="
aarch64-linux-gnu-objdump -d os/linux/hif/common/hal_pdma.o | awk '/<halWpdmaWriteCmd>:/{f=1} f{print} f && /^$/{exit}' | grep -E '\b(str|stur|strh|strb)\b' | head -n 25

for f in wmt_drv.ko wmt_chrdev_wifi.ko wlan_drv_gen4m.ko bt_drv.ko; do
    aarch64-linux-gnu-strip --strip-debug \
        -o "/mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/mtk-modules/$f" \
        "$HOME/cph2015-halium/mtk-modules/$f"
done

echo "=== STRIPPED OUTPUT ==="
ls -lh /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/out/mtk-modules/
